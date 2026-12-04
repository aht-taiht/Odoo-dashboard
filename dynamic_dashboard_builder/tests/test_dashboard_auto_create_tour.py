from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardAutoCreateTour(DashboardEnglishUiTourCase):
    """Bug thật phát hiện khi user test thủ công: trên DB không có sẵn
    dynamic.dashboard.builder nào (fresh install, chưa có demo data), bấm "Chế độ sửa"
    rồi thêm widget từ palette sẽ vỡ với lỗi ORM thô "Missing required value
    for field Dashboard (dashboard_id)" — vì DashboardBuilderAction.loadDashboard
    im lặng bỏ qua khi không tìm thấy dashboard nào, để lại state.dashboardId
    = null. Vi phạm nguyên tắc cốt lõi: non-dev user không bao giờ được thấy
    lỗi kỹ thuật ORM.
    """

    def test_opening_action_with_no_dashboard_auto_creates_one(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_auto_create_tour", login="admin")

        dashboard = self.env['dynamic.dashboard.builder'].search([])
        self.assertEqual(len(dashboard), 1)
        widget = self.env['dynamic.dashboard.builder.widget'].search([('dashboard_id', '=', dashboard.id)])
        self.assertEqual(len(widget), 1)
        self.assertEqual(widget.title, 'New KPI')
