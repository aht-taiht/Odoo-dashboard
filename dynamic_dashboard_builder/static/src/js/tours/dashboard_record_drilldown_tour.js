/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

// Widget Danh sách: click một dòng → form view của ĐÚNG bản ghi đó.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_list_record_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_list_ready:contains('Top đơn hàng')",
        },
        {
            trigger: ".o_list_box .o_dashboard_clickable_row:contains('SO_REC_BIG')",
            run: "click",
        },
        {
            // Phải là FORM view (không phải list) của bản ghi được click.
            trigger: ".o_form_view",
        },
        {
            trigger: ".o_form_view:contains('SO_REC_BIG')",
        },
        {
            // Và đúng một bản ghi — bản ghi kia không được kéo theo.
            trigger: ".o_form_view:not(:contains('SO_REC_SMALL'))",
        },
    ]),
});

// Widget Bảng: mỗi dòng là một nhóm → click mở danh sách bản ghi của nhóm đó,
// lọc theo query AND điều kiện group by.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_table_group_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_table_ready:contains('Doanh thu theo trạng thái')",
        },
        {
            // Nhãn là chuỗi hiển thị của selection, không phải giá trị kỹ thuật:
            // sale.order.state 'draft' hiện ra là "Quotation".
            trigger: ".o_table_box tr.o_dashboard_clickable_row:contains('Quotation')",
            run: "click",
        },
        {
            trigger: ".o_list_view",
        },
        {
            trigger: ".o_list_view .o_data_row:contains('SO_ALERT_DRAFT')",
        },
        {
            // Nhóm khác không được lọt vào.
            trigger: ".o_list_view:not(:has(.o_data_row:contains('SO_ALERT_SALE')))",
        },
    ]),
});

// Widget KPI: con số tổng hợp trên toàn query → click mở danh sách các bản ghi
// tạo nên con số đó (lọc theo domain của query).
registry.category("web_tour.tours").add("dynamic_dashboard_builder_kpi_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_kpi_ready:contains('Doanh thu đã chốt')",
        },
        {
            trigger: ".o_kpi_box",
            run: "click",
        },
        {
            trigger: ".o_list_view",
        },
        {
            // Query lọc state = sale, nên chỉ đơn đã xác nhận có mặt...
            trigger: ".o_list_view .o_data_row:contains('SO_ALERT_SALE')",
        },
        {
            // ...đơn nháp không được lọt vào (bằng chứng domain của query
            // được áp dụng, không phải mở trắng cả model).
            trigger: ".o_list_view:not(:has(.o_data_row:contains('SO_ALERT_DRAFT')))",
        },
    ]),
});

// Widget Tiến độ: cũng là một con số trên toàn query, hành xử như KPI.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_progress_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_progress_ready:contains('Tiến độ doanh thu')",
        },
        {
            trigger: ".o_progress_box",
            run: "click",
        },
        {
            trigger: ".o_list_view",
        },
        {
            trigger: ".o_list_view .o_data_row:contains('SO_ALERT_SALE')",
        },
        {
            trigger: ".o_list_view:not(:has(.o_data_row:contains('SO_ALERT_DRAFT')))",
        },
    ]),
});

// Widget Cảnh báo: click → danh sách các bản ghi khớp điều kiện cảnh báo.
registry.category("web_tour.tours").add("dynamic_dashboard_builder_alert_drilldown_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        {
            trigger: ".o_dashboard_widget.o_alert_ready:contains('Đơn nháp cần xử lý')",
        },
        {
            trigger: ".o_alert_box",
            run: "click",
        },
        {
            trigger: ".o_list_view",
        },
        {
            // Chỉ bản ghi khớp điều kiện cảnh báo (state = draft)...
            trigger: ".o_list_view .o_data_row:contains('SO_ALERT_DRAFT')",
        },
        {
            // ...còn đơn đã xác nhận thì không.
            trigger: ".o_list_view:not(:has(.o_data_row:contains('SO_ALERT_SALE')))",
        },
    ]),
});
