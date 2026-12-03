import { Component } from "@odoo/owl";

const WIDGET_TYPES = [
    { type: "kpi", label: "Số KPI", icon: "fa-tachometer" },
    { type: "progress", label: "Tiến độ", icon: "fa-tasks" },
    { type: "bar", label: "Bar Chart", icon: "fa-bar-chart" },
    { type: "line", label: "Line Chart", icon: "fa-line-chart" },
    { type: "pie", label: "Pie Chart", icon: "fa-pie-chart" },
    { type: "area", label: "Area Chart", icon: "fa-area-chart" },
    { type: "table", label: "Bảng dữ liệu", icon: "fa-table" },
    { type: "list", label: "Top List", icon: "fa-list" },
    { type: "activity", label: "Hoạt động", icon: "fa-bell" },
    { type: "alert", label: "Cảnh báo", icon: "fa-exclamation-triangle" },
    { type: "text", label: "Văn bản", icon: "fa-file-text-o" },
];

export class WidgetPalette extends Component {
    static template = "dynamic_dashboard_builder.WidgetPalette";
    static props = { onAddWidget: Function };

    get widgetTypes() {
        return WIDGET_TYPES;
    }
}
