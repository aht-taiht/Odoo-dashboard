/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { ModelSelector } from "@web/core/model_selector/model_selector";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";

export class QueryBuilderDialog extends Component {
    static template = "dynamic_dashboard_builder.QueryBuilderDialog";
    static components = { Dialog, ModelSelector };
    static props = {
        close: Function,
        onSave: Function,
        allowedModels: Array,
    };

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            name: _t("New Query"),
            modelTechnical: "",
            modelLabel: "",
        });
    }

    onNameChange(ev) {
        this.state.name = ev.target.value;
    }

    onModelSelected(modelInfo) {
        this.state.modelTechnical = modelInfo.technical;
        this.state.modelLabel = modelInfo.label;
    }

    async onSaveClick() {
        if (!this.state.modelTechnical) {
            return;
        }
        let modelRecord;
        try {
            modelRecord = await this.orm.call(
                "dynamic.dashboard.builder.query", "resolve_model", [], { model_name: this.state.modelTechnical },
            );
        } catch (error) {
            // Xem giải thích ở dashboard_action.js onSelectModel: chỉ đổ lỗi
            // cho model khi server thực sự từ chối nó.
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
        const [newQueryId] = await this.orm.create("dynamic.dashboard.builder.query", [{
            name: this.state.name,
            model_id: modelRecord.id,
        }]);
        this.props.onSave(newQueryId);
        this.props.close();
    }
}
