/** @odoo-module **/

import { Component, useRef } from "@odoo/owl";
import { useSortable } from "@web/core/utils/sortable_owl";
import { DashboardWidget } from "./dashboard_widget";

export class DashboardCanvas extends Component {
    static template = "dynamic_dashboard_builder.DashboardCanvas";
    static components = { DashboardWidget };
    static props = {
        widgets: Array,
        isEditMode: Boolean,
        selectedWidgetId: { type: [Number, { value: null }], optional: true },
        onDelete: Function,
        onReorder: Function,
        onSelect: Function,
        onResize: Function,
    };

    setup() {
        this.rootRef = useRef("canvas");
        useSortable({
            ref: this.rootRef,
            elements: ".o_dashboard_widget",
            handle: ".o_widget_drag_handle",
            enable: () => this.props.isEditMode,
            onDrop: ({ element, previous, next }) => {
                const draggedId = parseInt(element.dataset.widgetId, 10);
                const previousId = previous ? parseInt(previous.dataset.widgetId, 10) : null;
                const nextId = next ? parseInt(next.dataset.widgetId, 10) : null;
                this.props.onReorder(draggedId, previousId, nextId);
            },
        });
    }
}
