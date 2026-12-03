from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDynamicDashboardQuery(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Query = cls.env['dynamic.dashboard.builder.query']
        cls.model_sale_order = cls.env['ir.model']._get('res.partner')

    def test_invalid_domain_string_raises_validation_error(self):
        """Domain phải luôn là domain hợp lệ — không được lưu chuỗi tuỳ ý (ranh giới bảo mật).

        Chuỗi dưới đây CHỈ là dữ liệu test mô phỏng payload độc hại mà kẻ tấn công có
        thể cố ghi vào field domain — không có code nào ở đây được thực thi. Test này
        xác nhận constraint chặn được, KHÔNG chạy os.system thật.
        """
        malicious_payload = "state == 'done' and os.system('rm -rf /')"
        with self.assertRaises(ValidationError):
            self.Query.create({
                'name': 'Q_Bad',
                'model_id': self.model_sale_order.id,
                'domain': malicious_payload,
            })

    def test_valid_domain_is_accepted(self):
        query = self.Query.create({
            'name': 'Q_Good',
            'model_id': self.model_sale_order.id,
            'domain': "[('id', '>', 0)]",
        })
        self.assertTrue(query.id)

    def test_relative_date_domain_from_picker_is_accepted(self):
        """DomainSelector của Odoo TỰ SINH biểu thức ngày động khi user chọn toán
        tử tương đối ("trong N ngày qua", "hôm nay"...) — xem
        web/static/src/core/tree_editor/virtual_operators.js. Chuỗi lưu vào DB giữ
        nguyên `context_today()`/`relativedelta()` chưa được tính.

        safe_eval() KHÔNG có sẵn các hàm này, nên constraint từng ném "Bộ lọc không
        hợp lệ — vui lòng dùng bộ chọn điều kiện, không gõ tay" đúng vào trường hợp
        user ĐÃ dùng bộ chọn — thông báo sai sự thật và chặn một tính năng chuẩn
        của Odoo. Test này khoá lại hành vi đúng.
        """
        picker_output = (
            "[('date_order', '>=', "
            "(context_today() + relativedelta(days=-30)).strftime('%Y-%m-%d'))]"
        )
        query = self.Query.create({
            'name': 'Q_Relative_Date',
            'model_id': self.model_sale_order.id,
            'domain': picker_output,
        })
        self.assertTrue(query.id)

    def test_list_shaped_payload_with_foreign_call_is_rejected(self):
        """Chốt điểm yếu tiềm tàng của kiểm tra theo AST: payload dưới đây CÓ
        dạng list nên vượt được kiểm tra hình dạng thô, chỉ bị chặn nhờ
        allowlist tên gốc. Đây lại là chuỗi test mô phỏng — không có gì chạy.
        """
        for payload in (
            "[('a', '=', os.system('id'))]",
            "[('a', '=', __import__('os').system('id'))]",
            "[('a', '=', self.env.cr.execute('drop table res_users'))]",
        ):
            with self.subTest(payload=payload), self.assertRaises(ValidationError):
                self.Query.create({
                    'name': 'Q_Bad_List',
                    'model_id': self.model_sale_order.id,
                    'domain': payload,
                })

    def test_resolve_field_returns_selection_labels(self):
        """Nhóm theo field selection, formattedReadGroup trả về GIÁ TRỊ KỸ THUẬT
        ('0', '1', 'sale'...). Nếu JS in thẳng ra thì biểu đồ "Công việc theo mức
        ưu tiên" hiện cột tên "0"/"1" thay vì "Low priority"/"Medium priority" —
        đúng loại rò rỉ kỹ thuật mà module cam kết không để non-dev user nhìn thấy.
        resolve_field phải trả kèm cặp (giá trị, nhãn) để JS dịch được.
        """
        field = self.env['ir.model.fields']._get('sale.order', 'state')
        result = self.Query.resolve_field('sale.order', field_id=field.id)
        self.assertEqual(result['type'], 'selection')
        self.assertIn(['sale', 'Sales Order'], [list(o) for o in result['selection']])

    def test_resolve_field_selection_is_empty_for_non_selection(self):
        field = self.env['ir.model.fields']._get('sale.order', 'amount_total')
        result = self.Query.resolve_field('sale.order', field_id=field.id)
        self.assertEqual(result['selection'], [])

    def test_resolve_field_returns_ttype(self):
        """JS chỉ nối granularity (:month, :week...) vào group-by khi biết field
        là date/datetime — cần 'type' trong kết quả resolve_field để quyết định,
        vì fields_get()/resolve_field trước đây chỉ trả 'name'/'string'.
        """
        field = self.env['ir.model.fields']._get('sale.order', 'date_order')
        result = self.Query.resolve_field('sale.order', field_id=field.id)
        self.assertEqual(result['type'], 'datetime')
