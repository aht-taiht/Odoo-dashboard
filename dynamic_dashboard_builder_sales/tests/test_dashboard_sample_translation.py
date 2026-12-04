from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestSalesDashboardTranslation(TransactionCase):
    """Dashboard mẫu: gốc tiếng Anh, người dùng tiếng Việt đọc bản dịch trong vi.po."""

    def test_sample_dashboard_reads_in_english_and_vietnamese(self):
        self.env['res.lang']._activate_lang('vi_VN')
        self.env['ir.module.module']._load_module_terms(['dynamic_dashboard_builder_sales'], ['vi_VN'], overwrite=True)
        dashboard = self.env.ref('dynamic_dashboard_builder_sales.dashboard_sales_main')
        widget = self.env.ref('dynamic_dashboard_builder_sales.widget_sales_kpi_revenue')
        self.assertEqual(dashboard.with_context(lang='en_US').name, 'Sales Dashboard')
        self.assertEqual(dashboard.with_context(lang='vi_VN').name, 'Dashboard Bán hàng')
        self.assertEqual(widget.with_context(lang='en_US').title, 'Total revenue')
        self.assertEqual(widget.with_context(lang='vi_VN').title, 'Tổng doanh thu')
