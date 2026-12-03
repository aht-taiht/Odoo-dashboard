from odoo.exceptions import AccessError, ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDashboardModelDenylist(TransactionCase):
    """HIGH #3 (security review Phase 7): dynamic.dashboard.builder.query.model_id
    trước đây không có giới hạn nào — một Dashboard Editor có thể trỏ dashboard
    vào bất kỳ model nào họ đọc được, kể cả model kỹ thuật nhạy cảm (ir.*,
    res.users...). Guardrail này áp dụng bất kể user là ai (kể cả Administrator)
    vì đây là giới hạn SẢN PHẨM (model không phù hợp để làm nguồn BI), không
    phải giới hạn quyền truy cập.
    """

    def test_resolve_model_blocks_ir_model_fields(self):
        field_model = self.env['ir.model']._get('ir.model.fields')
        with self.assertRaises(ValidationError):
            self.env['dynamic.dashboard.builder.query'].resolve_model(model_id=field_model.id)

    def test_resolve_model_blocks_res_users(self):
        model = self.env['ir.model']._get('res.users')
        with self.assertRaises(ValidationError):
            self.env['dynamic.dashboard.builder.query'].resolve_model(model_id=model.id)

    def test_resolve_model_allows_normal_business_model(self):
        model = self.env['ir.model']._get('sale.order')
        result = self.env['dynamic.dashboard.builder.query'].resolve_model(model_id=model.id)
        self.assertEqual(result['model'], 'sale.order')

    def test_query_create_rejects_denylisted_model_id_directly(self):
        """Phòng thủ theo chiều sâu: chặn ở tầng model (constrains), không chỉ
        ở resolve_model, để mọi đường ghi (RPC, import, code tương lai) đều an toàn.
        """
        ir_model_model = self.env['ir.model']._get('ir.model')
        with self.assertRaises(ValidationError):
            self.env['dynamic.dashboard.builder.query'].create({
                'name': 'Malicious Query',
                'model_id': ir_model_model.id,
            })

    def test_get_selectable_models_excludes_denylisted_models(self):
        """Layer 1 (JS ModelSelector): res.users/res.groups/ir.* không được
        xuất hiện trong danh sách chọn, thay vì chỉ bị chặn sau khi đã chọn.
        """
        selectable = self.env['dynamic.dashboard.builder.query'].get_selectable_models()
        self.assertNotIn('res.users', selectable)
        self.assertNotIn('res.groups', selectable)
        self.assertFalse(any(m.startswith('ir.') for m in selectable))

    def test_get_selectable_models_includes_normal_business_model(self):
        selectable = self.env['dynamic.dashboard.builder.query'].get_selectable_models()
        self.assertIn('sale.order', selectable)
