from odoo.tests import tagged

from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardRecordDrilldownTour(DashboardEnglishUiTourCase):

    def _build_orders(self):
        """2 đơn ở 2 trạng thái khác nhau, tên phân biệt được để tour assert."""
        partner = self.env['res.partner'].create({'name': 'Drilldown Record Customer'})
        product = self.env['product.product'].create({
            'name': 'Drilldown Record Product', 'list_price': 100.0,
        })

        def make(name, qty):
            return self.env['sale.order'].create({
                'name': name,
                'partner_id': partner.id,
                'order_line': [(0, 0, {
                    'product_id': product.id,
                    'product_uom_qty': qty,
                    'price_unit': 100.0,
                })],
            })
        return make, product

    def _new_dashboard(self, name):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        return self.env['dynamic.dashboard.builder'].create({'name': name})

    def test_clicking_list_row_opens_form_of_that_record(self):
        """Widget Danh sách: click một dòng phải mở FORM VIEW của đúng bản ghi
        đó — không phải list view, và không phải bản ghi khác.
        """
        dashboard = self._new_dashboard('Record Drilldown Dashboard')
        make, _product = self._build_orders()
        big = make('SO_REC_BIG', 5)
        make('SO_REC_SMALL', 1)
        big.action_confirm()

        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Rec_List',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'domain': "[('name', 'like', 'SO_REC')]",
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'list',
            'title': 'Top đơn hàng',
            'limit': 5,
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_list_record_drilldown_tour', login='admin')

    def test_clicking_table_row_opens_records_of_that_group(self):
        """Widget Bảng: mỗi dòng là một nhóm → click mở danh sách bản ghi lọc
        theo query AND điều kiện group by, không phải toàn bộ query.
        """
        dashboard = self._new_dashboard('Table Group Drilldown Dashboard')
        make, _product = self._build_orders()
        confirmed = make('SO_ALERT_SALE', 3)
        make('SO_ALERT_DRAFT', 1)
        confirmed.action_confirm()

        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Rec_Table',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'domain': "[('name', 'like', 'SO_ALERT')]",
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('sale.order', 'state').id,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'table',
            'title': 'Doanh thu theo trạng thái',
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_table_group_drilldown_tour', login='admin')

    def _build_confirmed_and_draft_query(self, name):
        """Query lọc state=sale trên 2 đơn (1 sale + 1 draft) — dùng chung cho
        KPI và Tiến độ để chứng minh domain của query thực sự được áp dụng.
        """
        make, _product = self._build_orders()
        confirmed = make('SO_ALERT_SALE', 3)
        make('SO_ALERT_DRAFT', 1)
        confirmed.action_confirm()
        return self.env['dynamic.dashboard.builder.query'].create({
            'name': name,
            'model_id': self.env['ir.model']._get('sale.order').id,
            'domain': "[('name', 'like', 'SO_ALERT'), ('state', '=', 'sale')]",
            'measure_field_id': self.env['ir.model.fields']._get('sale.order', 'amount_total').id,
            'aggregator': 'sum',
        })

    def test_clicking_kpi_opens_list_of_query_records(self):
        """Widget KPI: click mở danh sách các bản ghi tạo nên con số — lọc theo
        domain của query, không phải mở trắng cả model.
        """
        dashboard = self._new_dashboard('KPI Drilldown Dashboard')
        query = self._build_confirmed_and_draft_query('Q_Rec_Kpi')
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'kpi',
            'title': 'Doanh thu đã chốt',
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_kpi_drilldown_tour', login='admin')

    def test_clicking_progress_opens_list_of_query_records(self):
        """Widget Tiến độ: cũng là con số trên toàn query nên hành xử như KPI."""
        dashboard = self._new_dashboard('Progress Drilldown Dashboard')
        query = self._build_confirmed_and_draft_query('Q_Rec_Progress')
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'progress',
            'title': 'Tiến độ doanh thu',
            'target_value': 1000.0,
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_progress_drilldown_tour', login='admin')

    def test_clicking_alert_opens_list_of_matching_records(self):
        """Widget Cảnh báo: click mở danh sách đúng những bản ghi khớp điều
        kiện cảnh báo — tức các bản ghi tạo nên con số đang hiện.
        """
        dashboard = self._new_dashboard('Alert Drilldown Dashboard')
        make, _product = self._build_orders()
        confirmed = make('SO_ALERT_SALE', 3)
        make('SO_ALERT_DRAFT', 1)
        confirmed.action_confirm()

        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Rec_Alert',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'domain': "[('name', 'like', 'SO_ALERT'), ('state', '=', 'draft')]",
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'alert',
            'title': 'Đơn nháp cần xử lý',
            'grid_column': 12,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_alert_drilldown_tour', login='admin')
