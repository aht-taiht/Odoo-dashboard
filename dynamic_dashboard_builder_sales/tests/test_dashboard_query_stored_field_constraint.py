from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestDashboardQueryStoredFieldConstraint(TransactionCase):
    """Phòng thủ theo chiều sâu cho bug non-stored field (xem
    test_dashboard_measure_hides_unstored_fields_tour.py /
    test_dashboard_groupby_hides_unstored_fields_tour.py cho lớp UI) — model
    tự chặn ở mọi đường ghi khác, không chỉ UI.
    """

    def test_measure_field_id_rejects_non_stored_field(self):
        field = self.env['ir.model.fields']._get('sale.order', 'amount_undiscounted')
        self.assertFalse(field.store)
        with self.assertRaises(ValidationError):
            self.env['dynamic.dashboard.builder.query'].create({
                'name': 'Bad Query',
                'model_id': self.env['ir.model']._get('sale.order').id,
                'measure_field_id': field.id,
            })

    def test_group_by_field_id_rejects_non_stored_field(self):
        field = self.env['ir.model.fields']._get('sale.order', 'tax_country_id')
        self.assertFalse(field.store)
        with self.assertRaises(ValidationError):
            self.env['dynamic.dashboard.builder.query'].create({
                'name': 'Bad Query 2',
                'model_id': self.env['ir.model']._get('sale.order').id,
                'group_by_field_id': field.id,
            })

    def test_stored_measure_field_still_accepted(self):
        field = self.env['ir.model.fields']._get('sale.order', 'amount_total')
        self.assertTrue(field.store)
        query = self.env['dynamic.dashboard.builder.query'].create({
            'name': 'Good Query',
            'model_id': self.env['ir.model']._get('sale.order').id,
            'measure_field_id': field.id,
        })
        self.assertEqual(query.measure_field_id, field)
