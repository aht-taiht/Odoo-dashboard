/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_refresh_interval_config_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Refresh Config')",
            run: "click",
        },
        {
            trigger: ".o_widget_refresh_interval_select",
            run: "selectByLabel 1 minute",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Refresh Config')",
        },
    ]),
});
