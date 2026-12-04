from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardAddWidgetTour(DashboardEnglishUiTourCase):

    def test_add_widget_from_palette(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Add Widget Dashboard'})
        count_before = self.env['dynamic.dashboard.builder.widget'].search_count([('type', '=', 'kpi')])
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_add_widget_tour", login="admin")
        count_after = self.env['dynamic.dashboard.builder.widget'].search_count([('type', '=', 'kpi')])
        self.assertEqual(count_after, count_before + 1)
