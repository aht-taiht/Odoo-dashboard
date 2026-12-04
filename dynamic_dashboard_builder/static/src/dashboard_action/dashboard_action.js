/** @odoo-module **/

import { Component, useState, onWillStart, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { listenSizeChange } from "@web/core/ui/ui_service";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { standardActionServiceProps } from "@web/webclient/actions/action_service";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { DashboardCanvas } from "../components/dashboard_canvas";
import { WidgetPalette } from "../components/widget_palette";
import { PropertyPanel } from "../components/property_panel";
import { QueryBuilderDialog } from "../components/query_builder_dialog";

const WIDGET_FIELDS = ["type", "title", "chart_type", "color", "icon", "grid_column", "sequence", "query_id", "height", "target_value", "content", "limit", "refresh_interval", "cumulative"];
const CHART_TYPES = ["bar", "line", "pie", "area"];
// Hàm chứ không phải hằng: _t phải chạy khi bản dịch đã nạp, tức lúc người
// dùng bấm thêm widget, không phải lúc file JS được đọc.
function defaultTitle(type) {
    return {
        kpi: _t("New KPI"),
        progress: _t("New Progress"),
        bar: _t("New Bar Chart"),
        line: _t("New Line Chart"),
        pie: _t("New Pie Chart"),
        area: _t("New Area Chart"),
        table: _t("New Data Table"),
        list: _t("New Top List"),
        activity: _t("New Activity"),
        alert: _t("New Alert"),
        text: _t("New Text"),
    }[type];
}

// Các giá trị của query chỉ có nghĩa với MỘT model cụ thể. Đổi model thì chúng
// phải về trống cùng lúc: server từ chối query có Số đo / Nhóm theo thuộc model
// khác (_check_fields_belong_to_model), và domain cũ nhắc tới field của model cũ.
const MODEL_BOUND_QUERY_VALUES = {
    measure_field_id: false,
    group_by_field_id: false,
    group_by_granularity: false,
    domain: "[]",
};

export class DashboardBuilderAction extends Component {
    static template = "dynamic_dashboard_builder.DashboardBuilderAction";
    static components = { DashboardCanvas, WidgetPalette, PropertyPanel };
    static props = { ...standardActionServiceProps };

    setup() {
        this.orm = useService("orm");
        // Odoo 17: user là service (từ 18 mới thành module @web/core/user).
        this.user = useService("user");
        this.dialog = useService("dialog");
        this.notification = useService("notification");
        this.state = useState({
            dashboardId: null,
            widgets: [],
            isEditMode: false,
            selectedWidgetId: null,
            selectedQuery: null,
            queries: [],
            allowedModels: [],
            // Chỉ editor mới thấy nút vào chế độ sửa. Quyền ghi vẫn do ACL phía
            // server quyết; đây là để viewer không bấm vào một chế độ mà mọi
            // thao tác trong đó đều trả AccessError.
            canEdit: false,
        });
        onWillStart(async () => {
            const [canEdit] = await Promise.all([
                this.user.hasGroup("dynamic_dashboard_builder.group_dashboard_editor"),
                this.loadDashboard(),
            ]);
            this.state.canEdit = canEdit;
        });
        // env.isSmall là getter trên env, không phải state phản ứng của component
        // này — đổi bề rộng qua ngưỡng sẽ không tự vẽ lại. Odoo export sẵn
        // listenSizeChange cho đúng việc đó; nó chỉ bắn khi ĐỔI hẳn khung kích
        // thước chứ không bắn theo từng pixel kéo chuột.
        onWillUnmount(listenSizeChange(() => this.render()));
    }

    async reloadQueries() {
        this.state.queries = await this.orm.searchRead("dynamic.dashboard.builder.query", [], ["id", "name"]);
    }

    async reloadAllowedModels() {
        this.state.allowedModels = await this.orm.call("dynamic.dashboard.builder.query", "get_selectable_models", []);
    }

    openQueryBuilderDialog() {
        const widget = this.selectedWidget;
        if (!widget) {
            return;
        }
        this.dialog.add(QueryBuilderDialog, {
            allowedModels: this.state.allowedModels,
            onSave: async (newQueryId) => {
                await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { query_id: newQueryId });
                await this.reloadQueries();
                await this.reloadWidgets();
                await this.loadSelectedQuery();
            },
        });
    }

    async selectExistingQuery(queryId) {
        const widget = this.selectedWidget;
        if (!widget) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { query_id: queryId });
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    onQuerySelectorChange(value) {
        if (value === "__new__") {
            this.openQueryBuilderDialog();
        } else {
            this.selectExistingQuery(parseInt(value, 10));
        }
    }

    get selectedWidget() {
        return this.state.widgets.find((w) => w.id === this.state.selectedWidgetId) || null;
    }

    async selectWidget(widgetId) {
        this.state.selectedWidgetId = widgetId;
        await this.loadSelectedQuery();
    }

    async loadSelectedQuery() {
        const widget = this.selectedWidget;
        if (!widget || !widget.query_id) {
            this.state.selectedQuery = null;
            return;
        }
        const [query] = await this.orm.read(
            "dynamic.dashboard.builder.query",
            [widget.query_id[0]],
            ["model_id", "measure_field_id", "aggregator", "group_by_field_id", "group_by_granularity", "domain"],
        );
        if (query.model_id) {
            const modelRecord = await this.orm.call("dynamic.dashboard.builder.query", "resolve_model", [], { model_id: query.model_id[0] });
            query.modelTechnical = modelRecord.model;
        } else {
            query.modelTechnical = "";
        }
        if (query.measure_field_id) {
            const fieldRecord = await this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [query.modelTechnical], { field_id: query.measure_field_id[0] });
            query.measureFieldName = fieldRecord.name;
        } else {
            query.measureFieldName = "";
        }
        if (query.group_by_field_id) {
            const groupByRecord = await this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [query.modelTechnical], { field_id: query.group_by_field_id[0] });
            query.groupByFieldName = groupByRecord.name;
            query.groupByFieldType = groupByRecord.type;
        } else {
            query.groupByFieldName = "";
            query.groupByFieldType = "";
        }
        this.state.selectedQuery = query;
    }

    async onSelectMeasureField(fieldPath) {
        const widget = this.selectedWidget;
        if (!widget || !widget.query_id || !this.state.selectedQuery) {
            return;
        }
        const modelTechnical = this.state.selectedQuery.modelTechnical;
        const fieldRecord = await this.orm.call(
            "dynamic.dashboard.builder.query", "resolve_field", [modelTechnical], { field_name: fieldPath },
        );
        if (!fieldRecord) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.query", [widget.query_id[0]], { measure_field_id: fieldRecord.id });
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    async onSelectGroupByField(fieldPath) {
        const widget = this.selectedWidget;
        if (!widget || !widget.query_id || !this.state.selectedQuery) {
            return;
        }
        const modelTechnical = this.state.selectedQuery.modelTechnical;
        const fieldRecord = await this.orm.call(
            "dynamic.dashboard.builder.query", "resolve_field", [modelTechnical], { field_name: fieldPath },
        );
        if (!fieldRecord) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.query", [widget.query_id[0]], { group_by_field_id: fieldRecord.id });
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    async onUpdateDomain(domain) {
        const widget = this.selectedWidget;
        if (!widget || !widget.query_id) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.query", [widget.query_id[0]], { domain });
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    async onUpdateGroupByGranularity(granularity) {
        const widget = this.selectedWidget;
        if (!widget || !widget.query_id) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.query", [widget.query_id[0]], { group_by_granularity: granularity || false });
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    async onSelectModel(technicalName, label) {
        const widget = this.selectedWidget;
        if (!widget) {
            return;
        }
        let modelRecord;
        try {
            modelRecord = await this.orm.call(
                "dynamic.dashboard.builder.query", "resolve_model", [], { model_name: technicalName },
            );
        } catch (error) {
            // Chỉ khi SERVER thực sự từ chối model (ValidationError vì denylist,
            // AccessError vì thiếu quyền) thì mới nói là do model — lúc đó
            // error.data.message có câu giải thích cụ thể. Mọi lỗi khác (mất
            // mạng, phiên hết hạn, server đang nạp lại asset, xung đột ghi
            // đồng thời) mà cũng báo "không thể chọn model này" là đổ lỗi sai
            // chỗ: người dùng sẽ đi đổi model trong khi model chẳng có vấn đề gì.
            this.notification.add(
                error.data?.message ||
                    _t("Could not reach the server to check the model. Please try again."),
                { type: "danger" },
            );
            return;
        }
        if (!modelRecord) {
            return;
        }
        if (widget.query_id) {
            await this.switchQueryModel(widget, modelRecord, label);
        } else {
            const [newQueryId] = await this.orm.create("dynamic.dashboard.builder.query", [{
                name: label + " Query",
                model_id: modelRecord.id,
            }]);
            await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { query_id: newQueryId });
            // Không nạp lại thì dropdown Query thiếu option cho query mới và
            // hiện "Chưa chọn", như thể widget vẫn chưa có nguồn dữ liệu.
            await this.reloadQueries();
        }
        await this.reloadWidgets();
        await this.loadSelectedQuery();
    }

    /**
     * Widget ĐÃ có query, người dùng chọn một model làm nguồn dữ liệu mới.
     *
     * Query có thể đang được widget khác dùng chung — tính năng "dùng lại query"
     * cho phép nhiều widget, kể cả ở dashboard khác, trỏ cùng một query. Nên có
     * hai hướng, và cả hai đều đúng ở một góc nhìn:
     *   - sửa tại chỗ: mọi widget dùng chung query này đổi model theo;
     *   - tách: tạo query mới cho riêng widget này, query cũ (và các widget khác)
     *     giữ nguyên.
     *
     * @param {Object} widget       widget đang chọn; widget.query_id = [id, tên]
     * @param {Object} modelRecord  { id, model, display_name } từ resolve_model
     * @param {string} label        nhãn model người dùng vừa chọn
     */
    async switchQueryModel(widget, modelRecord, label) {
        const queryId = widget.query_id[0];
        // Chọn lại đúng model đang dùng: không có gì để đổi — đừng xoá số đo,
        // nhóm theo và bộ lọc người dùng đã dựng.
        if (this.state.selectedQuery?.model_id?.[0] === modelRecord.id) {
            return;
        }
        // Chính sách lai: query chỉ widget này dùng thì sửa tại chỗ (không sinh
        // query thừa); đang dùng chung thì tách query mới cho riêng widget này,
        // để không âm thầm đổi nguồn dữ liệu của widget khác — có thể nằm ở
        // dashboard người khác đang xem. Đếm phía server (sudo) vì ir.rule ẩn
        // bớt widget với editor; đếm từ client sẽ thiếu.
        const usageCount = await this.orm.call(
            "dynamic.dashboard.builder.query", "get_widget_usage_count", [[queryId]],
        );
        if (usageCount <= 1) {
            // MỘT lần write: ràng buộc server kiểm bản ghi SAU khi ghi, ghi
            // model trước rồi mới xoá field sẽ bị từ chối ở bước đầu.
            await this.orm.write("dynamic.dashboard.builder.query", [queryId], {
                model_id: modelRecord.id,
                ...MODEL_BOUND_QUERY_VALUES,
            });
            return;
        }
        const [newQueryId] = await this.orm.create("dynamic.dashboard.builder.query", [{
            name: label + " Query",
            model_id: modelRecord.id,
        }]);
        await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { query_id: newQueryId });
        await this.reloadQueries();
    }

    async updateWidgetTitle(widgetId, title) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], { title });
        await this.reloadWidgets();
    }

    async updateWidgetContent(widgetId, content) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], { content });
        await this.reloadWidgets();
    }

    async updateWidgetTarget(widgetId, targetValue) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], { target_value: targetValue });
        await this.reloadWidgets();
    }

    async updateWidgetCumulative(widgetId, cumulative) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], { cumulative });
        await this.reloadWidgets();
    }

    async updateWidgetRefreshInterval(widgetId, refreshInterval) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], { refresh_interval: refreshInterval });
        await this.reloadWidgets();
    }

    async loadDashboard() {
        // Action gọi từ menu riêng của 1 app (vd Sales > Dashboard) truyền sẵn
        // dashboard_id qua context để mở đúng dashboard mẫu của app đó — không
        // đụng tới nhánh "dashboard đầu tiên / tự tạo" bên dưới (menu Dashboard
        // gốc, không truyền context, vẫn giữ nguyên hành vi cũ).
        const contextDashboardId = this.props.action?.context?.dashboard_id;
        if (contextDashboardId) {
            const dashboards = await this.orm.searchRead("dynamic.dashboard.builder", [["id", "=", contextDashboardId]], ["id"]);
            // Không tìm thấy (đã xoá) hoặc ir.rule chặn (không đủ quyền/nhóm) →
            // để canvas trống thay vì âm thầm rơi về dashboard khác không liên quan.
            this.state.dashboardId = dashboards.length ? dashboards[0].id : null;
        } else {
            const dashboards = await this.orm.searchRead("dynamic.dashboard.builder", [], ["id"], { limit: 1 });
            if (dashboards.length) {
                this.state.dashboardId = dashboards[0].id;
            } else {
                // Non-dev user không bao giờ được thấy lỗi kỹ thuật "thiếu dashboard_id"
                // — tự tạo dashboard đầu tiên nếu DB chưa có cái nào. Viewer (không có
                // quyền tạo dynamic.dashboard.builder) sẽ không tạo được — giữ hành vi cũ
                // (canvas trống, không lỗi) thay vì để lộ AccessError ngay khi mở menu.
                try {
                    const [newDashboardId] = await this.orm.create("dynamic.dashboard.builder", [{ name: "Dashboard" }]);
                    this.state.dashboardId = newDashboardId;
                } catch {
                    return;
                }
            }
        }
        if (!this.state.dashboardId) {
            return;
        }
        await this.reloadWidgets();
        await this.reloadQueries();
        await this.reloadAllowedModels();
    }

    async reloadWidgets() {
        this.state.widgets = await this.orm.searchRead(
            "dynamic.dashboard.builder.widget",
            [["dashboard_id", "=", this.state.dashboardId]],
            WIDGET_FIELDS,
            { order: "sequence asc" },
        );
    }

    /** Mở hộp thoại in của trình duyệt. CSS @media print ẩn toolbar/palette/
     * property panel và các handle chỉ dùng khi sửa, nên bản in chỉ còn nội
     * dung dashboard. Biểu đồ Chart.js vẽ trên <canvas> nên in ra nguyên vẹn —
     * đây là lý do không dùng báo cáo QWeb phía server (server không chạy được
     * Chart.js, PDF sẽ mất sạch biểu đồ).
     */
    printDashboard() {
        window.print();
    }

    /** "Xuất PDF" dùng chung hộp thoại in — người dùng chọn đích đến là
     * "Save as PDF" / "Lưu thành PDF". Báo trước một câu để không ai bỡ ngỡ
     * khi thấy hộp thoại in hiện lên thay vì file tải ngay.
     */
    exportPdf() {
        this.notification.add(_t('In the print dialog, choose "Save as PDF" as the destination to save the file.'), {
            type: "info",
        });
        window.print();
    }

    async shareLink() {
        const url = window.location.href;
        // navigator.clipboard chỉ tồn tại trong secure context (https hoặc
        // localhost). Khi truy cập server dev qua IP LAN thì không có, nên phải
        // có đường lùi — và nếu cả hai đều hỏng thì vẫn hiện URL ra để copy tay,
        // tuyệt đối không im lặng nuốt lỗi.
        try {
            await navigator.clipboard.writeText(url);
            this.notification.add(_t("Dashboard link copied to the clipboard."), { type: "success" });
            return;
        } catch {
            // rơi xuống đường lùi bên dưới
        }
        try {
            const textarea = document.createElement("textarea");
            textarea.value = url;
            textarea.setAttribute("readonly", "");
            textarea.style.position = "fixed";
            textarea.style.opacity = "0";
            document.body.appendChild(textarea);
            textarea.select();
            const copied = document.execCommand("copy");
            document.body.removeChild(textarea);
            if (!copied) {
                throw new Error("execCommand copy failed");
            }
            this.notification.add(_t("Dashboard link copied to the clipboard."), { type: "success" });
        } catch {
            this.notification.add(_t("Could not copy automatically. Dashboard link: %s", url), {
                type: "warning",
                sticky: true,
            });
        }
    }

    toggleEditMode() {
        this.state.isEditMode = !this.state.isEditMode;
        if (!this.state.isEditMode) {
            this.state.selectedWidgetId = null;
        }
    }

    async addWidget(type) {
        const isChart = CHART_TYPES.includes(type);
        const maxSequence = this.state.widgets.reduce((max, w) => Math.max(max, w.sequence), 0);
        const vals = {
            dashboard_id: this.state.dashboardId,
            type: isChart ? "chart" : type,
            title: defaultTitle(type),
            grid_column: type === "kpi" ? 3 : 6,
            sequence: maxSequence + 10,
        };
        if (isChart) {
            vals.chart_type = type;
        }
        await this.orm.create("dynamic.dashboard.builder.widget", [vals]);
        await this.reloadWidgets();
    }

    deleteWidget(widgetId) {
        const widget = this.state.widgets.find((w) => w.id === widgetId);
        const title = (widget && widget.title) || _t("this widget");
        this.dialog.add(ConfirmationDialog, {
            title: _t("Delete widget"),
            body: _t('Are you sure you want to delete "%s"? This cannot be undone.', title),
            confirmLabel: _t("Delete"),
            confirmClass: "btn-danger",
            confirm: async () => {
                await this.orm.unlink("dynamic.dashboard.builder.widget", [widgetId]);
                if (this.state.selectedWidgetId === widgetId) {
                    this.state.selectedWidgetId = null;
                }
                await this.reloadWidgets();
            },
            cancel: () => {},
        });
    }

    /** Thả widget vào vị trí mới: dựng lại TOÀN BỘ thứ tự rồi để server đánh
     * sequence 10, 20, 30... Không ghi trung điểm giữa hai widget — sequence là
     * Integer, (11 + 12) / 2 bị cắt về 11, trùng widget đứng trước và cú thả mất.
     */
    async reorderWidget(draggedId, previousId, nextId) {
        const ids = this.state.widgets.map((w) => w.id).filter((id) => id !== draggedId);
        let index = ids.length;
        if (previousId && ids.includes(previousId)) {
            index = ids.indexOf(previousId) + 1;
        } else if (nextId && ids.includes(nextId)) {
            index = ids.indexOf(nextId);
        }
        ids.splice(index, 0, draggedId);
        await this.orm.call("dynamic.dashboard.builder.widget", "resequence", [ids]);
        await this.reloadWidgets();
    }

    async resizeWidget(widgetId, vals) {
        await this.orm.write("dynamic.dashboard.builder.widget", [widgetId], vals);
        await this.reloadWidgets();
    }

    async selectColor(color) {
        const widget = this.selectedWidget;
        if (!widget) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { color });
        await this.reloadWidgets();
    }

    async selectIcon(icon) {
        const widget = this.selectedWidget;
        if (!widget) {
            return;
        }
        await this.orm.write("dynamic.dashboard.builder.widget", [widget.id], { icon });
        await this.reloadWidgets();
    }
}

registry.category("actions").add("dynamic_dashboard_builder.action", DashboardBuilderAction);
