from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardTableRenderTour(DashboardEnglishUiTourCase):

    def test_table_widget_renders_grouped_rows(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Table Render Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Table_Revenue_By_State',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'state').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'table',
            'title': 'Widget Table Real Data',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_table_render_tour", login="admin")
