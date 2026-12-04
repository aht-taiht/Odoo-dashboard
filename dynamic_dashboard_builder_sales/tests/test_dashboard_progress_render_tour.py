from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardProgressRenderTour(DashboardEnglishUiTourCase):

    def test_progress_widget_renders_real_percent(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Progress Render Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Progress_Revenue',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'progress',
            'title': 'Widget Progress Real Data',
            'query_id': query.id,
            'target_value': 100000,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_progress_render_tour", login="admin")
