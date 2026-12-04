from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardDeleteWidgetTour(DashboardEnglishUiTourCase):

    def test_delete_widget_in_edit_mode(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        # DashboardBuilderAction hiện chỉ load "dashboard đầu tiên" (chưa có UI chọn dashboard ở Phase 3)
        # nên phải dọn sạch dashboard cũ từ các tour test khác để đảm bảo test này tất định.
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Delete Widget Dashboard'})
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
            'title': 'Widget To Delete',
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_delete_widget_tour", login="admin")
        self.assertFalse(widget.exists())
