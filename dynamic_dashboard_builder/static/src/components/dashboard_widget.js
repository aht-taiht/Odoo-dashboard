/** @odoo-module **/

import { Component, useState, onMounted, onWillUnmount, onWillUpdateProps, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { Domain } from "@web/core/domain";
import { loadBundle } from "@web/core/assets";
import { _t } from "@web/core/l10n/translation";
import { formatFloat } from "@web/core/utils/numbers";

const PIE_COLOR_PALETTE = ["#C8102E", "#B8860B", "#0F766E", "#3730A3", "#831843", "#0891B2", "#65A30D", "#EA580C"];

// Widget nào đủ gọn để đứng nửa dòng trên điện thoại. Phân loại theo LOẠI chứ
// không theo grid_column: grid_column là độ rộng người dùng kéo cho màn hình
// lớn, mượn nó làm tín hiệu cho mobile sẽ khiến việc kéo resize trên desktop
// âm thầm đổi bố cục điện thoại — hai việc không liên quan gì đến nhau.
const COMPACT_WIDGET_TYPES = ["kpi", "progress", "alert"];

// Dưới ngưỡng này, chú thích đặt bên phải ăn gần nửa bề ngang khiến hình tròn
// co lại và nhãn bị cắt cụt ("Search engine" -> "Se…"), nên đẩy xuống đáy.
const LEGEND_BOTTOM_MAX_WIDTH = 400;

export class DashboardWidget extends Component {
    static template = "dynamic_dashboard_builder.DashboardWidget";
    static props = {
        widget: Object,
        isEditMode: Boolean,
        isSelected: Boolean,
        onDelete: Function,
        onSelect: Function,
        onResize: Function,
    };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        // Dữ liệu cần để mở list view khi click vào cột/lát — gán trong
        // renderChartIfNeeded, dùng lại trong openGroupRecords.
        this.chartDrilldown = null;
        // Model + bộ lọc gốc của widget Bảng (mỗi dòng là một nhóm).
        this.groupDrilldown = null;
        // Model nguồn của các dòng đang hiện (widget Danh sách / Hoạt động) —
        // cần để mở form view của bản ghi được click.
        this.recordModel = null;
        // Model + bộ lọc cho các widget hiển thị MỘT con số trên toàn query
        // (KPI, Tiến độ, Cảnh báo) — click mở danh sách bản ghi đứng sau con số.
        this.wholeQueryDrilldown = null;
        this.canvasRef = useRef("canvas");
        this.rootRef = useRef("root");
        this.chart = null;
        this.refreshTimer = null;
        this.currentRefreshSeconds = 0;
        this.state = useState({
            kpiValue: null,
            progressPercent: 0,
            progressValue: null,
            tableRows: [],
            listRows: [],
            activityRows: [],
            alertCount: null,
            error: null,
        });
        onMounted(() => {
            this.renderWidgetData();
            this.setupRefreshTimer(this.props.widget.refresh_interval);
        });
        onWillUpdateProps((nextProps) => {
            // Luôn thử render lại: query_id có thể không đổi nhưng field BÊN TRONG
            // query (measure_field_id, domain, group_by_field_id...) đã đổi.
            // Mỗi nhánh renderWidgetData tự thoát sớm nếu chưa đủ dữ liệu.
            this.renderWidgetData(nextProps);
            this.setupRefreshTimer(nextProps.widget.refresh_interval);
        });
        onWillUnmount(() => {
            if (this.chart) {
                this.chart.destroy();
            }
            this.clearRefreshTimer();
        });
    }

    setupRefreshTimer(refreshInterval) {
        const seconds = parseInt(refreshInterval, 10) || 0;
        if (seconds === this.currentRefreshSeconds) {
            return;
        }
        this.clearRefreshTimer();
        this.currentRefreshSeconds = seconds;
        if (seconds > 0) {
            this.refreshTimer = setInterval(() => this.renderWidgetData(), seconds * 1000);
        }
    }

    clearRefreshTimer() {
        if (this.refreshTimer) {
            clearInterval(this.refreshTimer);
            this.refreshTimer = null;
        }
    }

    get iconClass() {
        const icon = this.props.widget.icon || "fa-square";
        const color = this.props.widget.color || "primary";
        return `fa ${icon} o_icon_${color}`;
    }

    /** Widget một-con-số thì nửa dòng vẫn đọc được trên điện thoại; biểu đồ,
     * bảng và danh sách thì không, nên chiếm trọn dòng. SCSS đọc class này ở
     * breakpoint mobile.
     */
    get isCompact() {
        return COMPACT_WIDGET_TYPES.includes(this.props.widget.type);
    }

    legendPositionFor(width) {
        return width < LEGEND_BOTTOM_MAX_WIDTH ? "bottom" : "right";
    }

    get widgetStyle() {
        let style = `grid-column: span ${this.props.widget.grid_column};`;
        if (this.props.widget.height) {
            style += ` height: ${this.props.widget.height}px;`;
        }
        return style;
    }

    get progressLabel() {
        if (this.state.progressValue == null) {
            return "";
        }
        return `${this.state.progressValue} / ${this.formatNumber(this.props.widget.target_value || 0)}`;
    }

    get alertMessage() {
        if (this.state.alertCount == null) {
            return "";
        }
        return _t("%s matching records", this.state.alertCount);
    }

    formatNumber(value) {
        if (value == null) {
            return "0";
        }
        // Dấu phân cách theo ngôn ngữ của người xem (res.lang): "7.210" với
        // tiếng Việt là 7210, còn người đọc tiếng Anh sẽ hiểu là 7,21.
        return formatFloat(value, { digits: [false, 3], trailingZeros: false });
    }

    onDeleteClick(ev) {
        ev.stopPropagation();
        this.props.onDelete(this.props.widget.id);
    }

    onWidgetClick() {
        if (this.props.isEditMode) {
            this.props.onSelect(this.props.widget.id);
        }
    }

    onResizeHStart(ev) {
        ev.preventDefault();
        ev.stopPropagation();
        const rootEl = ev.currentTarget.closest(".o_dashboard_widget");
        const canvasEl = rootEl.closest(".o_dashboard_canvas");
        // Đọc số cột từ chính lưới đang áp dụng thay vì hardcode 12: SCSS định
        // nghĩa lưới khác nhau theo breakpoint, để hằng số ở đây là hai nguồn
        // sự thật cho cùng một con số, và bước kéo sẽ sai lặng lẽ khi lệch nhau.
        const columnCount = getComputedStyle(canvasEl).gridTemplateColumns.split(" ").length;
        const colWidth = canvasEl.getBoundingClientRect().width / columnCount;
        const startX = ev.clientX;
        const startSpan = this.props.widget.grid_column;
        let currentSpan = startSpan;

        const onMove = (e) => {
            const dx = e.clientX - startX;
            const deltaCols = Math.round(dx / colWidth);
            currentSpan = Math.max(2, Math.min(12, startSpan + deltaCols));
            rootEl.style.gridColumn = `span ${currentSpan}`;
        };
        const onUp = async () => {
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", onUp);
            if (currentSpan !== startSpan) {
                await this.props.onResize(this.props.widget.id, { grid_column: currentSpan });
            }
            rootEl.classList.add("o_resize_saved");
        };
        document.addEventListener("mousemove", onMove);
        document.addEventListener("mouseup", onUp);
    }

    onResizeVStart(ev) {
        ev.preventDefault();
        ev.stopPropagation();
        const rootEl = ev.currentTarget.closest(".o_dashboard_widget");
        const startY = ev.clientY;
        const startHeight = rootEl.offsetHeight;
        let currentHeight = startHeight;

        const onMove = (e) => {
            const dy = e.clientY - startY;
            currentHeight = Math.max(140, Math.min(700, startHeight + dy));
            rootEl.style.height = `${currentHeight}px`;
        };
        const onUp = async () => {
            document.removeEventListener("mousemove", onMove);
            document.removeEventListener("mouseup", onUp);
            if (currentHeight !== startHeight) {
                await this.props.onResize(this.props.widget.id, { height: currentHeight });
            }
            rootEl.classList.add("o_resize_saved");
        };
        document.addEventListener("mousemove", onMove);
        document.addEventListener("mouseup", onUp);
    }

    async fetchModelContext(queryId) {
        const [query] = await this.orm.read(
            "dynamic.dashboard.builder.query",
            [queryId],
            ["model_id", "measure_field_id", "aggregator", "group_by_field_id", "group_by_granularity", "domain"],
        );
        if (!query.model_id) {
            return null;
        }
        const modelRecord = await this.orm.call("dynamic.dashboard.builder.query", "resolve_model", [], { model_id: query.model_id[0] });
        const domain = new Domain(query.domain || "[]").toList();
        return { query, modelRecord, domain };
    }

    /** Một widget hỏng (thiếu quyền đọc model, cấu hình cũ không còn hợp lệ,
     * mất mạng...) chỉ được báo NGAY TRONG widget đó. Để lỗi rơi ra ngoài thì
     * error service của Odoo bật một hộp thoại cho MỖI widget hỏng — và lặp
     * lại sau mỗi chu kỳ tự làm mới. Lần tải sau thành công thì tự hết báo lỗi.
     */
    async renderWidgetData(props = this.props) {
        try {
            await this.loadWidgetData(props);
            this.state.error = null;
        } catch (error) {
            this.state.error = error.data?.message || error.message || _t("Could not load the data.");
        }
    }

    async loadWidgetData(props) {
        if (this.rootRef.el) {
            const count = parseInt(this.rootRef.el.dataset.refreshCount || "0", 10);
            this.rootRef.el.dataset.refreshCount = String(count + 1);
        }
        const type = props.widget.type;
        if (type === "chart") {
            return this.renderChartIfNeeded(props);
        }
        if (type === "text") {
            return;
        }
        if (!props.widget.query_id || !this.rootRef.el) {
            return;
        }
        const context = await this.fetchModelContext(props.widget.query_id[0]);
        if (!context) {
            return;
        }
        const { query, modelRecord, domain } = context;

        if (type === "kpi" || type === "progress") {
            await this.renderAggregateValue(props, query, modelRecord, domain, type);
        } else if (type === "table") {
            await this.renderTable(props, query, modelRecord, domain);
        } else if (type === "list") {
            await this.renderTopList(props, query, modelRecord, domain);
        } else if (type === "activity") {
            await this.renderActivity(props, modelRecord, domain);
        } else if (type === "alert") {
            await this.renderAlert(props, modelRecord, domain);
        }
    }

    async renderAggregateValue(props, query, modelRecord, domain, type) {
        if (!query.measure_field_id) {
            return;
        }
        const measureField = await this.orm.call(
            "dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.measure_field_id[0] },
        );
        const aggregateKey = `${measureField.name}:${query.aggregator}`;
        const result = await this.readGroups(modelRecord.model, domain, [], [aggregateKey]);
        const value = result.length ? (result[0][aggregateKey] || 0) : 0;
        this.wholeQueryDrilldown = {
            model: modelRecord.model,
            domain,
            title: props.widget.title || modelRecord.display_name,
        };
        if (type === "kpi") {
            this.state.kpiValue = this.formatNumber(value);
            this.rootRef.el.classList.add("o_kpi_ready");
        } else {
            const target = props.widget.target_value || 0;
            const percent = target > 0 ? Math.min(100, Math.max(0, Math.round((value / target) * 100))) : 0;
            this.state.progressValue = this.formatNumber(value);
            this.state.progressPercent = percent;
            this.rootRef.el.classList.add("o_progress_ready");
        }
    }

    async renderTable(props, query, modelRecord, domain) {
        if (!query.measure_field_id || !query.group_by_field_id) {
            this.state.tableRows = [];
            return;
        }
        const [measureField, groupField] = await Promise.all([
            this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.measure_field_id[0] }),
            this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.group_by_field_id[0] }),
        ]);
        const aggregateKey = `${measureField.name}:${query.aggregator}`;
        const groupBySpec = this.buildGroupBySpec(groupField, query.group_by_granularity);
        const result = await this.readGroups(modelRecord.model, domain, [groupBySpec], [aggregateKey]);
        // Mỗi dòng bảng là một NHÓM, y như một cột của biểu đồ — nên cũng bấm
        // được để xem các bản ghi tạo nên con số đó. Dùng __extra_domain server
        // trả về thay vì tự dựng lại (xem giải thích ở renderChartIfNeeded).
        this.groupDrilldown = {
            model: modelRecord.model,
            baseDomain: domain,
            title: props.widget.title || modelRecord.display_name,
        };
        this.state.tableRows = result.map((group, index) => ({
            index,
            label: this.formatGroupLabel(group, groupField),
            value: this.formatNumber(group[aggregateKey] || 0),
            extraDomain: group.__extra_domain || [],
        }));
        this.rootRef.el.classList.add("o_table_ready");
    }

    async renderTopList(props, query, modelRecord, domain) {
        if (!query.measure_field_id) {
            this.state.listRows = [];
            return;
        }
        const measureField = await this.orm.call(
            "dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.measure_field_id[0] },
        );
        const records = await this.orm.searchRead(modelRecord.model, domain, ["display_name", measureField.name], {
            limit: props.widget.limit || 20,
            order: `${measureField.name} desc`,
        });
        this.recordModel = modelRecord.model;
        this.state.listRows = records.map((rec) => ({
            id: rec.id,
            name: rec.display_name,
            value: this.formatNumber(rec[measureField.name]),
        }));
        this.rootRef.el.classList.add("o_list_ready");
    }

    async renderActivity(props, modelRecord, domain) {
        const records = await this.orm.searchRead(modelRecord.model, domain, ["display_name"], {
            limit: props.widget.limit || 20,
            order: "id desc",
        });
        this.recordModel = modelRecord.model;
        this.state.activityRows = records.map((rec) => ({ id: rec.id, name: rec.display_name }));
        this.rootRef.el.classList.add("o_activity_ready");
    }

    async renderAlert(props, modelRecord, domain) {
        this.wholeQueryDrilldown = {
            model: modelRecord.model,
            domain,
            title: props.widget.title || modelRecord.display_name,
        };
        this.state.alertCount = await this.orm.searchCount(modelRecord.model, domain);
        this.rootRef.el.classList.add("o_alert_ready");
    }

    async renderChartIfNeeded(props = this.props) {
        if (props.widget.type !== "chart" || !props.widget.query_id || !this.canvasRef.el) {
            return;
        }
        const context = await this.fetchModelContext(props.widget.query_id[0]);
        if (!context || !context.query.measure_field_id) {
            return;
        }
        const { query, modelRecord, domain } = context;
        const [measureField, groupByField] = await Promise.all([
            this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.measure_field_id[0] }),
            query.group_by_field_id
                ? this.orm.call("dynamic.dashboard.builder.query", "resolve_field", [modelRecord.model], { field_id: query.group_by_field_id[0] })
                : Promise.resolve(null),
        ]);

        const groupBySpec = this.buildGroupBySpec(groupByField, query.group_by_granularity);
        const groupBy = groupBySpec ? [groupBySpec] : [];
        const aggregateKey = `${measureField.name}:${query.aggregator}`;
        const result = await this.readGroups(modelRecord.model, domain, groupBy, [aggregateKey]);

        const labels = result.map((group) => this.formatGroupLabel(group, groupByField));
        const rawValues = result.map((group) => group[aggregateKey] || 0);
        // Biểu đồ tròn không cộng dồn được: các lát vốn đã hợp thành một tổng,
        // lũy kế lên sẽ ra hình vô nghĩa.
        const isCumulative = !!props.widget.cumulative && props.widget.chart_type !== "pie";
        const values = isCumulative ? this.toRunningTotal(rawValues) : rawValues;

        // Server đã trả sẵn domain chính xác của TỪNG nhóm qua __extra_domain
        // (kể cả nhóm theo tháng/quý — vốn là một khoảng ngày, tự dựng lại rất
        // dễ sai lệch biên). Giữ lại để click vào cột/lát mở đúng tập bản ghi.
        this.chartDrilldown = {
            model: modelRecord.model,
            baseDomain: domain,
            groupDomains: result.map((group) => group.__extra_domain || []),
            labels,
            title: props.widget.title || modelRecord.display_name,
            // Khi cộng dồn, một điểm biểu diễn tổng lũy kế TỪ ĐẦU KỲ đến nhóm
            // đó — nên click phải mở đúng ngần ấy bản ghi, không phải riêng
            // nhóm đó (nếu không, biểu đồ ghi 120.000 mà danh sách chỉ cộng
            // được 5.000, người xem tưởng số liệu sai).
            isCumulative,
        };

        await loadBundle("web.chartjs_lib");
        if (this.chart) {
            this.chart.destroy();
        }
        const chartType = props.widget.chart_type === "area" ? "line" : (props.widget.chart_type || "bar");
        const isPie = props.widget.chart_type === "pie";
        const backgroundColor = isPie
            ? values.map((_, i) => PIE_COLOR_PALETTE[i % PIE_COLOR_PALETTE.length])
            : "#C8102E";
        this.chart = new Chart(this.canvasRef.el, {
            type: chartType,
            data: {
                labels,
                datasets: [{ data: values, backgroundColor, borderColor: isPie ? "#ffffff" : "#C8102E", fill: props.widget.chart_type === "area" }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                // Bar/line: bắt theo CẢ CỘT (index) và không đòi trỏ chuột nằm
                // đúng trong hình — click vào khoảng trống phía trên một cột
                // vẫn ra đúng cột đó, đỡ phải nhắm. Pie thì ngược lại: phải
                // trúng lát mới tính, vì click ra ngoài hình tròn mà vẫn nhảy
                // vào lát gần nhất là hành vi khó đoán.
                interaction: isPie
                    ? { mode: "nearest", intersect: true }
                    : { mode: "index", intersect: false },
                onClick: (ev, activeElements) => {
                    if (activeElements.length) {
                        this.openGroupRecords(activeElements[0].index);
                    }
                },
                // Chart.js chốt vị trí chú thích lúc khởi tạo, nên xoay ngang
                // điện thoại hay kéo rộng cửa sổ thì hình tự co giãn
                // (responsive: true) mà chú thích vẫn kẹt nguyên chỗ cũ. Hook
                // này bắn mỗi lần canvas đổi kích thước nên phủ cả hai trường
                // hợp. Điều kiện !== là bắt buộc: gọi update() vô điều kiện
                // trong callback resize sẽ tự kích hoạt resize tiếp thành vòng lặp.
                onResize: (chart, size) => {
                    const wanted = this.legendPositionFor(size.width);
                    if (chart.options.plugins.legend.position !== wanted) {
                        chart.options.plugins.legend.position = wanted;
                        chart.update();
                    }
                },
                // Trục số theo res.lang của người xem như KPI. Để mặc định thì
                // Chart.js lấy locale của trình duyệt: người dùng tiếng Anh trên
                // máy cài tiếng Việt thấy "200.000" và đọc thành 200.
                ...(isPie ? {} : {
                    scales: { y: { ticks: { callback: (value) => this.formatNumber(value) } } },
                }),
                plugins: {
                    legend: {
                        // Biểu đồ tròn BẮT BUỘC có chú thích: mỗi lát là một
                        // nhóm và tên nhóm không nằm trên trục nào cả, không có
                        // chú thích thì người xem không biết lát màu nào ứng với
                        // gì. Bar/line thì tên nhóm đã hiện sẵn ở trục X, mà chỉ
                        // có 1 dataset, nên chú thích chỉ tổ chiếm chỗ.
                        display: isPie,
                        // Quyết định theo bề rộng của CHÍNH khung biểu đồ, không
                        // theo viewport: một biểu đồ tròn đặt span nhỏ trên
                        // desktop cũng hẹp y như trên điện thoại.
                        position: this.legendPositionFor(
                            this.canvasRef.el.parentElement.clientWidth
                        ),
                        labels: {
                            boxWidth: 12,
                            boxHeight: 12,
                            padding: 10,
                            font: { size: 11 },
                            usePointStyle: true,
                            pointStyle: "rectRounded",
                        },
                    },
                    tooltip: {
                        callbacks: {
                            // Với biểu đồ tròn, con số tuyệt đối một mình khó
                            // đọc — kèm % để thấy ngay tỷ trọng.
                            label: (ctx) => {
                                // Tròn: ctx.parsed là con số. Cột/đường: là {x, y}
                                // — định dạng nguyên object thì tooltip ra "NaN".
                                const value = (isPie ? ctx.parsed : ctx.parsed?.y) ?? 0;
                                const formatted = this.formatNumber(value);
                                if (!isPie) {
                                    return ` ${formatted}`;
                                }
                                const total = ctx.dataset.data.reduce((sum, v) => sum + (v || 0), 0);
                                const percent = total ? Math.round((value / total) * 1000) / 10 : 0;
                                return ` ${ctx.label}: ${formatted} (${percent}%)`;
                            },
                        },
                    },
                },
            },
        });
        this.canvasRef.el.closest(".o_dashboard_widget").classList.add("o_chart_ready");
    }

    /** Mở list view của một NHÓM: domain của query AND domain của nhóm.
     * Dùng chung cho cột/lát biểu đồ và dòng bảng — hai thứ này về bản chất
     * đều là "một nhóm trong cùng một query".
     */
    async openGroupRows({ model, baseDomain, extraDomain, title, label }) {
        // Ở chế độ sửa, click vào widget mang nghĩa "chọn widget này để chỉnh
        // sửa" — điều hướng sang list view lúc đó sẽ đá nhau với việc dựng
        // dashboard và làm mất ngữ cảnh đang sửa dở.
        if (this.props.isEditMode) {
            return;
        }
        await this.action.doAction({
            type: "ir.actions.act_window",
            name: label ? `${title} — ${label}` : title,
            res_model: model,
            domain: Domain.and([baseDomain, extraDomain || []]).toList(),
            views: [
                [false, "list"],
                [false, "form"],
            ],
            target: "current",
        });
    }

    /** Cộng dồn: mỗi phần tử là tổng của chính nó và tất cả phần tử trước đó. */
    toRunningTotal(values) {
        let sum = 0;
        return values.map((value) => {
            sum += value || 0;
            return sum;
        });
    }

    /** Click vào một cột/lát biểu đồ. */
    async openGroupRecords(groupIndex) {
        if (!this.chartDrilldown) {
            return;
        }
        const { model, baseDomain, groupDomains, labels, title, isCumulative } = this.chartDrilldown;
        // Cộng dồn thì điểm này gộp mọi nhóm từ đầu tới đây → OR domain của
        // chúng lại. Ghép bằng domain server trả về thay vì tự suy ra khoảng
        // giá trị, nên đúng cả khi nhóm là khoảng ngày (tháng/quý/tuần).
        const extraDomain = isCumulative
            ? Domain.or(groupDomains.slice(0, groupIndex + 1).map((d) => new Domain(d))).toList()
            : groupDomains[groupIndex];
        const label = isCumulative
            ? _t("up to %s", labels[groupIndex])
            : labels[groupIndex];
        await this.openGroupRows({ model, baseDomain, extraDomain, title, label });
    }

    /** Click vào một dòng của widget Bảng. */
    async openTableRow(row) {
        if (!this.groupDrilldown) {
            return;
        }
        await this.openGroupRows({
            ...this.groupDrilldown,
            extraDomain: row.extraDomain,
            label: row.label,
        });
    }

    /** Click vào một dòng của widget Danh sách / Hoạt động → mở form view của
     * đúng bản ghi đó.
     */
    async openRecord(recordId) {
        if (this.props.isEditMode || !this.recordModel) {
            return;
        }
        await this.action.doAction({
            type: "ir.actions.act_window",
            res_model: this.recordModel,
            res_id: recordId,
            views: [[false, "form"]],
            target: "current",
        });
    }

    /** Click vào widget hiển thị một con số tổng hợp trên toàn query (KPI,
     * Tiến độ, Cảnh báo) → mở danh sách đúng các bản ghi tạo nên con số đó.
     * Không có nhóm nào để lọc thêm nên chỉ dùng domain của query.
     */
    async openQueryRecords() {
        if (this.props.isEditMode || !this.wholeQueryDrilldown) {
            return;
        }
        const { model, domain, title } = this.wholeQueryDrilldown;
        await this.action.doAction({
            type: "ir.actions.act_window",
            name: title,
            res_model: model,
            domain,
            views: [
                [false, "list"],
                [false, "form"],
            ],
            target: "current",
        });
    }

    /**
     * Odoo 17/18 chưa có orm.formattedReadGroup (thêm từ 19), nên gọi read_group rồi
     * đổi kết quả về đúng dạng 19 trả: giá trị gộp nằm dưới khoá "field:aggregator"
     * và domain của nhóm nằm ở __extra_domain. Phần còn lại của widget nhờ vậy
     * giữ nguyên như bản 19. read_group trả __domain là domain ĐẦY ĐỦ (đã gồm domain
     * của query); dùng làm __extra_domain vẫn đúng vì AND thêm lần nữa không đổi tập.
     */
    async readGroups(model, domain, groupBy, aggregates) {
        const groups = await this.orm.readGroup(model, domain, aggregates, groupBy, { lazy: false });
        return groups.map((group) => {
            const formatted = { ...group, __extra_domain: group.__domain };
            for (const spec of aggregates) {
                formatted[spec] = group[spec.split(":")[0]];
            }
            return formatted;
        });
    }

    buildGroupBySpec(groupByField, granularity) {
        if (!groupByField) {
            return null;
        }
        if (["date", "datetime"].includes(groupByField.type)) {
            // Group by field date/datetime không kèm granularity thì ORM tự lấy "month";
            // ghi rõ để bản 18 và bản 19 (bắt buộc granularity) ra cùng một kết quả
            // — mặc định "month" khi user chưa chọn, để không bao giờ crash.
            return `${groupByField.name}:${granularity || "month"}`;
        }
        return groupByField.name;
    }

    formatGroupLabel(group, groupByField) {
        if (!groupByField) {
            return _t("Total");
        }
        const key = Object.keys(group).find((k) => k === groupByField.name || k.startsWith(groupByField.name + ":"));
        const value = key ? group[key] : null;
        if (Array.isArray(value)) {
            return value[1];
        }
        // Bản ghi chưa gán giá trị (many2one trống, selection chưa chọn) được
        // ORM trả về `false`. `value != null` cho `false` là TRUE nên nhánh cũ
        // in thẳng ra chữ "false" trên biểu đồ/bảng — vô nghĩa với người dùng.
        if (value === false || value === null || value === undefined || value === "") {
            return _t("Not set");
        }
        // Field selection: đổi giá trị kỹ thuật ('0', 'sale') sang nhãn hiển thị.
        if (groupByField.selection && groupByField.selection.length) {
            const option = groupByField.selection.find((opt) => opt[0] === value);
            if (option) {
                return option[1];
            }
        }
        return String(value);
    }
}
