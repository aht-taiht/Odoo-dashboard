/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

/** Đọc dữ liệu Chart.js đang vẽ của widget theo tiêu đề. Chart.js vẽ lên canvas
 * nên không có DOM để assert — phải hỏi thẳng instance của Chart.js.
 */
function chartValues(title) {
    // Hỏi thẳng Chart.js: Chart.getChart(canvas) trả instance đang vẽ trên canvas.
    // Không đi qua cây component của __OWL_DEVTOOLS__ — cấu trúc nội bộ đó đổi
    // giữa OWL 2 (Odoo 17–19) và OWL 3 (Odoo 20), tour sẽ hỏng khi nâng cấp.
    const widget = [...document.querySelectorAll(".o_dashboard_widget")].find(
        (el) => el.querySelector("h3")?.textContent.trim() === title
    );
    const canvas = widget?.querySelector("canvas");
    const chart = canvas && window.Chart?.getChart(canvas);
    return chart ? chart.data.datasets[0].data : null;
}

registry.category("web_tour.tours").add("dynamic_dashboard_builder_cumulative_chart_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Doanh thu cộng dồn')",
        },
        {
            // Dữ liệu dựng: 3 ngày với giá trị 100 / 200 / 300.
            // Không cộng dồn → [100, 200, 300]; cộng dồn → [100, 300, 600].
            trigger: ".o_dashboard_widget:contains('Doanh thu cộng dồn')",
            run() {
                const values = chartValues("Doanh thu cộng dồn");
                if (!values) {
                    throw new Error("Không đọc được dữ liệu biểu đồ");
                }
                const expected = [100, 300, 600];
                const actual = values.map(Number);
                const same =
                    actual.length === expected.length &&
                    actual.every((v, i) => Math.abs(v - expected[i]) < 0.01);
                if (!same) {
                    throw new Error(
                        `Biểu đồ phải cộng dồn ${JSON.stringify(expected)} nhưng đang là ${JSON.stringify(actual)}`
                    );
                }
            },
        },
        {
            // Biểu đồ KHÔNG bật cộng dồn trên cùng dashboard phải giữ giá trị gốc,
            // chứng minh cộng dồn là tùy chọn theo widget chứ không đổi toàn cục.
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Doanh thu từng ngày')",
            run() {
                const values = chartValues("Doanh thu từng ngày");
                const expected = [100, 200, 300];
                const actual = (values || []).map(Number);
                const same =
                    actual.length === expected.length &&
                    actual.every((v, i) => Math.abs(v - expected[i]) < 0.01);
                if (!same) {
                    throw new Error(
                        `Biểu đồ thường phải là ${JSON.stringify(expected)} nhưng đang là ${JSON.stringify(actual)}`
                    );
                }
            },
        },
    ]),
});
