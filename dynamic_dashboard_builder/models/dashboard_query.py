import ast

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError

# Tên gốc được phép xuất hiện trong domain. Đây đúng bằng bộ hàm mà trình đánh
# giá domain phía JS cung cấp (web/static/src/core/py_js/py_builtin.js →
# BUILTINS), tức đúng những gì DomainSelector có thể sinh ra. Mọi tên khác
# (os, __import__, self...) đều bị chặn, nên không mở thêm bề mặt tấn công.
_DOMAIN_ALLOWED_NAMES = frozenset({
    'context_today', 'datetime', 'dateutil', 'relativedelta', 'time',
    'today', 'now', 'True', 'False', 'None',
})

# Chỉ các nút cấu thành một domain: literal, list/tuple, gọi hàm ngày tương
# đối, và cộng/trừ ngày. Cố tình KHÔNG cho comprehension, subscript, lambda,
# so sánh, boolean-op — payload kiểu "state == 'x' and os.system(...)" rơi vào
# nhóm này và bị loại ngay.
_DOMAIN_ALLOWED_NODES = (
    ast.Expression, ast.List, ast.Tuple, ast.Constant, ast.Name, ast.Load,
    ast.Attribute, ast.Call, ast.keyword,
    ast.BinOp, ast.Add, ast.Sub, ast.UnaryOp, ast.USub,
)


class DynamicDashboardQuery(models.Model):
    _name = 'dynamic.dashboard.builder.query'
    _description = 'Dynamic Dashboard Query'

    # Guardrail sản phẩm (không phải kiểm tra quyền): model kỹ thuật/nhạy cảm
    # không bao giờ phù hợp làm nguồn BI cho dashboard, bất kể user là ai.
    # LƯU Ý ĐỒNG BỘ: view domain admin (views/dashboard_query_views.xml, field
    # model_id) không thể gọi được _is_model_denylisted() vì domain XML là biểu
    # thức tĩnh — nếu sửa 2 hằng số này, phải tự tay cập nhật domain đó theo.
    _DENYLISTED_MODEL_PREFIXES = ('ir.',)
    _DENYLISTED_MODELS = {'res.users', 'res.groups'}

    # Các field quyết định con số mà widget hiển thị. Đổi tên query thì không.
    _DATA_FIELDS = frozenset({
        'model_id', 'domain', 'measure_field_id', 'aggregator',
        'group_by_field_id', 'group_by_granularity',
    })

    name = fields.Char(required=True)
    model_id = fields.Many2one('ir.model', string='Model', required=True, ondelete='cascade')
    domain = fields.Char(default='[]')
    measure_field_id = fields.Many2one('ir.model.fields', string='Measure Field')
    aggregator = fields.Selection(
        [('sum', 'Sum'), ('avg', 'Average'), ('count', 'Count'), ('min', 'Minimum'), ('max', 'Maximum')],
        default='sum',
    )
    group_by_field_id = fields.Many2one('ir.model.fields', string='Group By Field')
    group_by_granularity = fields.Selection(
        [('day', 'Day'), ('week', 'Week'), ('month', 'Month'), ('quarter', 'Quarter'), ('year', 'Year')],
    )
    widget_ids = fields.One2many('dynamic.dashboard.builder.widget', 'query_id', string='Widgets')

    @api.constrains('domain')
    def _check_domain(self):
        for rec in self:
            if not self._is_valid_domain_expression(rec.domain or '[]'):
                raise ValidationError(_(
                    "Invalid filter: please build it with the condition picker instead of typing it."
                ))

    @api.model
    def _is_valid_domain_expression(self, domain_string):
        """Kiểm tra CẤU TRÚC thay vì thực thi domain.

        Trước đây hàm này dùng safe_eval(). Nhưng DomainSelector của Odoo tự
        sinh domain ngày động khi user chọn toán tử tương đối — ví dụ
        `[('date_order','>=',(context_today() + relativedelta(days=-30))
        .strftime('%Y-%m-%d'))]` (tree_editor/virtual_operators.js). safe_eval()
        không có sẵn `context_today`/`relativedelta`, và biến thể cho field
        datetime còn gọi `.to_utc()` — một method chỉ tồn tại phía JS. Kết quả:
        domain hợp lệ do CHÍNH bộ chọn tạo ra bị báo "vui lòng dùng bộ chọn
        điều kiện, không gõ tay" — thông báo nói ngược sự thật và chặn một
        tính năng chuẩn của Odoo.

        Phân tích AST trả lời đúng câu hỏi cần hỏi ("đây có phải một domain
        dựng từ primitive an toàn không?") mà không phải thực thi biểu thức
        server không mô phỏng nổi — và an toàn hơn hẳn: không có gì được chạy.
        Domain vẫn được đánh giá thật ở nơi vốn làm việc đó (Domain() phía JS
        khi render widget, ORM khi search).
        """
        try:
            tree = ast.parse(domain_string.strip() or '[]', mode='eval')
        except SyntaxError:
            return False
        # Domain luôn là một list (hoặc tuple) các điều kiện ở cấp cao nhất.
        if not isinstance(tree.body, (ast.List, ast.Tuple)):
            return False
        for node in ast.walk(tree):
            if not isinstance(node, _DOMAIN_ALLOWED_NODES):
                return False
            # Chặn tên gốc lạ; nhờ đó chuỗi attribute như `os.path.x` không
            # thể hình thành vì `os` bị loại ngay ở đây.
            if isinstance(node, ast.Name) and node.id not in _DOMAIN_ALLOWED_NAMES:
                return False
        return True

    @api.constrains('measure_field_id', 'group_by_field_id')
    def _check_fields_are_stored(self):
        """Phòng thủ theo chiều sâu: UI (property_panel.js) đã lọc field
        không store=True khỏi danh sách chọn, nhưng field này chặn luôn ở
        tầng model cho mọi đường ghi khác (RPC trực tiếp, import). Field
        không lưu DB (compute không store) sẽ làm crash read_group
        với ValueError kỹ thuật ("Cannot convert ... to SQL because it is
        not stored") — non-dev user không bao giờ được thấy lỗi đó.
        """
        for rec in self.sudo():  # đọc ir.model.fields, xem _check_fields_belong_to_model
            for field in (rec.measure_field_id, rec.group_by_field_id):
                if field and not field.store:
                    raise ValidationError(_(
                        "Field '%s' cannot be used as Measure or Group By because it is not "
                        "stored in the database (computed field without store).", field.name,
                    ))

    @api.constrains('model_id', 'measure_field_id', 'group_by_field_id')
    def _check_fields_belong_to_model(self):
        """Số đo / Nhóm theo phải là field của CHÍNH model nguồn. Đổi model mà
        giữ field cũ thì read_group ném ValueError ở mọi widget dùng
        query này — nên ai đổi model phải xoá (hoặc chọn lại) field cùng lúc.

        Đọc ir.model / ir.model.fields bằng sudo: trên Odoo 17/18 chỉ nhóm Quản trị
        mới có quyền đọc hai model đó, mà người sửa dashboard thường không phải
        quản trị. Đây chỉ là đọc metadata để kiểm tính toàn vẹn.
        """
        for rec in self.sudo():
            for field in (rec.measure_field_id, rec.group_by_field_id):
                if field and field.model_id != rec.model_id:
                    raise ValidationError(_(
                        "Field '%(field)s' belongs to model '%(field_model)s' and cannot be "
                        "used with data source '%(model)s'. Pick the Measure / Group By again.",
                        field=field.name, field_model=field.model, model=rec.model_id.model,
                    ))

    @api.constrains('model_id')
    def _check_model_id_not_denylisted(self):
        for rec in self.sudo():
            if rec.model_id and self._is_model_denylisted(rec.model_id.model):
                raise ValidationError(_(
                    "Model '%s' is a technical system model and cannot be used as a "
                    "dashboard data source.", rec.model_id.model,
                ))

    @api.model
    def _is_model_denylisted(self, model_name):
        return model_name in self._DENYLISTED_MODELS or model_name.startswith(self._DENYLISTED_MODEL_PREFIXES)

    def write(self, vals):
        if self._DATA_FIELDS.intersection(vals):
            self._check_no_hidden_widgets()
        return super().write(vals)

    def unlink(self):
        self._check_no_hidden_widgets()
        return super().unlink()

    def _check_no_hidden_widgets(self):
        """ir.rule cho editor ghi query chỉ cần MỘT widget của nó nằm trên dashboard
        họ thấy. Nếu query còn nuôi widget trên dashboard họ không thấy, đổi số liệu
        hay xoá query sẽ âm thầm đổi dashboard kia, nên chặn ở đây: bước tách query
        phía JS (switchQueryModel) gọi RPC thẳng là bỏ qua được.

        Superuser (nạp dữ liệu mẫu, nâng cấp module) không bị chặn.
        """
        if self.env.su:
            return
        Widget = self.env['dynamic.dashboard.builder.widget']
        for query in self:
            visible = Widget.search_count([('query_id', '=', query.id)])
            if visible < len(query.sudo().widget_ids):
                raise AccessError(_(
                    "Query '%s' is also used on a dashboard you cannot see, so you cannot "
                    "change its figures or delete it. Choose '+ Create new query...' to give "
                    "your widget its own query.", query.name,
                ))

    def get_widget_usage_count(self):
        """Số widget đang dùng query này, KỂ CẢ widget trên dashboard người gọi
        không nhìn thấy. ir.rule ẩn những widget đó với editor, nên đếm từ client
        sẽ ra thiếu, rồi editor sửa tại chỗ một query mà dashboard khác cũng đang
        dùng. Chỉ trả về một con số, không lộ widget nào.
        """
        self.ensure_one()
        # Odoo 17 chưa có check_access(): kiểm ACL rồi tới record rule.
        self.check_access_rights('read')
        self.check_access_rule('read')
        return len(self.sudo().widget_ids)

    @api.model
    def get_selectable_models(self):
        """Layer 1 (JS) cho ModelSelector: trả về danh sách model KHÔNG bị
        denylist mà user hiện tại có quyền đọc, để model kỹ thuật/nhạy cảm
        (res.users, res.groups, ir.*) không bao giờ xuất hiện trong danh sách
        chọn — thay vì chỉ bị chặn sau khi đã chọn (resolve_model/constrains).
        """
        IrModelAccess = self.env['ir.model.access']
        candidates = self.env['ir.model'].sudo().search([]).mapped('model')
        return [
            model_name for model_name in candidates
            if not self._is_model_denylisted(model_name)
            and IrModelAccess.check(model_name, 'read', raise_exception=False)
        ]

    @api.model
    def resolve_model(self, model_id=None, model_name=None):
        """Tra cứu ir.model an toàn cho non-dev user: base.group_user không có
        quyền đọc ir.model trực tiếp (ACL lõi Odoo), nên sudo() ở đây — nhưng
        chỉ trả kết quả nếu user hiện tại thực sự có quyền đọc model đích, và
        model đó không nằm trong danh sách chặn (guardrail sản phẩm, áp dụng
        cho mọi user kể cả Administrator).
        """
        IrModel = self.env['ir.model'].sudo()
        if model_id:
            model = IrModel.browse(model_id)
        elif model_name:
            model = IrModel.search([('model', '=', model_name)], limit=1)
        else:
            return False
        if not model.exists():
            return False
        if self._is_model_denylisted(model.model):
            raise ValidationError(_(
                "Model '%s' is a technical system model and cannot be used as a "
                "dashboard data source.", model.model,
            ))
        if not self.env['ir.model.access'].check(model.model, 'read', raise_exception=False):
            raise AccessError(_("You are not allowed to read the data of model '%s'.", model.model))
        return {'id': model.id, 'model': model.model, 'display_name': model.name}

    @api.model
    def resolve_field(self, model_name, field_id=None, field_name=None):
        if not self.env['ir.model.access'].check(model_name, 'read', raise_exception=False):
            raise AccessError(_("You are not allowed to read the data of model '%s'.", model_name))
        IrField = self.env['ir.model.fields'].sudo()
        if field_id:
            field = IrField.browse(field_id)
        elif field_name:
            field = IrField.search([('model', '=', model_name), ('name', '=', field_name)], limit=1)
        else:
            return False
        if not field.exists() or field.model != model_name:
            return False
        # Với field selection, read_group trả về giá trị kỹ thuật
        # ('0', 'sale'...). Gửi kèm cặp (giá trị, nhãn) để JS hiển thị nhãn
        # người đọc được thay vì mã kỹ thuật trên biểu đồ/bảng.
        selection = []
        if field.ttype == 'selection':
            field_info = self.env[model_name].fields_get([field.name]).get(field.name) or {}
            selection = field_info.get('selection') or []
        return {
            'id': field.id,
            'name': field.name,
            'string': field.field_description,
            'type': field.ttype,
            'selection': selection,
        }
