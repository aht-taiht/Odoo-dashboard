from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardReuseQueryTour(DashboardEnglishUiTourCase):

    def test_reuse_existing_query_for_another_widget(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Reuse Query Dashboard'})
        shared_query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Shared',
            'model_id': self.env['ir.model']._get('sale.order').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'title': 'Widget A Has Query',
            'query_id': shared_query.id,
        })
        widget_b = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'title': 'Widget B No Query',
        })
        query_count_before = self.env['dynamic.dashboard.builder.query'].search_count([])
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_reuse_query_tour", login="admin")
        query_count_after = self.env['dynamic.dashboard.builder.query'].search_count([])
        self.assertEqual(query_count_after, query_count_before, "Không được tạo thêm query mới")
        self.assertEqual(widget_b.query_id, shared_query)
