from odoo.tests import tagged
from odoo.tests.common import TransactionCase, new_test_user


@tagged('post_install', '-at_install')
class TestDashboardVisibilityRule(TransactionCase):
    """HIGH #2 (security review Phase 7): field group_ids ("Hiển thị cho") trên
    dynamic.dashboard.builder trước đây chỉ mang tính trang trí — không có ir.rule nào
    thật sự thi hành, nên mọi internal user đều đọc được mọi dashboard/widget
    bất kể cấu hình. Test này xác nhận rule chặn thật.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.restricted_group = cls.env['res.groups'].create({'name': 'HR Only Test Group'})
        cls.outsider = new_test_user(
            cls.env, login='dashboard_outsider', groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor',
        )
        cls.member = new_test_user(
            cls.env, login='dashboard_member', groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor',
        )
        cls.member.groups_id = [(4, cls.restricted_group.id)]

        cls.restricted_dashboard = cls.env['dynamic.dashboard.builder'].create({
            'name': 'HR Only Dashboard',
            'group_ids': [(4, cls.restricted_group.id)],
        })
        cls.restricted_widget = cls.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': cls.restricted_dashboard.id,
            'type': 'kpi',
            'title': 'HR KPI',
        })
        cls.public_dashboard = cls.env['dynamic.dashboard.builder'].create({'name': 'Public Dashboard'})

    def test_outsider_cannot_see_restricted_dashboard(self):
        found = self.env['dynamic.dashboard.builder'].with_user(self.outsider).search(
            [('id', '=', self.restricted_dashboard.id)]
        )
        self.assertFalse(found)

    def test_outsider_cannot_see_restricted_widget(self):
        found = self.env['dynamic.dashboard.builder.widget'].with_user(self.outsider).search(
            [('id', '=', self.restricted_widget.id)]
        )
        self.assertFalse(found)

    def test_member_can_see_restricted_dashboard(self):
        found = self.env['dynamic.dashboard.builder'].with_user(self.member).search(
            [('id', '=', self.restricted_dashboard.id)]
        )
        self.assertEqual(found, self.restricted_dashboard)

    def test_member_can_see_restricted_widget(self):
        found = self.env['dynamic.dashboard.builder.widget'].with_user(self.member).search(
            [('id', '=', self.restricted_widget.id)]
        )
        self.assertEqual(found, self.restricted_widget)

    def test_outsider_still_sees_public_dashboard(self):
        found = self.env['dynamic.dashboard.builder'].with_user(self.outsider).search(
            [('id', '=', self.public_dashboard.id)]
        )
        self.assertEqual(found, self.public_dashboard)
