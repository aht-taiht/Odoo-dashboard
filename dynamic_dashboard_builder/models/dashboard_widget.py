from odoo import _, api, fields, models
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
            ('chart', 'Chart'),
            ('table', 'Data Table'),
            ('list', 'Top List'),
            ('activity', 'Activity'),
            ('alert', 'Alert'),
            ('text', 'Text'),
            ('progress', 'Progress'),
        ],
        required=True,
    )
    title = fields.Char(translate=True)
    chart_type = fields.Selection(
        [('line', 'Line'), ('bar', 'Bar'), ('pie', 'Pie'), ('area', 'Area')],
    )
    cumulative = fields.Boolean(
        string='Cumulative',
        help="Plot the running total instead of each group's own value, to see the "
             "figure grow over time. Not used for pie charts, whose slices already "
             "add up to one total.",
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
    target_value = fields.Float(default=100, help="Target used to compute the percentage of a Progress widget.")
    content = fields.Text(help="Free text shown by a Text widget.")
    refresh_interval = fields.Selection(
        [
            ('0', 'Off'),
            ('5', '5 seconds'),
            ('30', '30 seconds'),
            ('60', '1 minute'),
            ('300', '5 minutes'),
            ('900', '15 minutes'),
        ],
        default='0',
        string='Auto Refresh',
        help="The widget reloads its data on this interval, without reloading the page.",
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
                raise ValidationError(_("Column width (grid_column) must be between 1 and 12."))
