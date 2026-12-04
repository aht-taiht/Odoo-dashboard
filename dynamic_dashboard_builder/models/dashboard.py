from odoo import fields, models


class DynamicDashboard(models.Model):
    _name = 'dynamic.dashboard.builder'
    _description = 'Dynamic Dashboard'

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)
    user_id = fields.Many2one('res.users', string='Owner', default=lambda self: self.env.user)
    group_ids = fields.Many2many('res.groups', string='Visible To')
    widget_ids = fields.One2many('dynamic.dashboard.builder.widget', 'dashboard_id', string='Widgets')
