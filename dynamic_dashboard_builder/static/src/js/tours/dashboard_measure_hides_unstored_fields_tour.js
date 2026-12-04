/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_measure_hides_unstored_fields_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Unstored Measure')",
            run: "click",
        },
        {
            trigger: ".o_prop_measure .o_model_field_selector",
            run: "click",
        },
        {
            trigger: ".o_model_field_selector_popover_search input",
            run: "edit Amount Before Discount",
        },
        // sale.order.amount_undiscounted không store=True -> aggregate sẽ crash
        // tương tự. Field này KHÔNG được phép xuất hiện trong danh sách chọn.
        // (Odoo 17 lưu amount_to_invoice nên không dùng field đó làm ví dụ được.)
        {
            trigger: ".o_model_field_selector_popover_body:not(:has(.o_model_field_selector_popover_item_name:contains('Amount Before Discount')))",
        },
    ]),
});
