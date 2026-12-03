import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_list_render_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: ".o_dashboard_widget.o_list_ready:contains('Widget List Real Data') ul.o_list_box li",
        },
    ],
});
