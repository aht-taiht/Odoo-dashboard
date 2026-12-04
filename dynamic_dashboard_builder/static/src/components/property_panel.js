import { Component, t, useProps } from "@odoo/owl";
import { ModelSelector } from "@web/core/model_selector/model_selector";
import { ModelFieldSelector } from "@web/core/model_field_selector/model_field_selector";
import { DomainSelector } from "@web/core/domain_selector/domain_selector";
import { iconSymbol } from "../core/icons";

const MEASURE_FIELD_TYPES = ["integer", "float", "monetary"];
const GROUP_BY_FIELD_TYPES = ["many2one", "selection", "boolean", "date", "datetime", "char"];
const GROUP_BY_GRANULARITY_TYPES = ["date", "datetime"];
const COLOR_TOKENS = ["primary", "gold", "jade", "indigo", "plum"];
const ICON_TOKENS = [
    "fa-line-chart", "fa-bar-chart", "fa-pie-chart", "fa-area-chart",
    "fa-money", "fa-shopping-cart", "fa-users", "fa-percent",
    "fa-trophy", "fa-bell", "fa-exclamation-triangle", "fa-table",
    "fa-tachometer", "fa-tasks", "fa-list", "fa-file-text-o",
];

export class PropertyPanel extends Component {
    static template = "dynamic_dashboard_builder.PropertyPanel";
    static components = { ModelSelector, ModelFieldSelector, DomainSelector };
    props = useProps({
        widget: t.object(),
        query: t.or([t.object(), t.literal(null)]),
        queries: t.array(),
        allowedModels: t.array(),
        onUpdateTitle: t.function(),
        onSelectModel: t.function(),
        onSelectMeasureField: t.function(),
        onSelectGroupByField: t.function(),
        onUpdateGroupByGranularity: t.function(),
        onUpdateDomain: t.function(),
        onQuerySelectorChange: t.function(),
        onSelectColor: t.function(),
        onSelectIcon: t.function(),
        onUpdateContent: t.function(),
        onUpdateTarget: t.function(),
        onUpdateRefreshInterval: t.function(),
        onUpdateCumulative: t.function(),
    });

    iconSymbol(faName) {
        return iconSymbol(faName);
    }

    get showModelSection() {
        return this.props.widget.type !== "text";
    }

    get showRefreshSection() {
        return this.props.widget.type !== "text";
    }

    onRefreshIntervalChange(ev) {
        this.props.onUpdateRefreshInterval(this.props.widget.id, ev.target.value);
    }

    get showTargetInput() {
        return this.props.widget.type === "progress";
    }

    get showContentInput() {
        return this.props.widget.type === "text";
    }

    get showGroupBySection() {
        return ["chart", "table"].includes(this.props.widget.type) && this.modelTechnicalName;
    }

    get groupByFieldPath() {
        return this.props.query && this.props.query.group_by_field_id
            ? this.props.query.groupByFieldName
            : "";
    }

    filterGroupByField(fieldDef) {
        return fieldDef.store && GROUP_BY_FIELD_TYPES.includes(fieldDef.type);
    }

    onGroupByFieldSelected(path) {
        this.props.onSelectGroupByField(path);
    }

    /** Cộng dồn chỉ có nghĩa với biểu đồ có trục ngang theo thứ tự. Biểu đồ
     * tròn bị loại vì các lát vốn đã hợp thành một tổng.
     */
    get showCumulativeSection() {
        return this.props.widget.type === "chart" && this.props.widget.chart_type !== "pie";
    }

    onCumulativeChange(ev) {
        this.props.onUpdateCumulative(this.props.widget.id, ev.target.checked);
    }

    get showGranularitySection() {
        return this.showGroupBySection
            && !!this.props.query
            && !!this.props.query.group_by_field_id
            && GROUP_BY_GRANULARITY_TYPES.includes(this.props.query.groupByFieldType);
    }

    get granularityValue() {
        return (this.props.query && this.props.query.group_by_granularity) || "";
    }

    onGranularityChange(ev) {
        this.props.onUpdateGroupByGranularity(ev.target.value);
    }

    onContentChange(ev) {
        this.props.onUpdateContent(this.props.widget.id, ev.target.value);
    }

    onTargetChange(ev) {
        this.props.onUpdateTarget(this.props.widget.id, parseFloat(ev.target.value) || 0);
    }

    get colorTokens() {
        return COLOR_TOKENS;
    }

    get iconTokens() {
        return ICON_TOKENS;
    }

    onTitleChange(ev) {
        this.props.onUpdateTitle(this.props.widget.id, ev.target.value);
    }

    get modelTechnicalName() {
        return this.props.query ? this.props.query.modelTechnical : "";
    }

    get modelDisplayName() {
        return this.props.query && this.props.query.model_id ? this.props.query.model_id[1] : "";
    }

    get measureFieldPath() {
        return this.props.query && this.props.query.measure_field_id
            ? this.props.query.measureFieldName
            : "";
    }

    filterMeasureField(fieldDef) {
        return fieldDef.store && MEASURE_FIELD_TYPES.includes(fieldDef.type);
    }

    onModelSelected(modelInfo) {
        this.props.onSelectModel(modelInfo.technical, modelInfo.label);
    }

    onMeasureFieldSelected(path) {
        this.props.onSelectMeasureField(path);
    }

    get domainValue() {
        return this.props.query && this.props.query.domain ? this.props.query.domain : "[]";
    }

    onDomainUpdated(domain) {
        this.props.onUpdateDomain(domain);
    }

    get currentQueryId() {
        return this.props.widget.query_id ? this.props.widget.query_id[0] : null;
    }

    isQuerySelected(queryId) {
        return this.currentQueryId === queryId;
    }

    onQuerySelectChange(ev) {
        this.props.onQuerySelectorChange(ev.target.value);
    }

    onColorClick(color) {
        this.props.onSelectColor(color);
    }

    onIconClick(icon) {
        this.props.onSelectIcon(icon);
    }
}
