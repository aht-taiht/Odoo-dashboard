/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_full_e2e_tour", {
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

        // 2. Thêm đủ 11 loại widget từ palette
        { trigger: ".o_palette_item:contains('KPI Number')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New KPI')" },
        { trigger: ".o_palette_item:contains('Progress')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Progress')" },
        { trigger: ".o_palette_item:contains('Bar Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Bar Chart')" },
        { trigger: ".o_palette_item:contains('Line Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Line Chart')" },
        { trigger: ".o_palette_item:contains('Pie Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Pie Chart')" },
        { trigger: ".o_palette_item:contains('Area Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Area Chart')" },
        { trigger: ".o_palette_item:contains('Data Table')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Data Table')" },
        { trigger: ".o_palette_item:contains('Top List')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Top List')" },
        { trigger: ".o_palette_item:contains('Activity')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Activity')" },
        { trigger: ".o_palette_item:contains('Alert')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Alert')" },
        { trigger: ".o_palette_item:contains('Text')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('New Text')" },

        // 3. Gắn Model/Measure cho Bar Chart -> chart render dữ liệu thật
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart')",
            run: "click",
        },
        { trigger: ".o_model_selector input", run: "click" },
        { trigger: ".o_model_selector input[aria-expanded=true]", run: "edit Sales Order" },
        { trigger: ".o_model_selector .dropdown-item:contains('Sales Order')", run: "click" },
        { trigger: ".o_prop_model_display:contains('sale.order')" },
        { trigger: ".o_prop_measure .o_model_field_selector", run: "click" },
        { trigger: ".o_model_field_selector_popover_item_name:contains('Total')", run: "click" },
        { trigger: ".o_prop_measure_display:contains('amount_total')" },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('New Bar Chart')" },

        // 4. Gắn Model/Measure + Bộ lọc (điều kiện, không phải code) cho Pie Chart
        {
            trigger: ".o_dashboard_widget:contains('New Pie Chart')",
            run: "click",
        },
        { trigger: ".o_model_selector input", run: "click" },
        { trigger: ".o_model_selector input[aria-expanded=true]", run: "edit Sales Order" },
        { trigger: ".o_model_selector .dropdown-item:contains('Sales Order')", run: "click" },
        { trigger: ".o_prop_model_display:contains('sale.order')" },
        { trigger: ".o_prop_measure .o_model_field_selector", run: "click" },
        { trigger: ".o_model_field_selector_popover_item_name:contains('Untaxed Amount')", run: "click" },
        { trigger: ".o_prop_measure_display:contains('amount_untaxed')" },
        { trigger: ".o_prop_domain .o_domain_selector a:contains('New Rule')", run: "click" },
        { trigger: ".o_prop_domain .o_tree_editor_condition" },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('New Pie Chart')" },

        // 5. Chỉnh sửa: đổi tiêu đề widget KPI
        {
            trigger: ".o_dashboard_widget:contains('New KPI')",
            run: "click",
        },
        {
            trigger: ".o_property_panel input.o_widget_title_input",
            run: "edit Doanh thu tong",
        },
        // run:"edit" chỉ gõ chữ, sự kiện "change" (mà onTitleChange lắng nghe)
        // chỉ bắn khi input mất focus — click ra ngoài để xác nhận rồi mới đợi.
        {
            trigger: ".o_property_panel h3",
            run: "click",
        },
        { trigger: ".o_dashboard_widget:contains('Doanh thu tong')" },

        // 6. Kéo thả: đưa widget Văn bản lên trước widget KPI vừa đổi tên
        {
            trigger: ".o_dashboard_widget:contains('New Text') .o_widget_drag_handle",
            async run(helpers) {
                await helpers.drag_and_drop(".o_dashboard_widget:contains('Doanh thu tong')");
            },
        },

        // 7. Thoát Chế độ sửa — mọi thứ vẫn còn nguyên
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dynamic_dashboard_builder_action:not(:has(.o_dashboard_palette))",
        },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('New Bar Chart')" },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('New Pie Chart')" },
    ]),
});
