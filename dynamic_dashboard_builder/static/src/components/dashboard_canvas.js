import { Component, signal, t, useProps } from "@odoo/owl";
import { useSortable } from "@web/core/utils/sortable_owl";
import { DashboardWidget } from "./dashboard_widget";

export class DashboardCanvas extends Component {
    static template = "dynamic_dashboard_builder.DashboardCanvas";
    static components = { DashboardWidget };
    props = useProps({
        widgets: t.array(),
        isEditMode: t.boolean(),
        selectedWidgetId: t.or([t.number(), t.literal(null)]).optional(),
        onDelete: t.function(),
        onReorder: t.function(),
        onSelect: t.function(),
        onResize: t.function(),
    });
    rootRef = signal.ref();

    setup() {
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
