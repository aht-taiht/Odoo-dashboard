from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardGoldenPathTour(DashboardEnglishUiTourCase):

    def test_full_build_workflow(self):
        """Kịch bản E2E toàn diện: thêm widget -> gắn Model/Measure -> chart render
        dữ liệu thật -> đổi màu -> resize -> thoát chế độ sửa. Không dùng code/JS
        nào phía người dùng — chỉ click/select, đúng ràng buộc non-dev.
        """
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Golden Path Dashboard'})

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_golden_path_tour", login="admin")

        widget = self.env['dynamic.dashboard.builder.widget'].search([('title', '=', 'New Bar Chart')])
        self.assertEqual(len(widget), 1)
        self.assertEqual(widget.type, 'chart')
        self.assertEqual(widget.chart_type, 'bar')
        self.assertEqual(widget.color, 'gold')
        self.assertEqual(widget.grid_column, 12)
        self.assertTrue(widget.query_id)
        self.assertEqual(widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(widget.query_id.measure_field_id.name, 'amount_total')
