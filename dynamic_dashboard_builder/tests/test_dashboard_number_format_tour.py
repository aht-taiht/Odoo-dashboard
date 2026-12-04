from odoo.tests import tagged
from odoo.tests.common import new_test_user

from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardNumberFormatTour(DashboardEnglishUiTourCase):
    """KPI định dạng số theo ngôn ngữ người xem.

    Trước đây số luôn định dạng kiểu Việt Nam: người dùng tiếng Anh đọc "7.210"
    thành 7,21 — sai ba bậc độ lớn mà không có gì báo hiệu.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = cls.env['dynamic.dashboard.builder'].create({'name': 'Number Format'})
        Partner = cls.env['res.partner']
        big = Partner.create({'name': 'NF Big', 'color': 1234567})
        small = Partner.create([{'name': 'NF Small 2', 'color': 2}, {'name': 'NF Small 3', 'color': 3}])
        Query = cls.env['dynamic.dashboard.builder.query']
        model = cls.env['ir.model']._get('res.partner')
        color = cls.env['ir.model.fields']._get('res.partner', 'color')
        for title, partners, aggregator in (
            ('KPI Thousands', big, 'sum'),
            ('KPI Decimal', small, 'avg'),
        ):
            query = Query.create({
                'name': f'Q {title}', 'model_id': model.id, 'measure_field_id': color.id,
                'aggregator': aggregator, 'domain': str([('id', 'in', partners.ids)]),
            })
            cls.env['dynamic.dashboard.builder.widget'].create({
                'dashboard_id': dashboard.id, 'type': 'kpi', 'title': title, 'query_id': query.id,
            })
        chart_query = Query.create({
            'name': 'Q Chart Thousands', 'model_id': model.id, 'measure_field_id': color.id,
            'aggregator': 'sum', 'domain': str([('id', 'in', big.ids)]),
            'group_by_field_id': cls.env['ir.model.fields']._get('res.partner', 'name').id,
        })
        cls.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id, 'type': 'chart', 'chart_type': 'bar',
            'title': 'Chart Thousands', 'query_id': chart_query.id,
        })
        cls.viewer = new_test_user(cls.env, login='dd_number_vi', groups='base.group_user')

    def test_english_user_sees_comma_thousands_and_dot_decimals(self):
        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_number_format_en_tour', login='admin')

    def test_vietnamese_user_sees_dot_thousands_and_comma_decimals(self):
        self.env['res.lang']._activate_lang('vi_VN')
        self.viewer.lang = 'vi_VN'
        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_number_format_vi_tour', login='dd_number_vi')
