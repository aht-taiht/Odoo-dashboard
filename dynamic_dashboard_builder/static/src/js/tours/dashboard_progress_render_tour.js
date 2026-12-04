/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_progress_render_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_progress_ready:contains('Widget Progress Real Data') .o_progress_bar_fill",
        },
    ]),
});
