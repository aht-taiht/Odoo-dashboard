from odoo.tests import tagged
from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardGroupbyHidesUnstoredFieldsTour(DashboardEnglishUiTourCase):
    """Bug thật do người dùng phát hiện: chọn 1 field KHÔNG store=True (vd
    sale.order.tax_country_id, một field compute không lưu DB) làm "Nhóm theo"
    làm crash server với ValueError "Cannot convert ... to SQL because it is
    not stored" — lộ traceback Python thô cho non-dev user. Field selector
    phải tự lọc, không cho chọn field không store được ngay từ đầu.
    """

    def test_groupby_selector_hides_non_stored_fields(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Unstored Filter Dashboard'})
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Unstored_Filter',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'chart',
            'chart_type': 'pie',
            'title': 'Widget Unstored Filter',
            'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_groupby_hides_unstored_fields_tour", login="admin")
