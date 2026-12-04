from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardQueryBuilderTour(DashboardEnglishUiTourCase):

    def test_create_query_via_dialog(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Query Builder Dashboard'})
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'title': 'Widget No Query 2',
        })
        query_count_before = self.env['dynamic.dashboard.builder.query'].search_count([('name', '=', 'Q_New_Test')])
        self.assertEqual(query_count_before, 0)
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_query_builder_tour", login="admin")
        new_query = self.env['dynamic.dashboard.builder.query'].search([('name', '=', 'Q_New_Test')])
        self.assertEqual(len(new_query), 1)
        self.assertEqual(new_query.model_id.model, 'sale.order')
        self.assertEqual(widget.query_id, new_query)
