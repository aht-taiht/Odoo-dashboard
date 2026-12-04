from odoo.tests.common import HttpCase


class DashboardEnglishUiTourCase(HttpCase):
    """Base cho MỌI tour của bộ dashboard: ghim giao diện về tiếng Anh.

    Tour bấm theo nhãn hiển thị ('Edit mode', 'Sales Order'...), mà nhãn được
    dịch theo ngôn ngữ của user — cả nhãn của Odoo lẫn của module này (i18n/vi.po).
    Khi DB bật vi_VN và user đổi sang tiếng Việt thì 'Edit mode' thành 'Chế độ
    sửa' → tour đỏ dù không ai đụng vào code. Test không được phụ thuộc vào ngôn
    ngữ mà DB tình cờ đang đặt, nên ghim cứng en_US ở đây (chạy trong
    transaction nên không ảnh hưởng cấu hình thật của người dùng).
    """

    def setUp(self):
        super().setUp()
        # Bật en_US trước khi gán: DB tạo bằng --load-language=vi_VN chỉ bật đúng
        # vi_VN, khi đó gán lang='en_US' không có tác dụng và giao diện vẫn là
        # tiếng Việt — đã gặp trên DB demo cài sạch.
        self.env['res.lang']._activate_lang('en_US')
        # Mọi user nội bộ, không riêng admin: tour đăng nhập bằng cả user test
        # tạo trong setUpClass, và giao diện của module giờ cũng đi qua bản dịch.
        self.env['res.users'].with_context(active_test=False).search(
            [('share', '=', False)]
        ).lang = 'en_US'
