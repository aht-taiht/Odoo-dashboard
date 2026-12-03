import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_table_render_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: ".o_dashboard_widget.o_table_ready:contains('Widget Table Real Data') table.o_table_box tr",
        },
    ],
});
