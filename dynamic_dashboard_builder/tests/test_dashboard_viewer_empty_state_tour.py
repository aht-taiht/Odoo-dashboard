from odoo.tests import tagged
from odoo.tests.common import new_test_user
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardViewerEmptyStateTour(DashboardEnglishUiTourCase):
    """Regression guard cho fix auto-create dashboard (xem
    test_dashboard_auto_create_tour.py): một Viewer thường (không có
    group_dashboard_editor, không có quyền create trên dynamic.dashboard.builder)
    mở action trên DB rỗng không được crash bằng AccessError — phải chỉ
    thấy canvas trống, y hệt hành vi trước khi có fix.
    """

    def test_viewer_without_create_rights_sees_empty_canvas_not_crash(self):
        new_test_user(
            self.env, login='dashboard_viewer_empty', password='dashboard_viewer_empty',
            groups='base.group_user',
        )
        self.env['dynamic.dashboard.builder'].search([]).unlink()

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_viewer_empty_state_tour", login="dashboard_viewer_empty")

        self.assertFalse(self.env['dynamic.dashboard.builder'].search([]))
