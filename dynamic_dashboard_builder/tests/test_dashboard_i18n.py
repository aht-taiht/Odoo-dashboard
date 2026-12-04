import re

from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.tools.translate import TranslationModuleReader

# Chữ có dấu tiếng Việt. Chuỗi gốc (msgid) phải là tiếng Anh: Odoo coi mọi chuỗi
# trong code là en_US, nên chuỗi gốc tiếng Việt thì người dùng tiếng Anh thấy
# tiếng Việt và không có cách nào dịch ngược lại.
VIETNAMESE_LETTERS = re.compile(
    '[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]',
    re.IGNORECASE,
)

# Từ mượn giữ nguyên trong giao diện tiếng Việt. Odoo xuất bản dịch trùng chuỗi
# gốc thành rỗng, nên phải liệt kê để không bị coi là "chưa dịch".
SAME_IN_VIETNAMESE = frozenset({
    'Dashboard', 'Dashboard Editor', 'Dynamic Dashboard', 'KPI', 'Query', 'Widgets',
    'ID', 'Model', 'Bar Chart', 'Line Chart', 'Pie Chart', 'Area Chart',
    # Odoo 20 xuất cả tên module ra .po; tên thương hiệu giữ nguyên ở tiếng Việt.
    'Dynamic Dashboard Builder', 'Dynamic Dashboard Builder - CRM',
})


@tagged('post_install', '-at_install')
class TestDashboardTranslations(TransactionCase):
    """Giao diện gốc tiếng Anh, tiếng Việt đi qua i18n/vi.po của từng module."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.modules = cls.env['ir.module.module'].search([
            ('name', '=like', 'dynamic_dashboard_builder%'), ('state', '=', 'installed'),
        ]).mapped('name')
        # DB cài sạch chưa có vi_VN: bật rồi nạp bản dịch như khi người dùng thêm
        # ngôn ngữ trong Cài đặt.
        cls.env['res.lang']._activate_lang('vi_VN')
        cls.env['ir.module.module']._load_module_terms(cls.modules, ['vi_VN'], overwrite=True)

    def _terms(self, lang=None):
        reader = TranslationModuleReader(self.env.cr, modules=self.modules, lang=lang)
        for module, _type, name, res_id, source, value, _comments in reader:
            if module in self.modules:
                yield module, f'{name}:{res_id}', source, value

    def test_source_strings_are_english(self):
        vietnamese = [
            f'{module} {where}: {source!r}'
            for module, where, source, _value in self._terms()
            if VIETNAMESE_LETTERS.search(source)
        ]
        self.assertFalse(vietnamese, 'Chuỗi gốc còn tiếng Việt:\n' + '\n'.join(vietnamese))

    def test_every_string_has_a_vietnamese_translation(self):
        missing = [
            f'{module} {where}: {source!r}'
            for module, where, source, value in self._terms('vi_VN')
            if not value and source.strip() not in SAME_IN_VIETNAMESE
        ]
        self.assertFalse(missing, 'Chưa có bản dịch tiếng Việt:\n' + '\n'.join(missing))

    def test_server_errors_follow_the_user_language(self):
        Query = self.env['dynamic.dashboard.builder.query']
        users_model = self.env['ir.model']._get('res.users')
        with self.assertRaises(ValidationError) as english:
            Query.with_context(lang='en_US').create({'name': 'Q', 'model_id': users_model.id})
        self.assertIn('technical system model', str(english.exception))
        with self.assertRaises(ValidationError) as vietnamese:
            Query.with_context(lang='vi_VN').create({'name': 'Q', 'model_id': users_model.id})
        self.assertIn('model kỹ thuật', str(vietnamese.exception))

    def test_widget_type_labels_follow_the_user_language(self):
        Widget = self.env['dynamic.dashboard.builder.widget']
        english = dict(Widget.with_context(lang='en_US').fields_get(['type'])['type']['selection'])
        vietnamese = dict(Widget.with_context(lang='vi_VN').fields_get(['type'])['type']['selection'])
        self.assertEqual(english['chart'], 'Chart')
        self.assertEqual(vietnamese['chart'], 'Biểu đồ')

    def test_dashboard_and_widget_titles_are_translatable(self):
        # Dashboard mẫu cài kèm phải hiện đúng ngôn ngữ người xem.
        Widget = self.env['dynamic.dashboard.builder.widget']
        self.assertTrue(Widget._fields['title'].translate)
        self.assertTrue(self.env['dynamic.dashboard.builder']._fields['name'].translate)
