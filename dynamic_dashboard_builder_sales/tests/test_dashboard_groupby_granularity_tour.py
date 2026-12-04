from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardGroupbyGranularityTour(DashboardEnglishUiTourCase):
    """Design review gap: group_by_granularity tồn tại trên model từ lâu
    nhưng chưa từng có UI trong Property Panel và chưa được nối vào
    formattedReadGroup — non-dev user không có cách nào nhóm dữ liệu theo
    Ngày/Tuần/Tháng/Quý/Năm cho field Date/Datetime. Test này xác nhận
    dropdown granularity chỉ hiện khi group-by là field Date/Datetime, và
    chọn nó ghi đúng group_by_granularity trên query.
    """

    def test_user_can_set_granularity_for_date_groupby_field(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Granularity Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Granularity_By_Date',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'date_order').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'chart_type': 'bar',
            'title': 'Widget Granularity',
            'query_id': query.id,
        })

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_groupby_granularity_tour", login="admin")

        self.assertEqual(query.group_by_granularity, 'month')
