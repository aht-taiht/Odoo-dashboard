from odoo.tests import tagged
from odoo.tests.common import HttpCase


@tagged('post_install', '-at_install')
class TestDashboardEditModeTour(HttpCase):

    def test_toggle_edit_mode_shows_palette(self):
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Edit Mode Dashboard'})
        self.start_tour("/odoo", "dynamic_dashboard_builder_edit_mode_tour", login="admin")
