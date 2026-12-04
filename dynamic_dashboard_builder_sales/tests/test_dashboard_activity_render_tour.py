from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardActivityRenderTour(DashboardEnglishUiTourCase):

    def test_activity_widget_renders_recent_records(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Activity Render Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Recent_Orders',
            'model_id': self.env['ir.model']._get('sale.order').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'activity',
            'title': 'Widget Activity Real Data',
            'query_id': query.id,
            'limit': 5,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_activity_render_tour", login="admin")
