/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_text_content_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Text')",
            run: "click",
        },
        // Model/Query không liên quan tới widget Văn bản — không được hiện.
        {
            trigger: ".o_property_panel:not(:has(.o_query_selector))",
        },
        {
            trigger: ".o_widget_content_input",
            run: "edit Ghi chu quan trong ve doanh so thang nay",
        },
        {
            trigger: ".o_property_panel h3",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Text') .o_text_box:contains('Ghi chu quan trong')",
        },
    ]),
});
