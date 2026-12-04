import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_resize_v_tour", {
    url: "/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => [
        {
            trigger: "button.o_dashboard_edit_toggle",
            run: "click",
        },
        {
            trigger: ".o_dashboard_widget:contains('Widget Resize V') .o_widget_resize_v",
            async run() {
                const widget = Array.from(document.querySelectorAll(".o_dashboard_widget")).find((el) =>
                    el.textContent.includes("Widget Resize V")
                );
                const handle = widget.querySelector(".o_widget_resize_v");
                const rect = handle.getBoundingClientRect();
                const opts = { bubbles: true, cancelable: true, view: window };
                handle.dispatchEvent(new MouseEvent("mousedown", { ...opts, clientX: rect.x + 2, clientY: rect.y + 2 }));
                document.dispatchEvent(new MouseEvent("mousemove", { ...opts, clientX: rect.x + 2, clientY: rect.y + 2000 }));
                document.dispatchEvent(new MouseEvent("mouseup", { ...opts, clientX: rect.x + 2, clientY: rect.y + 2000 }));
            },
        },
        {
            trigger: ".o_dashboard_widget.o_resize_saved:contains('Widget Resize V')",
        },
    ],
});
