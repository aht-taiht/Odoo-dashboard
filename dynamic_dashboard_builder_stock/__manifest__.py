{
    'name': 'Dynamic Dashboard Builder - Inventory',
    'version': '19.0.1.2.0',
    'category': 'Inventory/Inventory',
    'summary': 'Ready-made Inventory dashboard: stock by product and location, open transfers, low-stock alerts',
    'author': 'RobertHoang',
    'maintainer': 'RobertHoang',
    'website': 'https://innovasol.tech',
    'support': 'support@innovasol.tech',
    'images': ['static/description/banner.png'],
    'depends': ['dynamic_dashboard_builder', 'stock'],
    'data': [
        'data/dashboard_data.xml',
        'views/dashboard_menu.xml',
    ],
    'auto_install': True,
    'installable': True,
    'license': 'LGPL-3',
}
