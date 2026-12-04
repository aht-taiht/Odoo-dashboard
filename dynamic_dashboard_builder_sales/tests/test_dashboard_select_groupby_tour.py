from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardSelectGroupbyTour(DashboardEnglishUiTourCase):
    """Property Panel trước đây KHÔNG có ô chọn "Nhóm theo" (group_by_field_id)
    — field này chỉ set được qua code/backend, không qua UI, dù đây là thao
    tác cốt lõi để đổi 1 chart từ "theo trạng thái" sang "theo salesperson"
    (hoặc bất kỳ field nào khác) mà không cần chạm code. Test này xác nhận
    non-dev user đổi được Group By thuần point-and-click.
    """

    def test_user_can_change_groupby_field_via_property_panel(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'GroupBy Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_GroupBy_By_State',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'state').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'chart_type': 'pie',
            'title': 'Widget GroupBy',
            'query_id': query.id,
        })

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_select_groupby_tour", login="admin")

        self.assertEqual(query.group_by_field_id.name, 'user_id')
