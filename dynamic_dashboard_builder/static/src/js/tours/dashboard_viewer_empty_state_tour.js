/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_viewer_empty_state_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        // Viewer không có quyền tạo dynamic.dashboard.builder — trên DB rỗng, canvas
        // phải chỉ trống (không lỗi JS), không được cố tự tạo dashboard.
        {
            trigger: ".o_dynamic_dashboard_builder_action",
        },
    ]),
});
