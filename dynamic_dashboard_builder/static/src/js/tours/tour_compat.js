/** @odoo-module **/

/**
 * Các tour được viết cho bộ chạy tour của Odoo 18+. Bộ chạy của Odoo 17 khác bốn chỗ,
 * và steps17() đổi bước về đúng nghĩa cũ thay vì viết lại 52 tour:
 *
 * 1. Bước không có `run` là bước KIỂM TRA ở 18+, nhưng ở 17 nó tự click vào phần tử
 *    — phải đánh dấu `isCheck: true`.
 * 2. Hành động "edit <text>" / "select <value>" / "selectByLabel <nhãn>" của 18+ là "text <...>" ở 17
 *    (với <select>, "text" chọn option theo value rồi tới nhãn).
 * 3. Hàm `run(helpers)` ở 18+ nhận phần tử qua `helpers.anchor` và kéo-thả bằng
 *    `helpers.drag_and_drop(selector)`; ở 17 phần tử là `this.$anchor` và kéo-thả
 *    bằng con trỏ là `drag_and_drop_native(selector)`.
 * 4. Khi có modal đang mở, Odoo 17 tìm trigger BÊN TRONG `.modal` trên cùng
 *    (`$visibleModal.find(trigger)`), nên trigger "`.modal .x`" đòi một `.modal` lồng
 *    trong modal và không bao giờ khớp. Bỏ tiền tố `.modal ` — phạm vi đã là modal rồi.
 */
export function steps17(steps) {
    return steps.map((step) => {
        if (typeof step.trigger === "string" && step.trigger.startsWith(".modal ")) {
            step = { ...step, trigger: step.trigger.slice(".modal ".length) };
        }
        if (step.run === undefined) {
            return { isCheck: true, ...step };
        }
        if (typeof step.run === "string") {
            return { ...step, run: step.run.replace(/^(edit|select|selectByLabel) /, "text ") };
        }
        const run = step.run;
        return {
            ...step,
            run(actions) {
                const anchor = this.$anchor[0];
                const helpers = Object.create(actions);
                helpers.anchor = anchor;
                helpers.drag_and_drop = (selector) => actions.drag_and_drop_native(selector);
                return run.call({ anchor }, helpers);
            },
        };
    });
}
