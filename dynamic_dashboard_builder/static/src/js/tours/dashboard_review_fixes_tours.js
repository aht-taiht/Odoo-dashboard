/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

const URL = "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder";

// H2 — lỗi RPC của một widget phải hiện NGAY TRONG widget đó, không bật hộp
// thoại lỗi (và không lặp lại theo chu kỳ làm mới).
registry.category("web_tour.tours").add("dynamic_dashboard_builder_widget_error_state_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget:contains('Widget Lỗi') .o_widget_error",
        },
        {
            trigger: "body:not(:has(.o_error_dialog))",
        },
    ]),
});

// M3 — người chỉ có quyền xem không được thấy nút vào chế độ sửa.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_viewer_cannot_edit_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget:contains('Widget Viewer')",
        },
        {
            trigger: ".o_dashboard_toolbar:not(:has(.o_dashboard_edit_toggle))",
        },
    ]),
});

// M2 — "Area Chart" trong palette phải tạo biểu đồ vùng, không phải biểu đồ đường.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_add_area_chart_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_palette_item:contains('Area Chart')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_canvas .o_dashboard_widget:contains('Area Chart')",
        },
    ]),
});

// M1 — kéo A vào giữa B và C khi sequence đã sát nhau (10, 11, 12).
registry.category("web_tour.tours").add("dynamic_dashboard_builder_reorder_adjacent_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget A') .o_widget_drag_handle",
            async run(helpers) {
                await helpers.drag_and_drop(".o_dashboard_widget:contains('Widget B')");
            },
        },
        {
            // Chờ reloadWidgets() xong: canvas vẽ lại theo thứ tự mới.
            trigger: ".o_dashboard_widget:contains('Widget B') + .o_dashboard_widget:contains('Widget A')",
        },
    ]),
});

// H1 — đổi nguồn dữ liệu của một widget ĐÃ cấu hình số đo không được làm
// hỏng widget (số đo của model cũ không còn hợp lệ với model mới).
registry.category("web_tour.tours").add("dynamic_dashboard_builder_change_model_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Partner')",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('res.partner')",
        },
        {
            trigger: ".o_model_selector input",
            run: "click",
        },
        {
            trigger: ".o_model_selector input[aria-expanded=true]",
            run: "edit Industry",
        },
        {
            trigger: ".o_model_selector .dropdown-item:contains('Industry')",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('res.partner.industry')",
        },
        {
            trigger: "body:not(:has(.o_error_dialog))",
        },
    ]),
});

registry.category("web_tour.tours").add("dynamic_dashboard_builder_new_query_listed_tour", {
    test: true,
    url: URL,
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Trống') h3",
            run: "click",
        },
        {
            trigger: ".o_model_selector input",
            run: "click",
        },
        {
            trigger: ".o_model_selector input[aria-expanded=true]",
            run: "edit Industry",
        },
        {
            trigger: ".o_model_selector .dropdown-item:contains('Industry')",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('res.partner.industry')",
        },
        {
            // Query vừa tạo phải hiện là query đang chọn, không phải "Chưa chọn".
            trigger: ".o_query_selector:has(option:checked:contains('Industry Query'))",
        },
    ]),
});
