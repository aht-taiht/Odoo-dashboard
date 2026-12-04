import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_groupby_granularity_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Granularity')",
            run: "click",
        },
        {
            trigger: ".o_prop_granularity .o_groupby_granularity_select",
            run: "selectByLabel Month",
        },
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Widget Granularity')",
        },
    ],
});
