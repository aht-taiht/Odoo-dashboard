import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_measure_hides_unstored_fields_tour", {
    test: true,
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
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
            run: "edit Un-invoiced",
        },
        // sale.order.amount_to_invoice không store=True -> aggregate sẽ crash
        // tương tự. Field này KHÔNG được phép xuất hiện trong danh sách chọn.
        {
            trigger: ".o_model_field_selector_popover_body:not(:has(.o_model_field_selector_popover_item_name:contains('Un-invoiced')))",
        },
    ],
});
