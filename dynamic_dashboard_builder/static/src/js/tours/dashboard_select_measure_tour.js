/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_select_measure_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget With Model')",
            run: "click",
        },
        {
            trigger: ".o_prop_measure .o_model_field_selector",
            run: "click",
        },
        {
            trigger: ".o_model_field_selector_popover_item_name:contains('Total')",
            run: "click",
        },
        {
            trigger: ".o_prop_measure_display:contains('amount_total')",
        },
    ]),
});
