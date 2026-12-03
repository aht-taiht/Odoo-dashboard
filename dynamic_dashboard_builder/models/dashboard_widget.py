from odoo import api, fields, models
from odoo.exceptions import ValidationError


class DynamicDashboardWidget(models.Model):
    _name = 'dynamic.dashboard.builder.widget'
    _description = 'Dynamic Dashboard Widget'
    _order = 'sequence, id'

    dashboard_id = fields.Many2one('dynamic.dashboard.builder', string='Dashboard', required=True, ondelete='cascade')
    query_id = fields.Many2one('dynamic.dashboard.builder.query', string='Query')
    type = fields.Selection(
        [
            ('kpi', 'KPI'),
            ('chart', 'Biểu đồ'),
            ('table', 'Bảng dữ liệu'),
            ('list', 'Danh sách Top'),
            ('activity', 'Hoạt động'),
            ('alert', 'Cảnh báo'),
            ('text', 'Văn bản'),
            ('progress', 'Tiến độ'),
        ],
        required=True,
    )
    title = fields.Char()
    chart_type = fields.Selection(
        [('line', 'Line'), ('bar', 'Bar'), ('pie', 'Pie'), ('area', 'Area')],
    )
    cumulative = fields.Boolean(
        string='Cộng dồn',
        help="Vẽ tổng lũy kế thay vì giá trị của riêng từng nhóm — dùng khi muốn "
             "thấy con số tăng dần theo thời gian. Không áp dụng cho biểu đồ tròn "
             "vì các lát vốn đã cộng thành một tổng.",
    )
    color = fields.Selection(
        [('primary', 'Primary'), ('gold', 'Gold'), ('jade', 'Jade'), ('indigo', 'Indigo'), ('plum', 'Plum')],
        default='primary',
    )
    icon = fields.Char()
    limit = fields.Integer(default=20)
    grid_column = fields.Integer(default=6)
    sequence = fields.Integer(default=10)
    height = fields.Integer()
    target_value = fields.Float(default=100, help="Mục tiêu để tính % cho widget Tiến độ.")
    content = fields.Text(help="Nội dung tự nhập cho widget Văn bản.")
    refresh_interval = fields.Selection(
        [
            ('0', 'Tắt'),
            ('5', '5 giây'),
            ('30', '30 giây'),
            ('60', '1 phút'),
            ('300', '5 phút'),
            ('900', '15 phút'),
        ],
        default='0',
        string='Tự động làm mới',
        help="Widget tự fetch lại dữ liệu theo chu kỳ này, không cần reload trang.",
    )

    @api.model
    def resequence(self, widget_ids):
        """Đánh lại sequence 10, 20, 30... theo đúng thứ tự `widget_ids`.

        Kéo-thả không được ghi trung điểm: `sequence` là Integer nên 11.5 bị cắt
        thành 11, trùng widget đứng trước và thứ tự rơi về theo id.
        """
        for position, widget in enumerate(self.browse(widget_ids), start=1):
            if widget.sequence != position * 10:
                widget.sequence = position * 10

    @api.constrains('grid_column')
    def _check_grid_column(self):
        for rec in self:
            if not (1 <= rec.grid_column <= 12):
                raise ValidationError("Độ rộng cột (grid_column) phải nằm trong khoảng 1-12.")
