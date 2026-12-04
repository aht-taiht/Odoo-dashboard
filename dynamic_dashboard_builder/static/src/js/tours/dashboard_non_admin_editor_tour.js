/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_non_admin_editor_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_palette_item:contains('Bar Chart')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('New Bar Chart')",
            run: "click",
        },
        {
            trigger: ".o_model_selector input",
            run: "click",
        },
        {
            trigger: ".o_model_selector input[aria-expanded=true]",
            run: "edit Sales Order",
        },
        {
            trigger: ".o_model_selector .dropdown-item:contains('Sales Order')",
            run: "click",
        },
        {
            trigger: ".o_prop_model_display:contains('sale.order')",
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
        // Đây là bước chứng minh fix: với user không phải Administrator (không có
        // group_erp_manager), pick Model/Measure ở trên phải KHÔNG bị AccessError,
        // và chart phải render được nhờ resolve_model/resolve_field.
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('New Bar Chart')",
        },
    ]),
});
