/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_groupby_hides_unstored_fields_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Unstored Filter')",
            run: "click",
        },
        {
            trigger: ".o_prop_groupby .o_model_field_selector",
            run: "click",
        },
        {
            trigger: ".o_model_field_selector_popover_search input",
            run: "edit Tax Country",
        },
        // sale.order.tax_country_id không store=True -> group by sẽ crash
        // ValueError "Cannot convert ... to SQL because it is not stored".
        // Field này KHÔNG được phép xuất hiện trong danh sách chọn.
        {
            trigger: ".o_model_field_selector_popover_body:not(:has(.o_model_field_selector_popover_item_name:contains('Tax Country')))",
        },
    ]),
});
