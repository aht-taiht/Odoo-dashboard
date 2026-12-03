import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_kpi_render_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: ".o_dashboard_widget.o_kpi_ready:contains('Widget KPI Real Data') .o_kpi_value:not(:empty)",
        },
    ],
});
