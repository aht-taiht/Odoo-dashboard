from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardSelectMeasureTour(DashboardEnglishUiTourCase):

    def test_select_measure_field(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Select Measure Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Test',
            'model_id': self.env['ir.model']._get('sale.order').id,
        })
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'title': 'Widget With Model',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_select_measure_tour", login="admin")
        self.assertEqual(widget.query_id.measure_field_id.name, 'amount_total')
