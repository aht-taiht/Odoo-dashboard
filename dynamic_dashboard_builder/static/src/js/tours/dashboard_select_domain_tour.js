import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_select_domain_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget With Model')",
            run: "click",
        },
        {
            trigger: ".o_prop_domain .o_domain_selector a:contains('New Rule')",
            run: "click",
        },
        {
            trigger: ".o_prop_domain .o_tree_editor_condition",
        },
    ],
});
