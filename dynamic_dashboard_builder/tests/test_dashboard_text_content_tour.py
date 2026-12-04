from odoo.tests import tagged
from .common import DashboardEnglishUiTourCase


@tagged('post_install', '-at_install')
class TestDashboardTextContentTour(DashboardEnglishUiTourCase):

    def test_text_widget_content_editable_and_hides_model_section(self):
        self.env.ref('base.user_admin').group_ids = [
            (4, self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').id)
        ]
        self.env['dynamic.dashboard.builder'].search([]).unlink()
        dashboard = self.env['dynamic.dashboard.builder'].create({'name': 'Text Content Dashboard'})
        self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': dashboard.id,
            'type': 'text',
            'title': 'Widget Text',
        })

        self.start_tour("/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder", "dynamic_dashboard_builder_text_content_tour", login="admin")

        widget = self.env['dynamic.dashboard.builder.widget'].search([('title', '=', 'Widget Text')])
        self.assertIn('Ghi chu quan trong', widget.content)
