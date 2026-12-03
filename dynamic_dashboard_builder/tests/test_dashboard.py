from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDynamicDashboard(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Dashboard = cls.env['dynamic.dashboard.builder']
        cls.Widget = cls.env['dynamic.dashboard.builder.widget']

    def test_active_defaults_to_true(self):
        dashboard = self.Dashboard.create({'name': 'My Dashboard'})
        self.assertTrue(dashboard.active)

    def test_widget_ids_reflects_linked_widgets(self):
        dashboard = self.Dashboard.create({'name': 'My Dashboard'})
        widget = self.Widget.create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
        })
        self.assertIn(widget, dashboard.widget_ids)

    def test_user_id_defaults_to_current_user(self):
        dashboard = self.Dashboard.create({'name': 'My Dashboard'})
        self.assertEqual(dashboard.user_id, self.env.user)

    def test_deleting_dashboard_deletes_its_widgets(self):
        dashboard = self.Dashboard.create({'name': 'To Delete'})
        widget = self.Widget.create({'dashboard_id': dashboard.id, 'type': 'kpi'})
        widget_id = widget.id
        dashboard.unlink()
        self.assertFalse(self.Widget.search([('id', '=', widget_id)]))

    # ------------------------------------------------------------------
    # ir.rule "Visible To" — phải tôn trọng implied_ids
    # ------------------------------------------------------------------
    def test_visibility_rule_honours_implied_groups(self):
        """User có nhóm CHA (implies nhóm được gán) vẫn phải thấy dashboard.

        Odoo 19: `user.group_ids` chỉ là nhóm gán TRỰC TIẾP, `user.all_group_ids`
        mới là bao đóng bắc cầu qua implied_ids. Rule từng dùng group_ids nên
        admin tenant (có sales_team.group_sale_manager, implies ... ->
        group_sale_salesman) KHÔNG thấy dashboard "Bán hàng" gắn
        group_sale_salesman -> canvas trống, không báo lỗi gì.
        """
        Groups = self.env['res.groups']
        child = Groups.create({'name': 'DD Test Child'})
        parent = Groups.create({
            'name': 'DD Test Parent',
            'implied_ids': [(4, child.id)],
        })
        user = self.env['res.users'].create({
            'name': 'DD Rule Tester',
            'login': 'dd_rule_tester',
            # CHỈ gán nhóm cha — không gán trực tiếp `child`
            'group_ids': [(6, 0, [self.env.ref('base.group_user').id, parent.id])],
        })
        dashboard = self.Dashboard.create({
            'name': 'Chi cho child group',
            'group_ids': [(6, 0, [child.id])],
        })

        # Tiền đề: child KHÔNG nằm trong nhóm trực tiếp, nhưng CÓ trong all_group_ids
        self.assertNotIn(child, user.group_ids)
        self.assertIn(child, user.all_group_ids)

        visible = self.Dashboard.with_user(user).search([('id', '=', dashboard.id)])
        self.assertEqual(
            visible, dashboard,
            "user có nhóm cha (implies nhóm được gán) phải thấy được dashboard",
        )

    def test_visibility_rule_still_blocks_unrelated_group(self):
        """Không được nới lỏng quá tay: nhóm không liên quan vẫn phải bị chặn."""
        Groups = self.env['res.groups']
        allowed = Groups.create({'name': 'DD Allowed'})
        other = Groups.create({'name': 'DD Other'})
        user = self.env['res.users'].create({
            'name': 'DD Outsider',
            'login': 'dd_outsider',
            'group_ids': [(6, 0, [self.env.ref('base.group_user').id, other.id])],
        })
        dashboard = self.Dashboard.create({
            'name': 'Chi cho allowed',
            'group_ids': [(6, 0, [allowed.id])],
        })
        visible = self.Dashboard.with_user(user).search([('id', '=', dashboard.id)])
        self.assertFalse(visible, "user ngoài nhóm không được thấy dashboard")
