from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardPieMultiColorTour(DashboardEnglishUiTourCase):
    """Bug thật do người dùng phát hiện: Pie Chart luôn tô 1 màu duy nhất cho
    mọi lát (code cũ hardcode backgroundColor: "#C8102E" cho mọi điểm dữ liệu),
    nên dù có group_by chia nhiều lát, biểu đồ vẫn trông như 1 khối tròn đặc
    một màu. Test này seed 1 Pie Chart CÓ group_by (nhiều lát thật) và xác
    nhận Chart.js instance thực sự nhận nhiều màu khác nhau.
    """

    def test_pie_chart_with_groupby_gets_multiple_colors(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Pie Multi Color Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Pie_By_State',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'state').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'chart_type': 'pie',
            'title': 'Pie Multi Slice',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_pie_multi_color_tour", login="admin")
