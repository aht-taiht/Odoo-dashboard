from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardCanvasTour(DashboardEnglishUiTourCase):

    def test_canvas_renders_widgets_from_orm(self):
        # DashboardBuilderAction hiện chỉ load "dashboard đầu tiên" (chưa có UI chọn dashboard)
        # nên phải dọn sạch dashboard cũ từ các tour test khác để test này tất định.
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Tour Dashboard'})
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
            'title': 'Doanh Thu Test',
            'grid_column': 3,
            'sequence': 10,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'text',
            'title': 'Ghi chu Test',
            'grid_column': 6,
            'sequence': 20,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_canvas_tour", login="admin")
