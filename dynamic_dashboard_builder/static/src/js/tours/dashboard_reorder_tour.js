import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_reorder_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget A') .o_widget_drag_handle",
            async run({ drag_and_drop }) {
                await drag_and_drop(".o_dashboard_widget:contains('Widget B')");
            },
        },
    ],
});
