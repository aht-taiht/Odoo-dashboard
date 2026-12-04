from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardAlertRenderTour(DashboardEnglishUiTourCase):

    def test_alert_widget_renders_real_count(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Alert Render Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Orders_Alert',
            'model_id': self.env['ir.model']._get('sale.order').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'alert',
            'title': 'Widget Alert Real Data',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_alert_render_tour", login="admin")
