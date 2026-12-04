from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardRefreshIntervalConfigTour(DashboardEnglishUiTourCase):
    """Non-dev user chọn chu kỳ tự động làm mới cho 1 widget qua dropdown
    trong Property Panel, thuần point-and-click.
    """

    def test_user_can_set_refresh_interval_via_property_panel(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Refresh Config Dashboard'})
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'kpi',
            'title': 'Widget Refresh Config',
        })
        self.assertEqual(widget.refresh_interval, '0')

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_refresh_interval_config_tour", login="admin")

        self.assertEqual(widget.refresh_interval, '60')
