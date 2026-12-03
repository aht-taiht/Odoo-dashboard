from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase, new_test_user


@tagged('post_install', '-at_install')
class TestDynamicDashboardSecurity(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dashboard = cls.env['dynamic.dashboard.builder'].create({'name': 'Sec Dashboard'})
        cls.viewer = new_test_user(cls.env, login='dashboard_viewer', groups='base.group_user')
        cls.editor = new_test_user(
            cls.env, login='dashboard_editor',
            groups='base.group_user,dynamic_dashboard_builder.group_dashboard_editor',
        )

    def test_viewer_cannot_create_widget(self):
        with self.assertRaises(AccessError):
            self.env['dynamic.dashboard.builder.widget'].with_user(self.viewer).create({
                'dashboard_id': self.dashboard.id,
                'type': 'kpi',
            })

    def test_viewer_can_read_widgets(self):
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        widget.with_user(self.viewer).read(['id'])  # phải không raise

    def test_editor_can_create_widget(self):
        widget = self.env['dynamic.dashboard.builder.widget'].with_user(self.editor).create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        self.assertTrue(widget.id)

    def test_editor_can_write_existing_widget(self):
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        widget.with_user(self.editor).write({'title': 'Đổi tên'})
        self.assertEqual(widget.title, 'Đổi tên')

    def test_editor_can_unlink_widget(self):
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        widget.with_user(self.editor).unlink()
        self.assertFalse(widget.exists())

    def test_viewer_cannot_write_widget(self):
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        with self.assertRaises(AccessError):
            widget.with_user(self.viewer).write({'title': 'Hack'})

    def test_viewer_cannot_unlink_widget(self):
        widget = self.env['dynamic.dashboard.builder.widget'].create({
            'dashboard_id': self.dashboard.id,
            'type': 'kpi',
        })
        with self.assertRaises(AccessError):
            widget.with_user(self.viewer).unlink()

    def test_viewer_cannot_create_dashboard(self):
        with self.assertRaises(AccessError):
            self.env['dynamic.dashboard.builder'].with_user(self.viewer).create({'name': 'Hack Dashboard'})

    def test_viewer_cannot_create_query(self):
        with self.assertRaises(AccessError):
            self.env['dynamic.dashboard.builder.query'].with_user(self.viewer).create({
                'name': 'Q_Hack',
                'model_id': self.env['ir.model']._get('res.partner').id,
            })

    def test_editor_can_crud_dashboard(self):
        dashboard = self.env['dynamic.dashboard.builder'].with_user(self.editor).create({'name': 'Editor Dashboard'})
        dashboard.with_user(self.editor).write({'name': 'Renamed'})
        dashboard.with_user(self.editor).unlink()

    def test_editor_can_crud_query(self):
        query = self.env['dynamic.dashboard.builder.query'].with_user(self.editor).create({
            'name': 'Q_Editor',
            'model_id': self.env['ir.model']._get('res.partner').id,
        })
        query.with_user(self.editor).write({'name': 'Q_Renamed'})
        query.with_user(self.editor).unlink()

    def test_administrator_is_dashboard_editor_out_of_the_box(self):
        """Cài xong là người quản trị dựng được dashboard ngay. Nếu không, trên
        một DB mới KHÔNG ai thấy nút Chế độ sửa — không có cả lối vào để tự gán
        quyền cho mình nếu không biết tìm nhóm Dashboard Editor."""
        editors = self.env.ref('dynamic_dashboard_builder.group_dashboard_editor').all_user_ids
        self.assertIn(self.env.ref('base.user_admin'), editors)
