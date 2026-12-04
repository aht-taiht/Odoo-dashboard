/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_resize_h_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            // Chờ chính tay cầm: widget có sẵn từ trước khi bật chế độ sửa, nên
            // trigger chỉ là widget sẽ khớp trước khi tay cầm kịp vẽ ra.
            trigger: ".o_dashboard_widget:contains('Widget Resize H') .o_widget_resize_h",
            async run() {
                const widget = Array.from(document.querySelectorAll(".o_dashboard_widget")).find((el) =>
                    el.textContent.includes("Widget Resize H")
                );
                const handle = widget.querySelector(".o_widget_resize_h");
                const rect = handle.getBoundingClientRect();
                const opts = { bubbles: true, cancelable: true, view: window };
                handle.dispatchEvent(new MouseEvent("mousedown", { ...opts, clientX: rect.x + 2, clientY: rect.y + 2 }));
                document.dispatchEvent(new MouseEvent("mousemove", { ...opts, clientX: rect.x + 2000, clientY: rect.y + 2 }));
                document.dispatchEvent(new MouseEvent("mouseup", { ...opts, clientX: rect.x + 2000, clientY: rect.y + 2 }));
            },
        },
        {
            trigger: ".o_dashboard_widget.o_resize_saved:contains('Widget Resize H')",
        },
    ]),
});
