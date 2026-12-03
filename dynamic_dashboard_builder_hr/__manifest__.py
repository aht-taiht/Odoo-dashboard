{
    'name': 'Dynamic Dashboard Builder - Employees',
    'version': '19.0.1.1.0',
    'category': 'Human Resources/Employees',
    'summary': 'Ready-made HR dashboard: headcount by department and job position',
    'author': 'RobertHoang',
    'maintainer': 'RobertHoang',
    'website': 'https://innovasol.tech',
    'support': 'support@innovasol.tech',
    'images': ['static/description/banner.png'],
    'depends': ['dynamic_dashboard_builder', 'hr'],
    'data': [
        'data/dashboard_data.xml',
        'views/dashboard_menu.xml',
    ],
    'auto_install': True,
    'installable': True,
    'license': 'LGPL-3',
}
