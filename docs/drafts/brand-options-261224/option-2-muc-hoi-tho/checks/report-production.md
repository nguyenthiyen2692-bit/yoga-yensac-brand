# Báo cáo sản xuất & kiểm định — Yoga Đúng Biên Độ (Phương án 02)

> **Tình trạng thực tế:** Chưa món nào được in, bế, may, dệt, nén gỗ bần hay khắc gỗ ngoài đời thật. Toàn bộ ảnh 3D trong `stage/*.jpg` được Blender 5.2 Cycles dựng trực tiếp từ file đồ họa & dieline trong thư mục này. Các file `print/*-draft.pdf` là bản nháp phục vụ hỏi giá và duyệt in thử tại xưởng, **chưa phải file PDF/X giao in hàng loạt**.

---

## 1. Bảng đối chiếu 6 món vật lý & 10 bề mặt in

| STT | Món / Bề mặt | File sản xuất / Dieline | Bản vẽ kỹ thuật cho xưởng | Ảnh Blender (`stage/`) |
|---|---|---|---|---|
| 1a | **Vòng Thở Hôm Nay** (đĩa 140 mm + áo 146 × 106 mm) | `print/wheel-breath-disc-draft.pdf`, `print/wheel-breath-sleeve-draft.pdf`, `wheel/` | — (cắt bế theo dieline) | `stage/vong-tho.jpg` |
| 1b | **Vòng Khớp Hôm Nay** (đĩa 140 mm + áo 146 × 106 mm) | `print/wheel-joint-disc-draft.pdf`, `print/wheel-joint-sleeve-draft.pdf`, `wheel-joint/` | — (cắt bế theo dieline) | `stage/vong-khop.jpg` |
| 2 | **Hộp Dấu Nhịp Thở** (khay kéo + áo bọc + triện & hộp mực) | `print/stamp-tray-draft.pdf`, `print/stamp-sleeve-draft.pdf`, `stamp/` | `stamp/stamp-drawing.svg` | `stage/hop-dau.jpg` |
| 3 | **Sổ Dấu Nhịp Thở** (gấp chữ chi 6 trang 420 × 126 mm + đai 48 mm) | `print/journal-sheet-draft.pdf`, `print/journal-band-draft.pdf`, `journal/` | — (gấp chữ chi theo creasing) | `stage/so-dau.jpg` |
| 4 | **Phiếu Tự Soi 3 Phút** (A4 297 × 210 mm gấp 3 cánh) | `print/folio-draft.pdf`, `folio/` | — (gấp cửa theo creasing) | `stage/phieu-tu-soi.jpg` |
| 5 | **Gạch Kê Gỗ Bần** (khối 228 × 152 × 76 mm + đai ôm 471 × 64 mm) | `print/block-band-draft.pdf`, `block/` | `block/block-drawing.svg` | `stage/gach-ke.jpg` |
| 6 | **Khăn Gấp Nệm 180 × 125 cm, Dây 2,44 m & Nhãn dệt 82 × 19 mm** | `blanket/strap-art.svg`, `tag/woven-tag.svg` (chưa có check dieline) | `blanket/blanket-drawing.svg`, `tag/tag-drawing.svg` | `stage/khan-gap.jpg` |
| — | Ảnh bìa sách, tỷ lệ tách gốm 8,5 cm, tổng thể cả bộ | `stage/bia.json`, `stage/kich-thuoc.json`, `stage/family.json` | — | `stage/bia.jpg`, `stage/kich-thuoc.jpg`, `stage/family.jpg` |

*Không có kiểm định khuôn tự động* cho khối gỗ bần, phần gỗ khắc của triện, hộp mực, khăn vải lanh, dây cotton, khoen thép và nhãn dệt.

---

## 2. Kết quả đo máy (`design-os-brand`, `look.py` L1–L5, `check_words.py`)

### Kiểm tra hệ thống (`validate` + `checks/`)
- **`tokens`: `pass`**, **`mark`: `pass`**, **`colour`: `pass`**, **`type`: `pass`**, **`artwork`: `pass`** (xem biên lai trong `checks/*.json`).
- **`validate`:** `ok` (`waiting for the owner: foundation, taste, mark, system, packaging, release`).
- **Thông số nét mảnh & khe hở logo theo `checks/mark.json` (in offset trên giấy không tráng phủ — giới hạn nét ≥ 0,1524 mm, khe hở ≥ 0,2286 mm):**
  - `seal.svg` ở 14 mm (`wheel-*-disc`, `stamp-tray`, `journal-band`): nét mỏng nhất **1,991 mm**, khe hẹp nhất **2,193 mm**.
  - `small.svg` ở 52 mm (`wheel-*-sleeve`, `folio`): nét mỏng nhất **0,330 mm**, khe hẹp nhất **0,344 mm**.
  - `small.svg` ở 48 mm (`stamp-sleeve`, `journal-sheet`, `block-band`): nét mỏng nhất **0,305 mm**, khe hẹp nhất **0,318 mm**.
  -Ngoài hồ sơ 10 bề mặt, kiểm tra trực tiếp bằng `design_os_brand.measure.narrowest` khi thiết kế: `master.svg` ở 90 mm đạt 0,214 / 0,407 mm; `symbol.svg` ở 40 mm đạt 0,490 / 0,918 mm.
- **Bảng mực trên profile `Euroscale Uncoated v2` (`checks/colour.json`):**
  - `ink` (**Mực chàm Sumi**, CMYK 35/19/0/83, tổng mực **137%**, spot `Yoga Muc`): ΔE2000 đo được 22,43 so với sRGB màn hình (do dải sRGB tối hơn gamut giấy không tráng phủ — xưởng cần in test tờ proof trên giấy thật).
  - `seal` (**Son chu sa**, CMYK 0/59/70/22, tổng mực **151%**, spot `Yoga Son`): ΔE2000 12,21.
  - `seal-deep` (**Son đậm**, CMYK 0/68/81/36, tổng mực **185%**, spot `Yoga Son Dam`): ΔE2000 16,75.
  - `stone` (**Đá ấm**, CMYK 9/12/16/0, **37%**, ΔE2000 1,58), `clay` (**Đất nung nhạt**, CMYK 7/17/17/0, **41%**, ΔE2000 1,33), `paper` (**Giấy gạo ấm**, **0%** để trắng giấy, ΔE2000 3,34).
- **`look.py` L1–L5 (10/10 bề mặt in):**
  - **L1 (`pass`):** Đủ 10/10 tờ duyệt và PDF nháp có nội dung.
  - **L2 (`pass`):** Sai lệch giữa Poppler (`pdftoppm` từ PDF) và librsvg (`*-artwork.svg`) là **0,00 mm²** trên cả 10/10 bề mặt (ngưỡng tối đa ≤ 0,1 mm²).
  - **L3 (`pass`):** Kích thước cắt khớp chính xác tuyệt đối 10/10 dieline (`140×140`, `313×124`, `128×116`, `230×70`, `420×126`, `171×48`, `297×210`, `471×64` mm).
  - **L4 (`pass`):** **0** live fonts trong toàn bộ 10 PDF (`outlined_only: true`).
  - **L5 (`pass`):** Chỉ xuất hiện đúng tên mực pha đã khai báo (`Yoga Muc`, `Yoga Son`, `Yoga Son Dam`) cộng nét kỹ thuật `Dieline` / `Crease`.
- **`source/check_words.py`:** `111 lines on the pieces, 44 on screens, board and book; banned: []; lines no script sets: []` (đã thử `--prove` bắt thành công câu bẫy có `đau`, `tuần`).

---

## 3. Tóm tắt kiểm tra mắt (`L6`–`L15` dùng `PRO` cho các bước đánh giá mù)

Chi tiết nguyên văn lưu tại [strangers-report.md](strangers-report.md).

- **L6 (`PRO` — `65c77ffe`, `d5617e6d`):** Cả 2 người xem mù `PRO` (1 mực `#1c232b`, 5 hướng) không phát hiện lỗi phản cảm/tang chế/chữ xấu nào. Triện `seal.svg` ở 40 px được chấm **Strong**. Nét xước *kasure* ở bản phối đầy đủ giữ nguyên tắc không dùng dưới 160 px (dùng `seal.svg` cho avatar và `small.svg` nét đặc cho bản in dưới 150 mm).
- **L7 (`c3901cd2`):** Tên *Yoga Đúng Biên Độ* an toàn khi phát âm 3 miền B/T/N, **nhưng bắt buộc viết đầy đủ dấu tiếng Việt** vì bản không dấu `"Yoga Dung Bien Do"` bị kẹp thẳng vào từ tiếng Anh `"dung"`.
- **L8–L11 (`thị giác`):** 6 món triển khai đồng bộ quanh trục *vòng mực hở & triện son*, cùng họ màu `ink / seal / stone / clay / paper`, không bị đứt hoa văn tại nếp gấp (đã soi `packs-look.png` và 23 trang `so-thuong-hieu.pdf`).
- **L12–L13:** Chữ tiếng Việt OFL tĩnh đủ dấu trên mọi kích thước in và 6 màn hình; khoảng cách chữ & dấu thanh không đụng dòng trên.
- **L14:** Cấu trúc chuyển động thể hiện qua `packs-look.png` và ảnh 3D Blender (đĩa xoay tròn trong áo khuyết chữ V, khay trượt theo miệng mở `-y`, sổ chữ chi, phiếu tự soi mở cửa 3 cánh); **chưa cắt mẫu bìa thật để thử độ trơn của đĩa xoay hay độ khít khay trượt**.
- **L15 (`PRO` — 2 vòng, 4 lượt đánh giá mù):**
  - *Vòng 1 (`eb50619b`, `d919feec`):* Thất bại ở lần dựng vật liệu trơn mịn ban đầu — người xem nhầm thành **set xà phòng thủ công / gạc y tế / thỏi son / thước dây / vòng cổ thú cưng**.
  - *Vòng 2 (`fbae5ef7`, `4863a1b3`, sau khi sửa hạt gỗ bần Voronoi, khấc cổ & vân con dấu gỗ phong, vải lanh dệt, dây tập sọc dọc bỏ vạch thước, tách gốm lộ chân đất nung):* Hết nhận nhầm thỏi son (**đọc ngay thành con dấu gỗ + hộp mực**), hết nhầm cốc thuốc (**đọc thành tách trà gốm thủ công**), xóa sạch rủi ro **thức ăn thú cưng (`CLEAR`)** và **bả/độc (`CLEAR`)**. Tuy nhiên khi làm mờ sạch chữ và đặt trên bàn trắng không có thảm tập, khối gỗ bần vẫn khiến người xem liên tưởng **bánh xà phòng yến mạch / khối mút nhám** trước khi nghĩ tới yoga -> mục **L15 cần bổ sung ảnh chụp thật bên cạnh thảm tập & thao tác tay của người tập** trước khi chạy quảng cáo công khai.

---

## 4. Những việc xưởng và chủ thương hiệu cần xác nhận

### Xưởng in, bế, gỗ, dệt cần kiểm thử mẫu thật (`Mẫu thử 1/1`)
1. **Giấy & độ trơn khớp động:** Độ dày bìa mỹ thuật không tráng phủ (đề xuất 250–300 gsm cho áo túi, hộp dấu, đai gạch; 300 gsm cho đĩa xoay; 250 gsm giấy gạo cho sổ gấp và phiếu A4), đường cấn gấp 6 nếp sổ chữ chi và độ khít khay kéo hộp dấu sau bế.
2. **Đĩa xoay 140 mm:** Khoảng hở khuy chữ V và độ ma sát quay trơn giữa đĩa giấy 300 gsm với hai tai gập dán bên trong áo túi.
3. **In mực pha (`Yoga Muc`, `Yoga Son`, `Yoga Son Dam`):** Bắt buộc xuất tờ thử màu trên chính lô giấy không tráng phủ sẽ in hàng loạt (đo lại so với `Euroscale Uncoated v2`), kiểm tra mép chuyển tint ngay tại đường cấn trên áo túi.
4. **Triện gỗ phong & hộp mực (`stamp/stamp-drawing.svg`):** Tay cầm 24 × 24 × 58 mm có khấc cổ, cao su khắc sóng `~` sâu 2 mm bám mực đều trên giấy 250 gsm không tráng mà không nhòe; tốc độ khô mực son chu sa khi gấp sổ lại.
5. **Khối gỗ bần (`block/block-drawing.svg`):** Tỷ trọng nén gỗ bần tự nhiên 228 × 152 × 76 mm chịu lực chống tay không sụp cạnh, bán kính bo 8 mm, độ bám của đai ôm 471 × 64 mm khi bày kệ hoặc ship.
6. **Khăn lanh & dây cotton + nhãn dệt (`blanket/blanket-drawing.svg`, `tag/tag-drawing.svg`):** Vải lanh thô không tẩy trắng độ co rút sau giặt; dây cotton 2,44 m rộng 38 mm thử tải kéo thực tế và độ khóa của hai khoen D thép mờ; nhãn dệt 82 × 19 mm sợi chàm/son kiểm độ sắc nét chữ trên khung dệt thật.

### Đang chờ chị Yến quyết định (`approvals: []`)
- **6 cổng duyệt của chủ thương hiệu đều đang CHỜ:** `foundation`, `taste`, `mark`, `system`, `packaging`, `release`.
- **Nội dung chữ nháp:** Duyệt lại từng dòng trên 2 đĩa xoay (6 nhịp thở + 6 vùng khớp), 7 câu hỏi tự soi 3 phút, câu mở đầu/kết trong Sổ Dấu Nhịp Thở, và bộ bài đăng `screen/`.
- **Thông tin liên hệ chưa điền:** Địa chỉ, số điện thoại, link lớp/trang chủ của chị Yến chưa đặt vào mặt sau ấn phẩm để tránh điền bừa dữ liệu giả.
