/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_canvas_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_canvas .o_dashboard_widget:contains('Doanh Thu Test')",
        },
        {
            trigger: ".o_dashboard_canvas .o_dashboard_widget:contains('Ghi chu Test')",
        },
    ]),
});
