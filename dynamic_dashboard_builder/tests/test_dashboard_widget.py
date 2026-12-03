from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDynamicDashboardWidget(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Widget = cls.env['dynamic.dashboard.builder.widget']
        cls.dashboard = cls.env['dynamic.dashboard.builder'].create({'name': 'Test Dashboard'})

    def test_grid_column_out_of_range_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self.Widget.create({
                'dashboard_id': self.dashboard.id,
                'type': 'kpi',
                'grid_column': 13,
            })

    def test_grid_column_zero_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self.Widget.create({
                'dashboard_id': self.dashboard.id,
                'type': 'kpi',
                'grid_column': 0,
            })

    def test_grid_column_within_range_is_accepted(self):
        widget = self.Widget.create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
            'grid_column': 6,
        })
        self.assertEqual(widget.grid_column, 6)

    def test_widgets_ordered_by_sequence(self):
        w_second = self.Widget.create({'dashboard_id': self.dashboard.id, 'type': 'kpi', 'sequence': 20})
        w_first = self.Widget.create({'dashboard_id': self.dashboard.id, 'type': 'kpi', 'sequence': 10})
        widgets = self.Widget.search([('dashboard_id', '=', self.dashboard.id)])
        self.assertEqual(list(widgets.ids[:2]), [w_first.id, w_second.id])

    def test_deleting_query_nullifies_widget_query_id(self):
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Q_Temp',
            'model_id': self.env['ir.model']._get('res.partner').id,
        })
        widget = self.Widget.create({
            'dashboard_id': self.dashboard.id,
            'type': 'chart',
            'query_id': query.id,
        })
        query.unlink()
        self.assertTrue(widget.exists())
        self.assertFalse(widget.query_id)
