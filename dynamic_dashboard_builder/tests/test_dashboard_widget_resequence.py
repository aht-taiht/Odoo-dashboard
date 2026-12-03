from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDashboardWidgetResequence(TransactionCase):
    """Kéo-thả sắp xếp phải giữ đúng thứ tự dù các sequence đã sát nhau.

    `sequence` là Integer: cách cũ ghi trung điểm (11+12)/2 = 11.5, ORM cắt
    thành 11 — trùng với widget đứng trước, rồi `_order = 'sequence, id'` xếp
    lại theo id và cú thả "không ăn".
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dashboard = cls.env['dynamic.dashboard.builder'].create({'name': 'Resequence'})
        Widget = cls.env['dynamic.dashboard.builder.widget']
        cls.widget_a = Widget.create({'dashboard_id': cls.dashboard.id, 'type': 'kpi', 'title': 'A', 'sequence': 10})
        cls.widget_b = Widget.create({'dashboard_id': cls.dashboard.id, 'type': 'kpi', 'title': 'B', 'sequence': 11})
        cls.widget_c = Widget.create({'dashboard_id': cls.dashboard.id, 'type': 'kpi', 'title': 'C', 'sequence': 12})

    def _ordered_titles(self):
        return self.env['dynamic.dashboard.builder.widget'].search(
            [('dashboard_id', '=', self.dashboard.id)]
        ).mapped('title')

    def test_resequence_follows_given_order_even_with_adjacent_sequences(self):
        self.env['dynamic.dashboard.builder.widget'].resequence(
            [self.widget_b.id, self.widget_a.id, self.widget_c.id]
        )
        self.assertEqual(self._ordered_titles(), ['B', 'A', 'C'])
