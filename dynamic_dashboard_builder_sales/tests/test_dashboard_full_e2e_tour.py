from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardFullE2ETour(DashboardEnglishUiTourCase):
    """E2E toàn diện theo yêu cầu người dùng: tạo dashboard với ĐỦ 11 loại
    widget từ palette, gắn Model/Measure/Bộ lọc (điều kiện point-and-click,
    không phải mã SQL/code — đúng ràng buộc non-dev), chỉnh sửa tiêu đề,
    kéo-thả sắp xếp lại, rồi thoát Chế độ sửa mà mọi thứ vẫn còn nguyên.
    """

    def test_full_dashboard_build_with_all_widget_types(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Full E2E Dashboard'})

        self.start_tour("/odoo", "dynamic_dashboard_builder_full_e2e_tour", login="admin")

        Widget = self.env['dynamic.dashboard.builder.widget']
        widgets = Widget.search([])
        self.assertEqual(len(widgets), 11)

        expected_titles_types = {
            'Doanh thu tong': 'kpi',
            'Tiến độ mới': 'progress',
            'Bar Chart mới': 'chart',
            'Line Chart mới': 'chart',
            'Pie Chart mới': 'chart',
            'Area Chart mới': 'chart',
            'Bảng dữ liệu mới': 'table',
            'Danh sách mới': 'list',
            'Hoạt động mới': 'activity',
            'Cảnh báo mới': 'alert',
            'Văn bản mới': 'text',
        }
        actual = {w.title: w.type for w in widgets}
        self.assertEqual(actual, expected_titles_types)

        bar_widget = Widget.search([('title', '=', 'Bar Chart mới')])
        self.assertTrue(bar_widget.query_id)
        self.assertEqual(bar_widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(bar_widget.query_id.measure_field_id.name, 'amount_total')

        pie_widget = Widget.search([('title', '=', 'Pie Chart mới')])
        self.assertTrue(pie_widget.query_id)
        self.assertEqual(pie_widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(pie_widget.query_id.measure_field_id.name, 'amount_untaxed')
        self.assertNotEqual(pie_widget.query_id.domain, '[]')

        text_widget = Widget.search([('title', '=', 'Văn bản mới')])
        kpi_widget = Widget.search([('title', '=', 'Doanh thu tong')])
        self.assertLess(text_widget.sequence, kpi_widget.sequence)
