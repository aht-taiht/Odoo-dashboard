from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardResizeVTour(DashboardEnglishUiTourCase):

    def test_drag_resize_v_updates_height(self):
        self.env.ref('base.user_admin').groups_id = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Resize V Dashboard'})
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
            'title': 'Widget Resize V',
        })
        self.start_tour("/odoo", "dynamic_dashboard_builder_resize_v_tour", login="admin")
        self.assertEqual(widget.height, 700)
