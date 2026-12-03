from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase, new_test_user


@tagged('post_install', '-at_install')
class TestDashboardQueryModelConsistency(TransactionCase):
    """Số đo / Nhóm theo phải là field CỦA CHÍNH model nguồn.

    Trước đây chỉ kiểm `store`. Đổi model của một query đã cấu hình (vd từ
    res.partner sang res.country) để lại measure_field_id của model cũ, rồi
    formattedReadGroup ném ValueError ở mọi widget dùng query đó.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Query = cls.env['dynamic.dashboard.builder.query']
        cls.model_partner = cls.env['ir.model']._get('res.partner')
        cls.model_country = cls.env['ir.model']._get('res.country')
        cls.partner_color = cls.env['ir.model.fields']._get('res.partner', 'color')
        cls.country_phone_code = cls.env['ir.model.fields']._get('res.country', 'phone_code')

    def test_measure_field_of_another_model_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.Query.create({
                'name': 'Q_Mismatch_Measure',
                'model_id': self.model_partner.id,
                'measure_field_id': self.country_phone_code.id,
            })

    def test_group_by_field_of_another_model_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.Query.create({
                'name': 'Q_Mismatch_GroupBy',
                'model_id': self.model_partner.id,
                'group_by_field_id': self.country_phone_code.id,
            })

    def test_changing_model_while_keeping_old_measure_is_rejected(self):
        query = self.Query.create({
            'name': 'Q_Partner_Color',
            'model_id': self.model_partner.id,
            'measure_field_id': self.partner_color.id,
        })
        with self.assertRaises(ValidationError):
            query.write({'model_id': self.model_country.id})

    def test_changing_model_together_with_clearing_fields_is_accepted(self):
        query = self.Query.create({
            'name': 'Q_Partner_Color',
            'model_id': self.model_partner.id,
            'measure_field_id': self.partner_color.id,
        })
        query.write({
            'model_id': self.model_country.id,
            'measure_field_id': False,
            'group_by_field_id': False,
            'domain': '[]',
        })
        self.assertEqual(query.model_id, self.model_country)

    def test_resolve_field_ignores_field_of_another_model(self):
        result = self.Query.resolve_field('res.partner', field_id=self.country_phone_code.id)
        self.assertFalse(result)


@tagged('post_install', '-at_install')
class TestDashboardQueryUsageCount(TransactionCase):
    """Đổi model của query dùng chung phải tách query ra; để biết có dùng chung
    không, phải đếm cả widget nằm trên dashboard mà editor KHÔNG nhìn thấy."""

    def test_usage_count_includes_widgets_hidden_from_editor_by_record_rules(self):
        editor = new_test_user(
            self.env, login='dd_usage_editor',
            groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor',
        )
        hidden_group = self.env['res.groups'].create({'name': 'Nhóm editor không thuộc'})
        visible = self.env['dynamic.dashboard.builder'].create({'name': 'Visible'})
        hidden = self.env['dynamic.dashboard.builder'].create({'name': 'Hidden', 'group_ids': [(6, 0, hidden_group.ids)]})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Shared',
            'model_id': self.env['ir.model']._get('res.partner').id,
        })
        for dashboard in (visible, hidden):
            self.env['dynamic.dashboard.builder.widget'].create({
                'dashboard_id': dashboard.id, 'type': 'kpi', 'query_id': query.id,
            })
        self.assertEqual(query.with_user(editor).get_widget_usage_count(), 2)
