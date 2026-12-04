/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_realtime_refresh_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_kpi_ready[data-refresh-count='1']:contains('Widget Realtime')",
        },
        // Widget được seed với chu kỳ 5 giây — sau ~5s phải tự fetch lại lần 2,
        // không cần người dùng thao tác gì. Timeout mặc định của bước tour
        // (10s) đủ rộng hơn chu kỳ 5s để chờ.
        {
            trigger: ".o_dashboard_widget.o_kpi_ready[data-refresh-count='2']:contains('Widget Realtime')",
        },
    ]),
});
