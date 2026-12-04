/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_groupby_granularity_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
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
    ]),
});
