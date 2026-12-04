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

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_full_e2e_tour", login="admin")

        Widget = self.env['dynamic.dashboard.builder.widget']
        widgets = Widget.search([])
        self.assertEqual(len(widgets), 11)

        expected_titles_types = {
            'Doanh thu tong': 'kpi',
            'New Progress': 'progress',
            'New Bar Chart': 'chart',
            'New Line Chart': 'chart',
            'New Pie Chart': 'chart',
            'New Area Chart': 'chart',
            'New Data Table': 'table',
            'New Top List': 'list',
            'New Activity': 'activity',
            'New Alert': 'alert',
            'New Text': 'text',
        }
        actual = {w.title: w.type for w in widgets}
        self.assertEqual(actual, expected_titles_types)

        bar_widget = Widget.search([('title', '=', 'New Bar Chart')])
        self.assertTrue(bar_widget.query_id)
        self.assertEqual(bar_widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(bar_widget.query_id.measure_field_id.name, 'amount_total')

        pie_widget = Widget.search([('title', '=', 'New Pie Chart')])
        self.assertTrue(pie_widget.query_id)
        self.assertEqual(pie_widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(pie_widget.query_id.measure_field_id.name, 'amount_untaxed')
        self.assertNotEqual(pie_widget.query_id.domain, '[]')

        text_widget = Widget.search([('title', '=', 'New Text')])
        kpi_widget = Widget.search([('title', '=', 'Doanh thu tong')])
        self.assertLess(text_widget.sequence, kpi_widget.sequence)
