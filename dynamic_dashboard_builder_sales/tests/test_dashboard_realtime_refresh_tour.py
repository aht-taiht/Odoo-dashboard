from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardRealtimeRefreshTour(DashboardEnglishUiTourCase):
    """Widget có cấu hình 'Tự động làm mới' phải tự fetch lại dữ liệu theo
    đúng chu kỳ đã chọn, không cần người dùng reload trang hay thao tác gì.
    """

    def test_widget_auto_refetches_on_configured_interval(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Realtime Refresh Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Realtime',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
            'title': 'Widget Realtime',
            'query_id': query.id,
            'refresh_interval': '5',
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_realtime_refresh_tour", login="admin")
