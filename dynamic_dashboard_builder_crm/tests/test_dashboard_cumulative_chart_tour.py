from odoo.tests import tagged

from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardCumulativeChartTour(DashboardEnglishUiTourCase):

    def test_cumulative_flag_draws_running_total(self):
        """Bật "Cộng dồn" phải vẽ tổng lũy kế, và chỉ ảnh hưởng widget được bật.

        Dữ liệu dựng có chủ đích 100 / 200 / 300 ở 3 ngày liên tiếp, vì dãy này
        phân biệt rõ hai cách vẽ: cộng dồn ra 100/300/600, không cộng dồn giữ
        nguyên 100/200/300. Nếu code cộng dồn nhầm cả widget không bật cờ, bước
        cuối của tour bắt được.
        """
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Cumulative Dashboard'})

        partner = self.env['res.partner'].create({'name': 'Cumulative Customer'})
        for day, amount in ((1, 100.0), (2, 200.0), (3, 300.0)):
            self.env['crm.lead'].create({
                'name': f'LEAD_CUM_{day}',
                'type': 'opportunity',
                'partner_id': partner.id,
                'expected_revenue': amount,
                'date_deadline': f'2026-03-0{day}',
            })

        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Cumulative',
            'model_id': self.env['ir.model']._get('crm.lead').id,
            'domain': "[('name', 'like', 'LEAD_CUM')]",
            'measure_field_id': self.env['ir.model.fields']._get('crm.lead', 'expected_revenue').id,
            'aggregator': 'sum',
            'group_by_field_id': self.env['ir.model.fields']._get('crm.lead', 'date_deadline').id,
            'group_by_granularity': 'day',
        })

        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'chart',
            'chart_type': 'line',
            'title': 'Doanh thu cộng dồn',
            'cumulative': True,
            'grid_column': 12,
            'sequence': 10,
        })
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'query_id': query.id,
            'type': 'chart',
            'chart_type': 'line',
            'title': 'Doanh thu từng ngày',
            'cumulative': False,
            'grid_column': 12,
            'sequence': 20,
        })

        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_cumulative_chart_tour', login='admin')
