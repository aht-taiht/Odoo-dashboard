from odoo.modules.module import get_manifest
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.tools import file_open
from odoo.tools.convert import convert_file


@tagged('post_install', '-at_install')
class TestDashboardPackaging(TransactionCase):

    def test_core_does_not_depend_on_business_apps(self):
        """Bộ dựng dashboard dùng được với bất kỳ model nào; bắt khách cài Sales
        chỉ để có bộ dựng là sai. Dashboard mẫu theo app nằm ở module riêng."""
        depends = get_manifest('dynamic_dashboard_builder')['depends']
        self.assertNotIn('sale', depends)

    def test_sample_dashboards_survive_module_update(self):
        """Người dùng sửa dashboard mẫu rồi nâng cấp module: phần đã sửa phải còn.

        Nạp lại đúng file data ở chế độ update — y như `-u` hay bản cập nhật từ
        Odoo Apps — rồi kiểm tiêu đề widget đã sửa không bị ghi đè.
        """
        # Module mẫu = mọi module đã cài phụ thuộc trực tiếp vào module lõi. Không
        # lọc theo tiền tố tên: bản phát hành Odoo Apps đổi tên module, và một
        # mẫu LIKE gõ cứng sẽ âm thầm khớp 0 module -> skipTest -> xanh giả.
        modules = self.env['ir.module.module.dependency'].search([
            ('name', '=', 'dynamic_dashboard_builder'),
            ('module_id.state', '=', 'installed'),
        ]).module_id
        if not modules:
            self.skipTest("Chưa cài module dashboard mẫu nào")
        for module in modules:
            with self.subTest(module=module.name):
                xmlid = self.env['ir.model.data'].search([
                    ('module', '=', module.name),
                    ('model', '=', 'dynamic.dashboard.builder.widget'),
                ], limit=1)
                widget = self.env['dynamic.dashboard.builder.widget'].browse(xmlid.res_id)
                widget.title = 'Tiêu đề người dùng tự đặt'
                convert_file(self.env, module.name, 'data/dashboard_data.xml', {}, mode='update')
                widget.invalidate_recordset()
                self.assertEqual(widget.title, 'Tiêu đề người dùng tự đặt')

    def test_store_descriptions_link_the_whole_family(self):
        """Trang Odoo Apps của mỗi module phải giới thiệu và dẫn link tới mọi module
        dashboard khác cùng bộ, đúng series (19.0, 18.0...) của chính nó: khách vào
        trang CRM phải tìm được bộ dựng và các dashboard mẫu khác."""
        core = 'dynamic_dashboard_builder'
        family = [core] + sorted(self.env['ir.module.module.dependency'].search([
            ('name', '=', core),
        ]).module_id.mapped('name'))
        self.assertGreater(len(family), 1, "Không tìm thấy module mẫu nào phụ thuộc module lõi")
        series = '.'.join(get_manifest(core)['version'].split('.')[:2])
        for module in family:
            with file_open(f'{module}/static/description/index.html') as f:
                html = f.read()
            for other in family:
                if other == module:
                    continue
                with self.subTest(page=module, link=other):
                    self.assertIn(f'https://apps.odoo.com/apps/modules/{series}/{other}"', html)

    def test_sample_dashboard_menus_are_reachable(self):
        """Mỗi module mẫu gắn mục Dashboard vào menu của một app. Nếu menu gốc
        của app đó đang tắt (vd `sale` tự cài mà không có app Sales =
        sale_management), mục Dashboard tồn tại nhưng không ai mở được."""
        modules = self.env['ir.module.module.dependency'].search([
            ('name', '=', 'dynamic_dashboard_builder'),
            ('module_id.state', '=', 'installed'),
        ]).module_id
        if not modules:
            self.skipTest("Chưa cài module dashboard mẫu nào")
        Menu = self.env['ir.ui.menu'].with_context(active_test=False)
        menu_ids = self.env['ir.model.data'].search([
            ('module', 'in', modules.mapped('name')),
            ('model', '=', 'ir.ui.menu'),
        ]).mapped('res_id')
        self.assertTrue(menu_ids)
        for menu in Menu.browse(menu_ids):
            with self.subTest(menu=menu.complete_name):
                node = menu
                while node:
                    self.assertTrue(node.active, f"Menu '{node.complete_name}' đang tắt")
                    node = node.parent_id
