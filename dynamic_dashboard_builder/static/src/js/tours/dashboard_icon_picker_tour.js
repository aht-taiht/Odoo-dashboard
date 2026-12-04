/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_icon_picker_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Icon Test')",
            run: "click",
        },
        {
            trigger: ".o_icon_picker .o_icon_swatch[data-icon='fa-trophy']",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Icon Test') .fa.fa-trophy",
        },
    ]),
});
