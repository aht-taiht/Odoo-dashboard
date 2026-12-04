/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_golden_path_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        // 1. Vào Chế độ sửa
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_palette",
        },
        // 2. Thêm widget Bar Chart từ palette
        {
            trigger: ".o_palette_item:contains('Bar Chart')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart')",
        },
        // 3. Chọn widget vừa thêm
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart')",
            run: "click",
        },
        {
            trigger: ".o_property_panel input.o_widget_title_input",
        },
        // 4. Chọn Model = Sales Order
        {
            trigger: ".o_model_selector input",
            run: "click",
        },
        {
            trigger: ".o_model_selector input[aria-expanded=true]",
            run: "edit Sales Order",
        },
        {
            trigger: ".o_model_selector .dropdown-item:contains('Sales Order')",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('sale.order')",
        },
        // 5. Chọn Số đo = Total (amount_total)
        {
            trigger: ".o_prop_measure .o_model_field_selector",
            run: "click",
        },
        {
            trigger: ".o_model_field_selector_popover_item_name:contains('Total')",
            run: "click",
        },
        {
            trigger: ".o_prop_measure_display:contains('amount_total')",
        },
        // 6. Chart phải render với dữ liệu thật
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('New Bar Chart')",
        },
        // 7. Đổi màu sang gold
        {
            trigger: ".o_color_picker .o_color_swatch[data-color='gold']",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart') .fa.o_icon_gold",
        },
        // 8. Kéo giãn độ rộng ra tối đa
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart')",
            async run() {
                const widget = Array.from(document.querySelectorAll(".o_dashboard_widget")).find((el) =>
                    el.textContent.includes("New Bar Chart")
                );
                const handle = widget.querySelector(".o_widget_resize_h");
                const rect = handle.getBoundingClientRect();
                const opts = { bubbles: true, cancelable: true, view: window };
                handle.dispatchEvent(new MouseEvent("mousedown", { ...opts, clientX: rect.x + 2, clientY: rect.y + 2 }));
                document.dispatchEvent(new MouseEvent("mousemove", { ...opts, clientX: rect.x + 2000, clientY: rect.y + 2 }));
                document.dispatchEvent(new MouseEvent("mouseup", { ...opts, clientX: rect.x + 2000, clientY: rect.y + 2 }));
            },
        },
        {
            trigger: ".o_dashboard_widget.o_resize_saved:contains('New Bar Chart')",
        },
        // 9. Thoát Chế độ sửa — palette và property panel phải biến mất
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dynamic_dashboard_builder_action:not(:has(.o_dashboard_palette))",
        },
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('New Bar Chart')",
        },
    ]),
});
