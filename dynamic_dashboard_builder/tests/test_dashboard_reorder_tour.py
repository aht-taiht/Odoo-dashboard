from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardReorderTour(DashboardEnglishUiTourCase):

    def test_drag_reorder_persists_sequence(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Reorder Dashboard'})
        widget_a = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id, 'type': 'kpi', 'title': 'Widget A', 'sequence': 10,
        })
        widget_b = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id, 'type': 'kpi', 'title': 'Widget B', 'sequence': 20,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_reorder_tour", login="admin")
        self.assertGreater(widget_a.sequence, widget_b.sequence)
