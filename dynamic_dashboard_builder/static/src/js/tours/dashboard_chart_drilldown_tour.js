/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_chart_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_chart_ready:contains('Doanh thu theo trạng thái')",
        },
        {
            trigger: ".o_dashboard_widget:contains('Doanh thu theo trạng thái') canvas",
            // Chart.js vẽ lên canvas nên không có phần tử DOM cho từng cột —
            // click mặc định của tour nhắm vào tâm canvas, rơi đúng khoảng giữa
            // hai cột. Ở đây bắn chuột vào 20% chiều ngang để chắc chắn trúng
            // cột ĐẦU TIÊN (nhóm sắp theo giá trị nên 'draft' đứng trước 'sale').
            run(helpers) {
                const canvas = helpers.anchor;
                const rect = canvas.getBoundingClientRect();
                const clientX = rect.left + rect.width * 0.2;
                const clientY = rect.top + rect.height * 0.7;
                for (const type of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {
                    canvas.dispatchEvent(
                        new MouseEvent(type, { clientX, clientY, bubbles: true, cancelable: true })
                    );
                }
            },
        },
        {
            // Phải rời dashboard sang list view của model nguồn.
            trigger: ".o_list_view",
        },
        {
            // Chỉ nhóm được click, không phải cả model: click cột 'draft' thì
            // đơn draft có mặt...
            trigger: ".o_list_view .o_data_row:contains('SO_DRILL_DRAFT')",
        },
        {
            // ...và đơn 'sale' KHÔNG được lọt vào. Nếu code quên AND domain của
            // nhóm thì cả hai cùng hiện và bước này bắt được.
            trigger: ".o_list_view:not(:has(.o_data_row:contains('SO_DRILL_SALE')))",
        },
    ]),
});
