import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_full_e2e_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        // 1. Vào Chế độ sửa
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_palette",
        },

        // 2. Thêm đủ 11 loại widget từ palette
        { trigger: ".o_palette_item:contains('Số KPI')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('KPI mới')" },
        { trigger: ".o_palette_item:contains('Tiến độ')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Tiến độ mới')" },
        { trigger: ".o_palette_item:contains('Bar Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Bar Chart mới')" },
        { trigger: ".o_palette_item:contains('Line Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Line Chart mới')" },
        { trigger: ".o_palette_item:contains('Pie Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Pie Chart mới')" },
        { trigger: ".o_palette_item:contains('Area Chart')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Area Chart mới')" },
        { trigger: ".o_palette_item:contains('Bảng dữ liệu')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Bảng dữ liệu mới')" },
        { trigger: ".o_palette_item:contains('Top List')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Danh sách mới')" },
        { trigger: ".o_palette_item:contains('Hoạt động')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Hoạt động mới')" },
        { trigger: ".o_palette_item:contains('Cảnh báo')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Cảnh báo mới')" },
        { trigger: ".o_palette_item:contains('Văn bản')", run: "click" },
        { trigger: ".o_dashboard_widget:contains('Văn bản mới')" },

        // 3. Gắn Model/Measure cho Bar Chart -> chart render dữ liệu thật
        {
            trigger: ".o_dashboard_widget:contains('Bar Chart mới')",
            run: "click",
        },
        { trigger: ".o_model_selector input", run: "click" },
        { trigger: ".o_model_selector input[aria-expanded=true]", run: "edit Sales Order" },
        { trigger: ".o_model_selector .dropdown-item:contains('Sales Order')", run: "click" },
        { trigger: ".o_prop_model_display:contains('sale.order')" },
        { trigger: ".o_prop_measure .o_model_field_selector", run: "click" },
        { trigger: ".o_model_field_selector_popover_item_name:contains('Total')", run: "click" },
        { trigger: ".o_prop_measure_display:contains('amount_total')" },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('Bar Chart mới')" },

        // 4. Gắn Model/Measure + Bộ lọc (điều kiện, không phải code) cho Pie Chart
        {
            trigger: ".o_dashboard_widget:contains('Pie Chart mới')",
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
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('Pie Chart mới')" },

        // 5. Chỉnh sửa: đổi tiêu đề widget KPI
        {
            trigger: ".o_dashboard_widget:contains('KPI mới')",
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
            trigger: ".o_dashboard_widget:contains('Văn bản mới') .o_widget_drag_handle",
            async run({ drag_and_drop }) {
                await drag_and_drop(".o_dashboard_widget:contains('Doanh thu tong')");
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
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('Bar Chart mới')" },
        { trigger: ".o_dashboard_widget.o_chart_ready:contains('Pie Chart mới')" },
    ],
});
