from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardListRenderTour(DashboardEnglishUiTourCase):

    def test_list_widget_renders_top_records(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'List Render Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Top_Orders',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'list',
            'title': 'Widget List Real Data',
            'query_id': query.id,
            'limit': 5,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_list_render_tour", login="admin")
