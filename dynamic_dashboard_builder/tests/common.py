from odoo.tests.common import HttpCase


class DashboardEnglishUiTourCase(HttpCase):
    """Base cho các tour có assert chuỗi giao diện tiếng Anh ('Sales Order'...).

    Những tour này chọn model/field qua dropdown bằng TÊN HIỂN THỊ, mà tên hiển
    thị được dịch theo ngôn ngữ của user. Khi DB bật thêm vi_VN và user admin
    đổi sang tiếng Việt thì 'Sales Order' thành 'Đơn bán hàng' → toàn bộ nhóm
    tour này đỏ dù không ai đụng vào code. Test không được phụ thuộc vào ngôn
    ngữ mà DB tình cờ đang đặt, nên ghim cứng en_US ở đây (chạy trong
    transaction nên không ảnh hưởng cấu hình thật của người dùng).
    """

    def setUp(self):
        super().setUp()
        # Bật en_US trước khi gán: DB tạo bằng --load-language=vi_VN chỉ bật đúng
        # vi_VN, khi đó gán lang='en_US' không có tác dụng và giao diện vẫn là
        # tiếng Việt — đã gặp trên DB demo cài sạch.
        self.env['res.lang']._activate_lang('en_US')
        self.env['res.users'].search([('login', '=', 'admin')]).lang = 'en_US'
