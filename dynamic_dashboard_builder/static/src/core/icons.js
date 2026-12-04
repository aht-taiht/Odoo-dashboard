/**
 * Odoo 20 bỏ FontAwesome: icon là Material Symbols, vẽ bằng
 * `<i class="oi" data-icon="tên_symbol"/>`.
 *
 * Widget vẫn LƯU tên FontAwesome (`fa-trophy`) như ở các bản 17–19, để dữ liệu
 * của một database nâng từ 19 lên 20 giữ nguyên mà không cần migration; tên chỉ
 * được đổi sang Material Symbol lúc hiển thị. Odoo chỉ đóng gói một phần bộ
 * Material Symbols (web/tooling/icons/icons_wishlist.txt) — mọi tên dưới đây
 * đều nằm trong phần đó, tên ngoài danh sách sẽ hiện ra ô trống.
 */
const FA_TO_SYMBOL = {
    "fa-area-chart": "area_chart",
    "fa-balance-scale": "balance",
    "fa-bar-chart": "bar_chart",
    "fa-bell": "notifications",
    "fa-clock-o": "schedule",
    "fa-crosshairs": "my_location",
    "fa-cubes": "inventory_2",
    "fa-exclamation-triangle": "warning",
    "fa-file-text-o": "description",
    "fa-filter": "filter_alt",
    "fa-folder-open": "folder_open",
    "fa-hand-holding-usd": "payments",
    "fa-handshake-o": "handshake",
    "fa-hourglass-half": "hourglass_top",
    "fa-id-badge": "badge",
    "fa-line-chart": "show_chart",
    "fa-list": "format_list_numbered",
    "fa-lock": "lock",
    "fa-map-marker": "location_on",
    "fa-money": "payments",
    "fa-percent": "percent",
    "fa-pie-chart": "pie_chart",
    "fa-shopping-bag": "shopping_bag",
    "fa-shopping-basket": "shopping_basket",
    "fa-shopping-cart": "shopping_cart",
    "fa-sitemap": "account_tree",
    "fa-square": "square",
    "fa-table": "table_chart",
    "fa-tachometer": "speed",
    "fa-tasks": "checklist",
    "fa-trophy": "trophy",
    "fa-truck": "local_shipping",
    "fa-user": "person",
    "fa-user-times": "person_remove",
    "fa-users": "group",
};

export function iconSymbol(faName) {
    return FA_TO_SYMBOL[faName] || "square";
}
