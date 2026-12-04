# Hướng dẫn sử dụng — Dynamic Dashboard Builder (Odoo 20)

Bộ dựng dashboard kéo-thả cho Odoo 20: tự ghép KPI, biểu đồ, bảng, danh sách
top, cảnh báo… từ dữ liệu của bất kỳ model nào bạn có quyền đọc, không cần viết
code. Bấm vào bất kỳ con số nào cũng mở ra đúng các bản ghi tạo nên nó.

*English: [USER_GUIDE.md](USER_GUIDE.md)*

![Dashboard Bán hàng](images/00_dashboard_ban_hang.png)

---

## 1. Cài đặt

| Module | Cài khi nào |
|---|---|
| `dynamic_dashboard_builder` | Luôn cần — đây là bộ dựng |
| `dynamic_dashboard_builder_sales` | Tự cài khi có app **Bán hàng** |
| `dynamic_dashboard_builder_crm` | Tự cài khi có app **CRM** |
| `dynamic_dashboard_builder_accounting` | Tự cài khi có app **Hoá đơn / Kế toán** |
| `dynamic_dashboard_builder_hr` | Tự cài khi có app **Nhân viên** |
| `dynamic_dashboard_builder_pos` | Tự cài khi có app **Điểm bán lẻ** |
| `dynamic_dashboard_builder_project` | Tự cài khi có app **Dự án** |
| `dynamic_dashboard_builder_stock` | Tự cài khi có app **Tồn kho** |

Chỉ cần cài `dynamic_dashboard_builder`. Các module mẫu tự cài theo những app
bạn đang dùng, và mỗi app có thêm mục **Dashboard** ở đầu menu của nó.

## 2. Ngôn ngữ

Bộ dựng và các dashboard mẫu có sẵn **tiếng Anh** và **tiếng Việt**. Mỗi người thấy
đúng ngôn ngữ đặt trong tuỳ chọn của mình (*ảnh đại diện → Tuỳ chọn của tôi → Ngôn
ngữ*). Con số theo dấu phân cách của ngôn ngữ đó: `1.234,5` với tiếng Việt,
`1,234.5` với tiếng Anh, trên KPI, trục biểu đồ và chú giải khi rê chuột.

Database chưa có tiếng Việt thì thêm một lần ở *Cài đặt → Ngôn ngữ → Thêm ngôn ngữ*.
Odoo sẽ nạp bản dịch của mọi module đã cài, kể cả module này. Ngôn ngữ khác chỉ cần
thêm file `.po` chuẩn vào thư mục `i18n/` của từng module.

## 3. Phân quyền

| Ai | Làm được gì |
|---|---|
| Mọi nhân viên (`Người dùng nội bộ`) | Xem dashboard, bấm xem chi tiết, in, chia sẻ link |
| Nhóm **Dashboard Editor** | Thêm, sửa, xoá, sắp xếp widget và query |

Gán nhóm ở *Cài đặt → Người dùng & Công ty → Người dùng → (chọn người) → tab
Quyền truy cập → mục Năng suất → Dynamic Dashboard → Dashboard Editor*, rồi Lưu.
Tài khoản quản trị (`admin`) được gán sẵn khi cài. Người không thuộc nhóm này
**không thấy** nút *Chế độ sửa*.

![Cấp quyền Dashboard Editor trên form người dùng](images/06_phan_quyen.png)

**Dashboard chỉ hiện với nhóm được chọn ở "Visible To".** Ví dụ Dashboard Bán hàng
chỉ hiện với người có quyền Bán hàng. Quyền xem DỮ LIỆU thì vẫn do Odoo quyết: một
widget đọc hoá đơn sẽ báo *"Bạn không có quyền đọc dữ liệu…"* ngay trong khung của
nó với người không có quyền Kế toán. Dashboard không mở rộng quyền của ai.

## 4. Xem dashboard

Mở *Bán hàng → Dashboard* (tương tự với CRM, Kế toán, Nhân viên, Điểm bán lẻ, Dự
án, Tồn kho).

![Đọc một dashboard: các phần bấm được](images/01_xem_dashboard.png)

| Loại widget | Hiển thị | Bấm vào thì |
|---|---|---|
| **KPI** | Một con số tổng hợp (tổng, đếm, trung bình…) | Mở danh sách bản ghi tạo nên con số |
| **Tiến độ** | Con số so với mục tiêu, dạng thanh % | Như KPI |
| **Cảnh báo** | "N bản ghi khớp điều kiện" | Mở đúng N bản ghi đó |
| **Biểu đồ** (cột, đường, vùng, tròn) | Số đo theo nhóm | Bấm một cột/lát → danh sách của riêng nhóm đó |
| **Bảng dữ liệu** | Mỗi dòng một nhóm | Bấm một dòng → danh sách của nhóm |
| **Danh sách Top** | N bản ghi có số đo lớn nhất | Bấm một dòng → mở form bản ghi |
| **Hoạt động** | N bản ghi mới nhất | Bấm một dòng → mở form bản ghi |
| **Văn bản** | Ghi chú tự nhập | — |

![Bấm cột tháng 12 mở đúng 15 đơn của tháng 12](images/04_drill_down.png)

Trong ảnh: tổng cột *Tổng* của danh sách là 89.889, đúng bằng chiều cao cột tháng 12
trên biểu đồ. Khoảng thời gian của nhóm do server trả về, trình duyệt không tự tính
lại, nên danh sách luôn khớp với con số đã bấm.

**Biểu đồ cộng dồn:** điểm của tháng 3 là tổng từ đầu kỳ đến hết tháng 3. Bấm vào
điểm đó sẽ mở toàn bộ bản ghi từ đầu kỳ đến tháng 3, không chỉ riêng tháng 3, để số
trên biểu đồ khớp với tổng của danh sách.

**Thanh công cụ** (góc trên bên phải):

- 🖨 **In** — bản in chỉ còn nội dung dashboard, biểu đồ giữ nguyên.
- 📄 **Xuất PDF** — mở hộp thoại in, chọn đích *Lưu thành PDF*.
- 🔗 **Chia sẻ link** — sao chép đường dẫn. Người nhận vẫn phải đăng nhập và đủ quyền.

**Trên điện thoại:** KPI, Tiến độ và Cảnh báo xếp hai widget một dòng, còn biểu
đồ và bảng chiếm trọn dòng. Chế độ sửa chỉ có trên màn hình rộng từ 768px trở
lên: tay cầm kéo-thả quá nhỏ để chạm chính xác trên điện thoại.

![Dashboard Bán hàng trên điện thoại](images/07_dien_thoai.png)

## 5. Dựng dashboard (nhóm Dashboard Editor)

![Chế độ sửa: bảng widget, tay kéo, nút xoá, cạnh đổi cỡ, bảng thuộc tính](images/02_che_do_sua.png)

1. Bấm **Chế độ sửa**. Bên trái hiện bảng widget, bên phải là bảng thuộc tính.
2. **Thêm widget:** bấm một loại trong bảng *Thêm Widget*. Widget mới xuất hiện
   cuối dashboard với tên *KPI mới*, *Bar Chart mới*…
3. **Chọn widget để chỉnh:** bấm vào tiêu đề widget, khung của nó được tô viền đỏ.
4. **Sắp xếp:** kéo biểu tượng ☰ ở đầu widget sang vị trí mới.
5. **Đổi kích thước:** kéo cạnh phải để đổi độ rộng (theo lưới 12 cột), kéo góc
   dưới bên phải (tam giác màu cam) để đổi chiều cao.
6. **Xoá:** bấm 🗑 trên widget rồi xác nhận. Thao tác này không hoàn tác được.
   Query của widget vẫn được giữ lại để dùng cho widget khác.
7. Bấm **Chế độ xem** để quay lại xem.

Mọi thay đổi được **lưu ngay** khi bạn thao tác, không có nút Lưu.

### Bảng thuộc tính

![Bảng thuộc tính của biểu đồ Doanh thu theo tháng](images/03_panel_thuoc_tinh.png)

| Thuộc tính | Ý nghĩa |
|---|---|
| Tiêu đề widget | Chữ hiện ở đầu widget |
| Tự động làm mới | Tắt / 5 giây / 30 giây / 1 phút / 5 phút / 15 phút. Widget tự tải lại số liệu |
| Cách vẽ: Cộng dồn | Chỉ có ở biểu đồ cột, đường, vùng |
| Màu sắc, Biểu tượng | 5 màu và 16 biểu tượng dựng sẵn |
| Mục tiêu | Chỉ có ở widget Tiến độ: con số để tính % |
| Nội dung | Chỉ có ở widget Văn bản |
| **Query** | Nguồn số liệu của widget. Chọn query có sẵn để **dùng lại**, hoặc *+ Tạo query mới…* |
| **Nguồn dữ liệu (Model)** | Bảng dữ liệu Odoo cần đọc, vd *Đơn bán hàng* (`sale.order`), *Cơ hội* (`crm.lead`). Tên hiện theo ngôn ngữ của bạn. Không hiện model kỹ thuật (`ir.*`, người dùng, nhóm). Widget chưa có query thì chọn model là bộ dựng tự tạo query riêng cho nó |
| **Số đo** | Field số cần tổng hợp. Chỉ hiện field số **có lưu trong cơ sở dữ liệu** |
| **Nhóm theo** | Chỉ có ở Biểu đồ và Bảng: chia số đo theo field này |
| Đơn vị thời gian | Khi nhóm theo ngày tháng: Ngày, Tuần, Tháng, Quý, Năm. Mặc định là Tháng |
| **Bộ lọc** | Điều kiện lọc bản ghi, dựng bằng bộ chọn điều kiện chuẩn của Odoo, có cả ngày tương đối như "30 ngày qua" |

> **Dùng lại query:** nhiều widget có thể trỏ cùng một query, vd KPI *Tổng doanh
> thu* và biểu đồ *Doanh thu theo tháng*. Sửa bộ lọc của query là **mọi widget dùng
> nó** đổi theo. Muốn widget chạy riêng thì chọn *+ Tạo query mới…*.
>
> Nếu query còn được dùng ở một dashboard **bạn không xem được**, hệ thống không cho
> sửa số liệu (model, số đo, nhóm theo, bộ lọc, phép tổng hợp) hay xoá query đó, để
> bạn không vô tình đổi con số trên dashboard của người khác.

### Ví dụ: KPI "Giá trị báo giá đang mở"

Tổng tiền của các báo giá chưa thành đơn, tức trạng thái *Báo giá* hoặc *Báo giá đã
gửi*. Số trên ảnh là thứ tự thao tác.

![Tạo KPI Giá trị báo giá đang mở trong 8 bước](images/05_tao_kpi.png)

1. *Chế độ sửa* → bấm **Số KPI** trong bảng widget. Widget *KPI mới* xuất hiện ở cuối dashboard.
2. Bấm vào tiêu đề *KPI mới* để chọn nó.
3. *Tiêu đề widget* → gõ *Giá trị báo giá đang mở* rồi Enter.
4. *Màu sắc*, *Biểu tượng* → tuỳ chọn (ảnh dùng màu vàng, icon tài liệu).
5. *Nguồn dữ liệu (Model)* → gõ *Đơn bán hàng* → chọn. Ô *Query* hiện *Đơn bán hàng
   Query*: bộ dựng đã tạo query riêng cho widget này.
6. *Số đo* → chọn *Tổng* (`amount_total`). Widget hiện ngay tổng của mọi đơn.
7. *Bộ lọc* → *Quy tắc mới* → đổi field thành *Trạng thái*, toán tử *trong*, chọn
   *Báo giá* và *Báo giá đã gửi*.
8. Kết quả trên dữ liệu demo là **7.210**, tổng của 5 báo giá đang mở. Bấm *Chế độ
   xem*, rồi bấm vào con số để mở đúng 5 báo giá đó.

> Phép tổng hợp mặc định là *Tổng*. Muốn KPI **đếm** số báo giá thay vì cộng tiền,
> đổi *Phép tổng hợp* của query thành *Đếm* ở trang quản lý query (mục 7).

## 6. Dashboard mẫu

| App | Widget có sẵn |
|---|---|
| **Bán hàng** | Tổng doanh thu · Số đơn đã xác nhận · Giá trị đơn trung bình · Báo giá chờ xử lý · Doanh thu theo tháng · Tỷ trọng theo đội ngũ · Doanh thu theo nhân viên · Doanh thu theo khách hàng · Đơn hàng lớn nhất · Đơn hàng gần đây |
| **CRM** | Số cơ hội đang mở · Doanh thu kỳ vọng · Dự báo có trọng số · Cơ hội chưa có người phụ trách · Pipeline theo giai đoạn · Cơ hội theo nguồn · Doanh thu dự kiến cộng dồn · Doanh thu kỳ vọng theo nhân viên · Cơ hội giá trị cao nhất · Cơ hội mới nhất |
| **Kế toán** | Tổng doanh thu hoá đơn · Công nợ phải thu · Tổng chi phí mua vào · Hoá đơn quá hạn · Doanh thu theo tháng · Doanh thu theo sổ nhật ký · Doanh thu theo khách hàng · Công nợ còn lại theo khách hàng · Hoá đơn giá trị lớn nhất · Hoá đơn gần đây |
| **Nhân viên** | Tổng số nhân viên · Số phòng ban · Số vị trí công việc · Nhân viên chưa gán phòng ban · Theo phòng ban · Theo địa điểm làm việc · Theo chức danh · Nhân viên mới |
| **Điểm bán lẻ** | Doanh thu POS · Số giao dịch · Giá trị trung bình mỗi đơn · Đơn chưa hoàn tất · Doanh thu theo ngày · Tỷ trọng theo điểm bán · Theo phiên bán hàng · Theo thu ngân · Đơn bán lớn nhất · Giao dịch gần đây |
| **Dự án** | Công việc đang mở · Số dự án đang chạy · Tổng giờ phân bổ · Công việc quá hạn · Theo giai đoạn · Theo mức ưu tiên · Theo dự án · Khối lượng theo người phụ trách · Công việc mới nhất |
| **Tồn kho** | Tổng số lượng tồn · Đang giữ chỗ · Phiếu sẵn sàng xử lý · Phiếu giao nhận quá hạn · Tồn theo vị trí · Phiếu đang mở theo loại hoạt động · Tồn theo sản phẩm · Phiếu đang mở |

Dashboard mẫu chỉ là **điểm xuất phát**: cứ sửa, thêm, xoá tuỳ ý. **Nâng cấp module
không ghi đè phần bạn đã sửa.** Riêng widget mẫu nào đã bị xoá thì sẽ được tạo lại
khi nâng cấp, theo cách Odoo xử lý dữ liệu mẫu.

## 7. Quản lý query

Danh sách mọi query nằm ở đường dẫn:

```
/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder_query
```

Ở đây chỉnh được **Phép tổng hợp** của query (Tổng, Trung bình, Đếm, Nhỏ nhất,
Lớn nhất; bảng thuộc tính chưa có ô này nên query tạo mới mặc định là *Tổng*) và
xem widget nào đang dùng query nào.

## 8. Câu hỏi thường gặp

**Widget báo "Bạn không có quyền đọc dữ liệu của model …"**
Tài khoản của bạn không được đọc model đó. Nhờ quản trị cấp quyền app tương ứng,
hoặc nhờ editor đổi nguồn dữ liệu của widget.

**Không thấy field cần chọn ở "Số đo" / "Nhóm theo"**
Chỉ field có lưu trong cơ sở dữ liệu mới tổng hợp được. Field tính toán không lưu
(vd *Amount to invoice*) bị ẩn có chủ đích.

**Đổi nguồn dữ liệu thì Số đo / Nhóm theo / Bộ lọc bị xoá**
Đúng như thiết kế: chúng thuộc model cũ và không còn ý nghĩa với model mới.
Nếu query đó đang được **widget khác dùng chung**, kể cả ở dashboard bạn không
nhìn thấy, bộ dựng tạo một query mới cho riêng widget đang sửa. Các widget kia
giữ nguyên nguồn dữ liệu cũ. Chọn lại đúng model đang dùng thì không có gì bị xoá.

**Báo "Query … còn được dùng ở dashboard mà bạn không xem được"**
Query này đang nuôi cả widget trên một dashboard giới hạn cho nhóm khác. Chọn
*+ Tạo query mới…* ở ô *Query* để widget của bạn có query riêng, rồi sửa trên query
mới. Người thấy được mọi dashboard dùng query đó (thường là quản trị) vẫn sửa được.

**Người dùng tiếng Việt vẫn thấy giao diện tiếng Anh**
Database chưa có tiếng Việt, hoặc module chưa được nâng cấp sau khi thêm tiếng Việt.
Thêm ngôn ngữ ở *Cài đặt → Ngôn ngữ*, hoặc chạy `-u dynamic_dashboard_builder` để
nạp lại bản dịch.

**Dashboard mẫu không đổi theo ngôn ngữ**
Database được cài từ bản trước 20.0.1.2.0, khi chữ của dashboard mẫu còn lưu thẳng
bằng tiếng Việt. Nâng cấp module (`-u`) để nạp bản dịch. Bản ghi mẫu cũ vẫn giữ chữ
cũ vì Odoo không ghi đè dữ liệu mẫu khi nâng cấp: gõ lại tiêu đề trong bảng thuộc
tính, hoặc gỡ rồi cài lại module mẫu nếu bạn chưa tuỳ biến gì.

## 9. Hỗ trợ

support@innovasol.tech · https://innovasol.tech
