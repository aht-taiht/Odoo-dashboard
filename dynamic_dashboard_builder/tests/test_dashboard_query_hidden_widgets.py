from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase, new_test_user


@tagged('post_install', '-at_install')
class TestDashboardQueryHiddenWidgets(TransactionCase):
    """Editor không được đổi số liệu của dashboard mà họ không nhìn thấy.

    ir.rule cho editor ghi một query chỉ cần MỘT widget dùng nó nằm trên dashboard
    họ thấy. Nếu query đó còn nuôi widget trên dashboard giới hạn nhóm khác, sửa
    bộ lọc/model/số đo (hay xoá query) sẽ âm thầm đổi con số ở dashboard kia.
    Việc chặn phải nằm ở server: bước tách query phía JS gọi RPC thẳng là bỏ qua được.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.editor = new_test_user(
            cls.env, login='dd_hidden_editor',
            groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor',
        )
        hidden_group = cls.env['res.groups'].create({'name': 'Ban giám đốc (editor không thuộc)'})
        cls.visible = cls.env['dynamic.dashboard.builder'].create({'name': 'Visible'})
        cls.hidden = cls.env['dynamic.dashboard.builder'].create({
            'name': 'Hidden', 'group_ids': [(6, 0, hidden_group.ids)],
        })
        cls.model_partner = cls.env['ir.model']._get('res.partner')
        cls.model_country = cls.env['ir.model']._get('res.country')
        cls.partner_color = cls.env['ir.model.fields']._get('res.partner', 'color')
        Query = cls.env['dynamic.dashboard.builder.query']
        Widget = cls.env['dynamic.dashboard.builder.widget']
        cls.shared = Query.create({
            'name': 'Q_Shared_With_Hidden', 'model_id': cls.model_partner.id,
            'measure_field_id': cls.partner_color.id,
        })
        cls.visible_only = Query.create({'name': 'Q_Visible_Only', 'model_id': cls.model_partner.id})
        for dashboard in (cls.visible, cls.hidden):
            Widget.create({'dashboard_id': dashboard.id, 'type': 'kpi', 'query_id': cls.shared.id})
        for _i in range(2):
            Widget.create({'dashboard_id': cls.visible.id, 'type': 'kpi', 'query_id': cls.visible_only.id})

    def test_editor_cannot_change_filter_of_query_used_on_hidden_dashboard(self):
        with self.assertRaises(AccessError):
            self.shared.with_user(self.editor).write({'domain': "[('is_company', '=', True)]"})
        self.assertEqual(self.shared.domain, '[]')

    def test_editor_cannot_change_model_of_query_used_on_hidden_dashboard(self):
        with self.assertRaises(AccessError):
            self.shared.with_user(self.editor).write({
                'model_id': self.model_country.id,
                'measure_field_id': False, 'group_by_field_id': False, 'domain': '[]',
            })
        self.assertEqual(self.shared.model_id, self.model_partner)

    def test_editor_cannot_change_aggregator_of_query_used_on_hidden_dashboard(self):
        with self.assertRaises(AccessError):
            self.shared.with_user(self.editor).write({'aggregator': 'count'})

    def test_editor_cannot_delete_query_used_on_hidden_dashboard(self):
        with self.assertRaises(AccessError):
            self.shared.with_user(self.editor).unlink()
        self.assertTrue(self.shared.exists())

    def test_editor_can_still_rename_query_used_on_hidden_dashboard(self):
        # Tên không đổi con số nào, chặn cả việc này chỉ làm phiền.
        self.shared.with_user(self.editor).write({'name': 'Q_Renamed'})
        self.assertEqual(self.shared.name, 'Q_Renamed')

    def test_editor_can_change_filter_of_query_shared_only_on_visible_dashboards(self):
        self.visible_only.with_user(self.editor).write({'domain': "[('is_company', '=', True)]"})
        self.assertEqual(self.visible_only.domain, "[('is_company', '=', True)]")

    def test_superuser_writes_are_not_blocked(self):
        # Nạp dữ liệu mẫu / nâng cấp module chạy bằng superuser.
        self.shared.sudo().write({'domain': "[('is_company', '=', True)]"})
        self.assertEqual(self.shared.domain, "[('is_company', '=', True)]")
