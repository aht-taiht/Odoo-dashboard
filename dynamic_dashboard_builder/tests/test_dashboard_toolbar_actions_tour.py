from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardToolbarActionsTour(DashboardEnglishUiTourCase):

    def test_toolbar_shows_actions_and_edit_toggle_still_works(self):
        """Toolbar có 3 nút hành động (In / Xuất PDF / Chia sẻ) đặt trước nút
        "Chế độ sửa" ở nhóm căn phải, nút Chia sẻ luôn phản hồi, và việc đổi bố
        cục toolbar không làm hỏng nút Chế độ sửa.
        """
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Toolbar Test Dashboard'})
        self.start_tour('/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder', 'dynamic_dashboard_builder_toolbar_actions_tour', login='admin')
