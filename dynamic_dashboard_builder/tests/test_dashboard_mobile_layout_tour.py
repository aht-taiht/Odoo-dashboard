from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardMobileLayoutTour(DashboardEnglishUiTourCase):
    """Chạy tour trong Chrome giả lập điện thoại thật (375x667, có cảm ứng).

    Không giả lập được breakpoint bằng cách gán biến: `env.isSmall` của Odoo đọc
    `matchMedia`, còn quy tắc bố cục nằm trong `@media` — cả hai chỉ đúng khi
    viewport thật sự hẹp. Chrome device emulation là cách duy nhất kiểm được cả
    tầng CSS lẫn tầng JS cùng lúc.
    """

    browser_size = '375x667'
    touch_enabled = True

    def test_mobile_stacks_widgets_and_hides_edit_mode(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Mobile Dashboard'})

        category = self.env['product.category'].create({'name': 'MOBILE_CAT'})
        other_category = self.env['product.category'].create({'name': 'MOBILE_CAT_2'})
        # list_price ghi thẳng được nên dựng được số lớn mà không cần đơn hàng.
        # 1.234.567 đủ dài để tràn khỏi ô KPI hẹp -> bắt được lỗi cắt số.
        self.env['product.template'].create({
            'name': 'MOBILE_PROD_A',
            'list_price': 1234567.0,
            'categ_id': category.id,
        })
        self.env['product.template'].create({
            'name': 'MOBILE_PROD_B',
            'list_price': 500.0,
            'categ_id': other_category.id,
        })

        model_id = self.env['ir.model']._get('product.template').id
        price_field = self.env['ir.model.fields']._get('product.template', 'list_price').id
        sum_query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Mobile_Sum',
            'model_id': model_id,
            'domain': "[('name', 'like', 'MOBILE_PROD')]",
            'measure_field_id': price_field,
            'aggregator': 'sum',
        })
        grouped_query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Mobile_Grouped',
            'model_id': model_id,
            'domain': "[('name', 'like', 'MOBILE_PROD')]",
            'measure_field_id': price_field,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get(
                'product.template', 'categ_id'
            ).id,
        })

        # Bốn KPI: cần ít nhất ba để phân biệt "2 ô/dòng" với "tất cả một dòng".
        for index, title in enumerate(['KPI Alpha', 'KPI Beta', 'KPI Gamma', 'KPI Delta']):
            self.env['dynamic.dashboard.builder.widget'].create({
                'dashboard_id': dashboard.id,
                'query_id': sum_query.id,
                'type': 'kpi',
                'title': title,
                'grid_column': 3,
                'sequence': 10 + index,
            })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': grouped_query.id,
            'type': 'chart',
            'chart_type': 'bar',
            'title': 'Bar Full Width',
            'grid_column': 8,
            'sequence': 50,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': grouped_query.id,
            'type': 'chart',
            'chart_type': 'pie',
            'title': 'Pie Legend',
            'grid_column': 4,
            'sequence': 60,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_mobile_layout_tour', login='admin')
