from odoo.tests import tagged
from odoo.tests.common import new_test_user

from odoo.addons.dynamic_dashboard_builder.tests.common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardNonAdminEditorTour(DashboardEnglishUiTourCase):
    """Mọi tour trước đây login="admin" (có group_erp_manager) nên không phát
    hiện được lỗi AccessError khi đọc ir.model/ir.model.fields. Test này dùng
    một user CHỈ có group_dashboard_editor + quyền xem sale.order (không phải
    Settings Administrator) để xác nhận fix resolve_model/resolve_field hoạt
    động qua đúng luồng UI thật (ModelSelector, ModelFieldSelector, chart render).
    """

    def test_non_admin_editor_can_pick_model_measure_and_render_chart(self):
        editor = new_test_user(
            self.env, login='dashboard_editor_tour', password='dashboard_editor_tour',
            groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor,sales_team.group_sale_manager',
            lang='en_US',
        )
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.env['dynamic.dashboard.builder'].create({'name': 'Non-Admin Editor Dashboard', 'user_id': editor.id})

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_non_admin_editor_tour", login="dashboard_editor_tour")

        widget = self.env['dynamic.dashboard.builder.widget'].search([('title', '=', 'New Bar Chart')])
        self.assertEqual(len(widget), 1)
        self.assertTrue(widget.query_id)
        self.assertEqual(widget.query_id.model_id.model, 'sale.order')
        self.assertEqual(widget.query_id.measure_field_id.name, 'amount_total')
