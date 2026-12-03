import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_alert_render_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: ".o_dashboard_widget.o_alert_ready:contains('Widget Alert Real Data') .o_alert_box:contains('bản ghi khớp điều kiện')",
        },
    ],
});
