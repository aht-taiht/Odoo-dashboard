/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

function widgetEl(title) {
    return [...document.querySelectorAll(".o_dashboard_widget")].find(
        (el) => el.querySelector("h3")?.textContent.trim() === title
    );
}

/** Chart.js vẽ lên canvas nên không có DOM để assert vị trí chú thích — phải
 * hỏi thẳng instance qua Owl devtools, giống cách tour cộng dồn đọc dữ liệu.
 */
function chartOf(title) {
    const apps = window.__OWL_DEVTOOLS__?.apps || [];
    for (const app of apps) {
        const stack = [app.root];
        while (stack.length) {
            const node = stack.pop();
            if (!node) continue;
            const comp = node.component;
            if (
                comp?.constructor?.name === "DashboardWidget" &&
                comp.props?.widget?.title === title &&
                comp.chart
            ) {
                return comp.chart;
            }
            if (node.children) stack.push(...Object.values(node.children));
        }
    }
    return null;
}

registry.category("web_tour.tours").add("dynamic_dashboard_builder_mobile_layout_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget:contains('KPI Alpha')",
        },
        {
            // Hai KPI đầu cùng một dòng, KPI thứ ba xuống dòng mới == đúng 2 ô
            // mỗi dòng. Chỉ assert "cùng dòng" là chưa đủ: lưới 12 cột cũ cũng
            // đặt cả BỐN KPI trên một dòng nên vẫn qua.
            trigger: ".o_dashboard_widget:contains('KPI Gamma')",
            run() {
                const canvasW = document.querySelector(".o_dashboard_canvas").clientWidth;
                const a = widgetEl("KPI Alpha").getBoundingClientRect();
                const b = widgetEl("KPI Beta").getBoundingClientRect();
                const c = widgetEl("KPI Gamma").getBoundingClientRect();

                if (Math.abs(a.top - b.top) > 2) {
                    throw new Error(
                        `KPI Alpha và Beta phải cùng dòng, top ${Math.round(a.top)} vs ${Math.round(b.top)}`
                    );
                }
                if (c.top <= a.top + 10) {
                    throw new Error(
                        `KPI Gamma phải xuống dòng thứ hai (2 ô/dòng), nhưng top ${Math.round(c.top)} ngang với ${Math.round(a.top)}`
                    );
                }
                if (a.width < canvasW * 0.4) {
                    throw new Error(
                        `KPI phải chiếm khoảng nửa dòng, đang ${Math.round(a.width)}px trên canvas ${canvasW}px`
                    );
                }
            },
        },
        {
            // Con số bị cắt cụt nguy hiểm hơn con số xấu: 1.234.567 hiện thành
            // 1.234 thì người đọc sai mà không biết mình đang đọc sai.
            trigger: ".o_dashboard_widget:contains('KPI Alpha')",
            run() {
                const el = widgetEl("KPI Alpha");
                const box = el.querySelector(".o_kpi_box").getBoundingClientRect();
                const val = el.querySelector(".o_kpi_value");
                const valRect = val.getBoundingClientRect();
                if (valRect.width > box.width + 1) {
                    throw new Error(
                        `Giá trị KPI "${val.textContent.trim()}" rộng ${Math.round(valRect.width)}px ` +
                            `tràn khỏi ô ${Math.round(box.width)}px nên bị cắt`
                    );
                }
            },
        },
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Bar Full Width')",
            run() {
                const canvasW = document.querySelector(".o_dashboard_canvas").clientWidth;
                const w = widgetEl("Bar Full Width").getBoundingClientRect().width;
                if (w < canvasW * 0.85) {
                    throw new Error(
                        `Biểu đồ phải chiếm trọn dòng, đang ${Math.round(w)}px trên canvas ${canvasW}px`
                    );
                }
            },
        },
        {
            // Chú thích bên phải ăn mất gần nửa bề ngang ở màn hẹp, khiến hình
            // tròn co lại và nhãn bị cắt thành "Se…".
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Pie Legend')",
            run() {
                const chart = chartOf("Pie Legend");
                if (!chart) {
                    throw new Error("Không đọc được instance biểu đồ tròn");
                }
                const position = chart.options.plugins.legend.position;
                if (position !== "bottom") {
                    throw new Error(
                        `Chú thích biểu đồ tròn phải xuống đáy ở màn hẹp, đang là "${position}"`
                    );
                }
            },
        },
        {
            // Kéo sắp xếp và kéo đổi kích thước đều là tay cầm 8-14px, dưới
            // ngưỡng chạm 44px — chế độ sửa không dành cho màn hình này.
            trigger: ".o_dashboard_canvas",
            run() {
                if (document.querySelector(".o_dashboard_edit_toggle")) {
                    throw new Error("Nút 'Chế độ sửa' phải ẩn dưới 768px");
                }
                if (!document.querySelector(".o_dashboard_print")) {
                    throw new Error("Nút In phải vẫn còn trên mobile");
                }
            },
        },
    ]),
});
