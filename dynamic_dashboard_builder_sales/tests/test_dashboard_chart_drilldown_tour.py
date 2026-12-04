from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardChartDrilldownTour(DashboardEnglishUiTourCase):

    def test_clicking_chart_bar_opens_list_of_that_group_only(self):
        """Click vào một cột của biểu đồ phải mở list view CHỈ chứa bản ghi của
        nhóm đó — tức domain của query AND domain của nhóm được click, chứ không
        phải toàn bộ model.

        Dữ liệu dựng có chủ đích: 2 đơn ở 2 trạng thái khác nhau, nhóm theo
        trạng thái. Nếu code bỏ qua domain của nhóm thì đơn 'draft' sẽ lọt vào
        danh sách và bước cuối của tour bắt được.
        """
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Drilldown Dashboard'})

        partner = self.env['res.partner'].create({'name': 'Drilldown Customer'})
        product = self.env['product.product'].create({'name': 'Drilldown Product', 'list_price': 100.0})
        common_line = [(0, 0, {'product_id': product.id, 'product_uom_qty': 1, 'price_unit': 100.0})]

        sale_order = self.env['sale.order'].create({
            'name': 'SO_DRILL_SALE',
            'partner_id': partner.id,
            'order_line': common_line,
        })
        sale_order.action_confirm()

        self.env['sale.order'].create({
            'name': 'SO_DRILL_DRAFT',
            'partner_id': partner.id,
            'order_line': [(0, 0, {'product_id': product.id, 'product_uom_qty': 1, 'price_unit': 100.0})],
        })

        model_sale_order = self.env['ir.model']._get('sale.order')
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Drilldown',
            'model_id': model_sale_order.id,
            'domain': "[('name', 'like', 'SO_DRILL')]",
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'state').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'chart',
            'chart_type': 'bar',
            'title': 'Doanh thu theo trạng thái',
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_chart_drilldown_tour', login='admin')
