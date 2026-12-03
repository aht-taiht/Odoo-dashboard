import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_select_groupby_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget GroupBy')",
            run: "click",
        },
        {
            trigger: ".o_prop_groupby .o_model_field_selector",
            run: "click",
        },
        {
            trigger: ".o_model_field_selector_popover_item_name:contains('Salesperson')",
            run: "click",
        },
        {
            trigger: ".o_prop_groupby_display:contains('user_id')",
        },
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Widget GroupBy')",
        },
    ],
});
