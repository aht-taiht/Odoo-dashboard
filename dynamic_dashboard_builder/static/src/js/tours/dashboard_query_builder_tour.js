/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_query_builder_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget No Query 2')",
            run: "click",
        },
        {
            trigger: ".o_query_selector",
            run: "selectByLabel + Create new query...",
        },
        {
            trigger: ".o_query_builder_dialog input.o_qb_name_input",
            run: "edit Q_New_Test",
        },
        {
            trigger: ".o_query_builder_dialog .o_model_selector input",
            run: "click",
        },
        {
            trigger: ".o_query_builder_dialog .o_model_selector input[aria-expanded=true]",
            run: "edit Sales Order",
        },
        {
            trigger: ".o_query_builder_dialog .o_model_selector .dropdown-item:contains('Sales Order')",
            run: "click",
        },
        {
            trigger: ".modal .o_qb_save",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('sale.order')",
        },
    ]),
});
