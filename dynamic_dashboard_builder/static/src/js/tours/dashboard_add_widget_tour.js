import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_add_widget_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_palette_item:contains('KPI Number')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_canvas .o_dashboard_widget:contains('New KPI')",
        },
    ],
});
