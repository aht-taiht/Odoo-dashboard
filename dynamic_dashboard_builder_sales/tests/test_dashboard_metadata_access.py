from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase, new_test_user


@tagged('post_install', '-at_install')
class TestDashboardMetadataAccess(TransactionCase):
    """Phát hiện từ security review: base.group_user (và group_dashboard_editor,
    vốn chỉ implies base.group_user) KHÔNG có quyền đọc ir.model/ir.model.fields
    trực tiếp trong Odoo lõi (perm_read=0). Mọi test trước đây chỉ chạy với
    login="admin" (có group_erp_manager) nên không phát hiện được lỗi này —
    một Dashboard Editor thật (không phải Administrator) sẽ không thể chọn
    Model/Measure vì bị AccessError khi đọc ir.model/ir.model.fields.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.editor = new_test_user(
            cls.env, login='dashboard_editor_metadata',
            groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor,sales_team.group_sale_salesman',
        )

    def test_raw_ir_model_read_fails_for_non_admin_editor(self):
        """Xác nhận lỗ hổng: đọc thẳng ir.model như JS cũ đang làm sẽ lỗi."""
        model = self.env['ir.model']._get('sale.order')
        with self.assertRaises(AccessError):
            self.env['ir.model'].with_user(self.editor).browse(model.id).read(['model'])

    def test_raw_ir_model_fields_read_fails_for_non_admin_editor(self):
        field = self.env['ir.model.fields']._get('sale.order', 'amount_total')
        with self.assertRaises(AccessError):
            self.env['ir.model.fields'].with_user(self.editor).browse(field.id).read(['name'])

    def test_resolve_model_works_for_non_admin_editor(self):
        model = self.env['ir.model']._get('sale.order')
        result = self.env['dynamic.dashboard.builder.query'].with_user(self.editor).resolve_model(model_id=model.id)
        self.assertEqual(result['model'], 'sale.order')

    def test_resolve_field_works_for_non_admin_editor(self):
        field = self.env['ir.model.fields']._get('sale.order', 'amount_total')
        result = self.env['dynamic.dashboard.builder.query'].with_user(self.editor).resolve_field(
            'sale.order', field_id=field.id,
        )
        self.assertEqual(result['name'], 'amount_total')

    def test_resolve_model_blocks_model_without_read_access(self):
        """Editor có quyền build dashboard nhưng KHÔNG có quyền đọc model đích
        -> resolve_model phải chặn, không được sudo() vượt qua toàn bộ.
        Dùng account.payment (không phải account.move — module `sale` cấp
        quyền đọc account.move cho sales_team.group_sale_salesman để xem hoá
        đơn liên quan tới đơn hàng, nên account.move không dùng test này
        được): chỉ nhóm kế toán (account.group_account_*) mới đọc được
        account.payment. (Không dùng model 'ir.*' ở đây vì các model đó đã bị
        chặn ở bước denylist sản phẩm trước, sẽ ném ValidationError chứ không
        phải AccessError — xem test_dashboard_model_denylist.py.)
        """
        restricted_model = self.env['ir.model']._get('account.payment')
        with self.assertRaises(AccessError):
            self.env['dynamic.dashboard.builder.query'].with_user(self.editor).resolve_model(
                model_id=restricted_model.id,
            )

    def test_get_selectable_models_respects_read_access(self):
        """Layer 1 (JS ModelSelector) phải khớp với quyền đọc thật của user —
        không hiện model mà editor này không có quyền đọc (account.payment),
        nhưng vẫn hiện model họ đọc được (sale.order).
        """
        selectable = self.env['dynamic.dashboard.builder.query'].with_user(self.editor).get_selectable_models()
        self.assertNotIn('account.payment', selectable)
        self.assertIn('sale.order', selectable)
