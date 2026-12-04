/** @odoo-module **/

import { Component } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";

// Nhãn dựng trong getter để _t chạy sau khi bản dịch đã nạp.
function widgetTypes() {
    return [
        { type: "kpi", label: _t("KPI Number"), icon: "fa-tachometer" },
        { type: "progress", label: _t("Progress"), icon: "fa-tasks" },
        { type: "bar", label: _t("Bar Chart"), icon: "fa-bar-chart" },
        { type: "line", label: _t("Line Chart"), icon: "fa-line-chart" },
        { type: "pie", label: _t("Pie Chart"), icon: "fa-pie-chart" },
        { type: "area", label: _t("Area Chart"), icon: "fa-area-chart" },
        { type: "table", label: _t("Data Table"), icon: "fa-table" },
        { type: "list", label: _t("Top List"), icon: "fa-list" },
        { type: "activity", label: _t("Activity"), icon: "fa-bell" },
        { type: "alert", label: _t("Alert"), icon: "fa-exclamation-triangle" },
        { type: "text", label: _t("Text"), icon: "fa-file-text-o" },
    ];
}

export class WidgetPalette extends Component {
    static template = "dynamic_dashboard_builder.WidgetPalette";
    static props = { onAddWidget: Function };

    get widgetTypes() {
        return widgetTypes();
    }
}
