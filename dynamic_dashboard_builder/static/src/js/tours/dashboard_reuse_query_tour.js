import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_reuse_query_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget B No Query')",
            run: "click",
        },
        {
            trigger: ".o_query_selector",
            run: "selectByLabel Q_Shared",
        },
        {
            trigger: ".o_prop_model_display:contains('sale.order')",
        },
    ],
});
