{
    'name': 'Dynamic Dashboard Builder - Sales',
    'version': '19.0.1.2.1',
    'live_test_url': 'https://odoo19.innovasol.tech',
    'category': 'Sales/Sales',
    'summary': 'Ready-made Sales dashboard: revenue, average order, sales by month, team, salesperson and customer',
    'author': 'RobertHoang',
    'maintainer': 'RobertHoang',
    'website': 'https://innovasol.tech',
    'support': 'support@innovasol.tech',
    'images': ['static/description/banner.png'],
    # sale_management, KHÔNG phải sale: `sale` tạo menu gốc Sales ở trạng thái
    # tắt, chỉ app Sales (sale_management) mới bật nó. Phụ thuộc `sale` thì module
    # này tự cài cả trên DB không có app Sales (vd chỉ eCommerce) và treo mục
    # Dashboard dưới một menu không ai mở được.
    'depends': ['dynamic_dashboard_builder', 'sale_management'],
    'data': [
        'data/dashboard_data.xml',
        'views/dashboard_menu.xml',
    ],
    'auto_install': True,
    'installable': True,
    'license': 'LGPL-3',
}
