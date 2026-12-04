from odoo.tests import tagged
from odoo.tests.common import new_test_user

from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardReviewFixesTour(DashboardEnglishUiTourCase):
    """Tái hiện các lỗi tìm thấy khi review (H1, H2, M1, M2, M3) qua đúng luồng UI."""

    def setUp(self):
        super().setUp()
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        self.dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Review Fixes'})
        self.Widget = self.env['dynamic.dashboard.builder.widget']

    def _make_admin_editor(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]

    def _make_viewer(self):
        return new_test_user(self.env, login='dd_viewer', password='dd_viewer', groups='base.group_user')

    def test_widget_rpc_error_is_shown_inline_not_as_dialog(self):
        # res.users.log: model của base mà base.group_user KHÔNG có quyền đọc —
        # giống tình huống dashboard chia sẻ cho mọi người nhưng có widget đọc
        # model kế toán mà một nhân viên không có quyền.
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Forbidden',
            'model_id': self.env['ir.model']._get('res.users.log').id,
        })
        self.Widget.create({
            'dashboard_id': self.dashboard.id, 'type': 'alert',
            'title': 'Widget Lỗi', 'query_id': query.id,
        })
        self._make_viewer()
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_widget_error_state_tour", login="dd_viewer")

    def test_viewer_does_not_see_edit_toggle(self):
        self.Widget.create({
            'dashboard_id': self.dashboard.id, 'type': 'text',
            'title': 'Widget Viewer', 'content': 'Xin chào',
        })
        self._make_viewer()
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_viewer_cannot_edit_tour", login="dd_viewer")

    def test_palette_area_chart_creates_area_chart(self):
        self._make_admin_editor()
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_add_area_chart_tour", login="admin")
        widget = self.Widget.search([('dashboard_id', '=', self.dashboard.id)])
        self.assertEqual(widget.chart_type, 'area')

    def test_reorder_with_adjacent_sequences_keeps_dropped_position(self):
        self._make_admin_editor()
        for title, sequence in (('Widget A', 10), ('Widget B', 11), ('Widget C', 12)):
            self.Widget.create({
                'dashboard_id': self.dashboard.id, 'type': 'kpi',
                'title': title, 'sequence': sequence,
            })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_reorder_adjacent_tour", login="admin")
        titles = self.Widget.search([('dashboard_id', '=', self.dashboard.id)]).mapped('title')
        self.assertEqual(titles, ['Widget B', 'Widget A', 'Widget C'])

    def test_changing_model_of_configured_widget_keeps_it_consistent(self):
        self._make_admin_editor()
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Partner_Color',
            'model_id': self.env['ir.model']._get('res.partner').id,
            'measure_field_id': self.env['ir.model.fields']._get('res.partner', 'color').id,
            'aggregator': 'sum',
        })
        widget = self.Widget.create({
            'dashboard_id': self.dashboard.id, 'type': 'kpi',
            'title': 'Widget Partner', 'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_change_model_tour", login="admin")
        self.assertEqual(widget.query_id.model_id.model, 'res.partner.industry')
        measure = widget.query_id.measure_field_id
        self.assertTrue(not measure or measure.model == 'res.partner.industry')

    def test_changing_model_of_shared_query_leaves_other_widgets_untouched(self):
        self._make_admin_editor()
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Partner_Color_Shared',
            'model_id': self.env['ir.model']._get('res.partner').id,
            'measure_field_id': self.env['ir.model.fields']._get('res.partner', 'color').id,
            'aggregator': 'sum',
        })
        changed = self.Widget.create({
            'dashboard_id': self.dashboard.id, 'type': 'kpi',
            'title': 'Widget Partner', 'query_id': query.id, 'sequence': 10,
        })
        other_dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Dashboard khác'})
        untouched = self.Widget.create({
            'dashboard_id': other_dashboard.id, 'type': 'kpi',
            'title': 'Widget dùng chung', 'query_id': query.id,
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_change_model_tour", login="admin")
        self.assertEqual(changed.query_id.model_id.model, 'res.partner.industry')
        self.assertEqual(untouched.query_id, query)
        self.assertEqual(query.model_id.model, 'res.partner')
        self.assertEqual(query.measure_field_id.name, 'color')

    def test_query_created_by_picking_a_model_is_listed_as_selected(self):
        """Widget mới chưa có query: chọn model sẽ tạo query. Dropdown Query phải
        hiện query đó, không phải "Chưa chọn" như thể widget chưa có dữ liệu."""
        self._make_admin_editor()
        widget = self.Widget.create({
            'dashboard_id': self.dashboard.id, 'type': 'kpi', 'title': 'Widget Trống',
        })
        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_new_query_listed_tour", login="admin")
        self.assertEqual(widget.query_id.model_id.model, 'res.partner.industry')
