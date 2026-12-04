/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

/** Số trên KPI, trục Y và tooltip biểu đồ theo dấu phân cách của ngôn ngữ
 * người xem (res.lang), không theo locale của trình duyệt.
 */
function numberFormatSteps(thousands, decimal, axisPattern) {
    return () => [
        {
            trigger: `.o_dashboard_widget.o_kpi_ready:contains('KPI Thousands') .o_kpi_value:contains('${thousands}')`,
        },
        {
            trigger: `.o_dashboard_widget.o_kpi_ready:contains('KPI Decimal') .o_kpi_value:contains('${decimal}')`,
        },
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Chart Thousands') canvas",
            run() {
                const canvas = document.querySelector(
                    ".o_dashboard_widget.o_chart_ready canvas"
                );
                const chart = window.Chart.getChart(canvas);
                const labels = chart.scales.y.ticks.map((tick) => tick.label);
                if (!labels.some((label) => axisPattern.test(label))) {
                    throw new Error(`Nhãn trục Y ${JSON.stringify(labels)} sai định dạng ${axisPattern}`);
                }
                // Cột/đường: Chart.js đưa ctx.parsed dạng {x, y}, không phải con số.
                const tip = chart.options.plugins.tooltip.callbacks.label({
                    parsed: { x: 0, y: 1234567 },
                    label: "NF Big",
                    dataset: { data: [1234567] },
                });
                if (tip.trim() !== thousands) {
                    throw new Error(`Tooltip "${tip}" phải là "${thousands}"`);
                }
            },
        },
    ];
}

registry.category("web_tour.tours").add("dynamic_dashboard_builder_number_format_en_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: numberFormatSteps("1,234,567", "2.5", /^\d{1,3}(,\d{3})+$/),
});

registry.category("web_tour.tours").add("dynamic_dashboard_builder_number_format_vi_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: numberFormatSteps("1.234.567", "2,5", /^\d{1,3}(\.\d{3})+$/),
});
