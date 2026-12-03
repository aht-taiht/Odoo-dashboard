import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_auto_create_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        // DB không có dynamic.dashboard.builder nào — component phải tự tạo 1 cái,
        // không được để user thấy lỗi "Missing required value for dashboard_id".
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_palette_item:contains('KPI')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('KPI mới')",
        },
    ],
});
