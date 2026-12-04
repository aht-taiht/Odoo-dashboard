/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_pie_multi_color_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Pie Multi Slice')",
            async run() {
                const widget = Array.from(document.querySelectorAll(".o_dashboard_widget")).find((el) =>
                    el.textContent.includes("Pie Multi Slice")
                );
                const canvas = widget.querySelector("canvas");
                const chartInstance = Chart.getChart(canvas);
                const bg = chartInstance.data.datasets[0].backgroundColor;
                const colors = Array.isArray(bg) ? bg : [bg];
                const uniqueColors = new Set(colors);
                if (colors.length < 2 || uniqueColors.size < 2) {
                    throw new Error(
                        "Pie chart phai co nhieu mau khac nhau cho nhieu lat, hien tai backgroundColor: " +
                            JSON.stringify(bg)
                    );
                }
            },
        },
    ]),
});
