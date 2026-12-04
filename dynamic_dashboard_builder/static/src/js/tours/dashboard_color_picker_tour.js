/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_color_picker_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Color Test')",
            run: "click",
        },
        {
            trigger: ".o_color_picker .o_color_swatch[data-color='jade']",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Color Test') .fa.o_icon_jade",
        },
    ]),
});
