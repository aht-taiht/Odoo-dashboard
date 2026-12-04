/** @odoo-module **/

import { registry } from "@web/core/registry";
import { steps17 } from "./tour_compat";

registry.category("web_tour.tours").add("dynamic_dashboard_builder_toolbar_actions_tour", {
    test: true,
    url: "/web#action=dynamic_dashboard_builder.action_dynamic_dashboard_builder",
    steps: () => steps17([
        // Ba nút hành động phải có mặt và nằm TRƯỚC nút Chế độ sửa trong cùng
        // nhóm căn phải — đúng thứ tự của mockup.
        {
            trigger: ".o_dashboard_actions .o_dashboard_print",
        },
        {
            trigger: ".o_dashboard_actions .o_dashboard_export_pdf",
        },
        {
            trigger: ".o_dashboard_actions .o_dashboard_share",
        },
        {
            trigger: ".o_dashboard_actions .o_dashboard_print ~ .o_dashboard_edit_toggle",
        },
        // Chia sẻ link phải luôn phản hồi: hoặc báo đã copy, hoặc hiện link ra
        // để copy tay. Im lặng là hỏng — headless Chrome thường chặn clipboard
        // nên bước này cũng bảo vệ luôn nhánh dự phòng.
        {
            trigger: ".o_dashboard_share",
            run: "click",
        },
        {
            trigger: ".o_notification",
        },
        // Nút Chế độ sửa vẫn phải hoạt động sau khi đổi bố cục toolbar.
        {
            trigger: "button.o_dashboard_edit_toggle:contains('Edit mode')",
            run: "click",
        },
        {
            trigger: ".o_dashboard_palette",
        },
        // Là nút toggle nên nhãn phải đổi để cho biết bấm tiếp sẽ đi đâu —
        // trước đây nhãn đứng im ở "Chế độ sửa" kể cả khi đang sửa.
        {
            trigger: "button.o_dashboard_edit_toggle:contains('View mode')",
            run: "click",
        },
        // Bấm lại phải quay về chế độ xem: palette biến mất, nhãn trở lại.
        {
            trigger: ".o_dynamic_dashboard_builder_action:not(:has(.o_dashboard_palette))",
        },
        {
            trigger: "button.o_dashboard_edit_toggle:contains('Edit mode')",
        },
    ]),
});
