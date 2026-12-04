from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardMeasureHidesUnstoredFieldsTour(DashboardEnglishUiTourCase):
    """Cùng nguyên nhân với test Group By: Số đo cũng phải lọc field không
    store=True (vd sale.order.amount_to_invoice), nếu không aggregate sẽ
    crash ValueError tương tự khi render chart/KPI.
    """

    def test_measure_selector_hides_non_stored_fields(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Unstored Measure Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Unstored_Measure',
            'model_id': self.env['ir.model']._get('sale.order').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'chart_type': 'bar',
            'title': 'Widget Unstored Measure',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_measure_hides_unstored_fields_tour", login="admin")
