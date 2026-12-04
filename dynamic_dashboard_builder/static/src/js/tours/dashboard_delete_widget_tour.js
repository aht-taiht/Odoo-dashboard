import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_delete_widget_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget To Delete') .o_widget_delete",
            run: "click",
        },
        {
            trigger: ".modal-footer button.btn-danger:contains('Delete')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_canvas:not(:has(.o_dashboard_widget:contains('Widget To Delete')))",
        },
    ],
});
