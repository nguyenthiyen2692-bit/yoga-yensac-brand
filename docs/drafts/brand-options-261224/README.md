# [DRAFT - Mức 1] Đề xuất 2 Phương án Nhận diện Thương hiệu & Hướng dẫn Tự làm Từ Số 0

> **Trạng thái:** Owner **lịch k** đã duyệt **Mức 2** (24/12/2026): hướng chủ đạo **Phương án 01 — *Quạt Giấy***. Phương án 02 giữ **tham chiếu lưu trữ** (không sản xuất chính).  
> **Cổng duyệt `design-os-brand` (`approvals` trong từng `brand.json`):** vẫn `[]` — AI không tự ghi `approve` thay Owner; quyết định Mức 2 được ghi tại `docs/DECISIONS-NEEDED.md`.  
> **Tình trạng vật lý thực tế:** **Chưa món nào được in, bế, may, dệt, nén gỗ bần hay khắc gỗ ngoài đời thật.** Toàn bộ ảnh 3D sản phẩm (`stage/*.jpg`, `goi-ban-giao-261224/anh/*.png`) do Blender 5.2 Cycles dựng trực tiếp từ file đồ họa & bản vẽ kỹ thuật. Toàn bộ tài sản đã được commit đầy đủ vào nhánh này — bao gồm `proof/*.svg`, `print/*-draft.pdf`, sách thương hiệu `so-thuong-hieu.pdf`, ảnh render độ phân giải cao, bản vẽ xưởng `ban-ve/*.pdf`, `archive/` các vòng trước và bộ quá trình 2D `workflow-kit-2d-process/` — thông qua ngoại lệ `.gitignore` riêng cho `docs/drafts/brand-options-261224/**/*.pdf` (ấn phẩm không chứa PII), trong khi các PDF/dữ liệu học viên ngoài thư mục này vẫn bị chặn chặt theo PDPL.

Bản này tiếp nối **PR #4** (`feat/brand-starter-kit-samples` — bản nháp HTML tông xanh xô thơm đang giữ trạng thái OPEN). Sau khi thử nghiệm các concept hướng **mực & dấu triện son** và triển khai qua dây chuyền kiểm định kỹ thuật (`brand-design-workflow-kit` + `design-os-brand`), dưới đây là **2 Phương án hoàn chỉnh** kèm **[Hướng dẫn Từ Số 0 → Bàn Giao (From Scratch → Final)](./HUONG-DAN-TU-DAU-DEN-CUOI.md)** để Yến có thể xem, chọn, hoặc tự xây dựng lại toàn bộ bộ nhận diện từ đầu.

---

## 1. So sánh nhanh 2 Phương án

| Tiêu chí | Phương án 01 — *Quạt Giấy* (`option-1-quat-giay/`) **`← CHỦ ĐẠO · Mức 2`** | Phương án 02 — *Mực & Hơi Thở* (`option-2-muc-hoi-tho/`) *`(tham chiếu lưu trữ)* |
|---|---|---|
| **Ý niệm cốt lõi** | *Chốt quạt là khớp, nan quạt là xương, quạt chỉ mở tới mức vừa hôm nay. Dừng ở đâu, kẹp đỏ ở đó.* | *Vòng mực hở một hơi, một triện son.* Vòng tròn mực không ép khép hết vòng — chỉ đóng dấu son khi hơi thở còn êm. |
| **Bảng màu chính** (`tokens/`) | `ink` Mực `#1c232b` (`Yoga Muc`) · `seal` Đỏ son `#c8402b` (`Yoga Son`) · `mist` Hồ thủy `#b9cfc6` · `mist-pale` Hồ thủy nhạt `#cfdfd8` · `peach` Hồng nhạt `#f1cfc5` · `paper` Giấy điệp `#fbf8f2` | `ink` Mực chàm Sumi `#1c232b` (`Yoga Muc`) · `seal` Son chu sa `#c8523b` (`Yoga Son`) · `seal-deep` Son đậm `#a2341f` (`Yoga Son Dam`) · `stone` Đá ấm `#e6dfd3` · `clay` Đất nung nhạt `#ebd6cb` · `paper` Giấy gạo ấm `#fbf8f2` |
| **Phông chữ OFL tĩnh** | `Crimson Pro Bold` (`display`, line-height `1.15`) + `Be Vietnam Pro` (`BeVietnamPro-Medium.ttf`, `text`, line-height `1.45`) | `Newsreader` (`Newsreader-SemiBold.ttf`, `display`, line-height `1.3`) + `Plex Mono` (`IBMPlexMono-Medium.ttf`, `label`, line-height `1.35`) + `Be Vietnam Pro` (`BeVietnamPro-Medium.ttf`, `text`, line-height `1.45`) |
| **Bộ vật phẩm vật lý** | **Quạt Hôm Nay** & **Quạt Thở Chậm** (21 cm + bao), Thư chào gấp quạt 2 mặt, Thẻ kéo tháng, Bộ 10 thẻ 1 chốt, Dây tập `2,44 m` 1 kẹp, Gối 3 tầng rút tấm (vòng đai ~`896 mm` theo mô hình), Kẹp gỗ đỏ (mở ngàm ~`8,1 mm` tính toán), Nhãn dệt (`82 × 19 mm`) | Đĩa xoay **Vòng Thở Hôm Nay** (`140 mm` + áo `146 × 106 mm` Đá ấm), Đĩa xoay **Vòng Khớp Hôm Nay** (Đất nung nhạt), **Hộp Dấu Nhịp Thở** (khay kéo + triện gỗ phong `24 × 24 × 58 mm` + hộp mực son), **Sổ Dấu Nhịp Thở** gấp chữ chi 6 trang (`420 × 126 mm`), **Phiếu Tự Soi 3 Phút** A4 gấp 3 cánh, **Gạch Kê Gỗ Bần** (`228 × 152 × 76 mm`), **Khăn Gấp Nệm** (`180 × 125 cm`) + Dây cotton `2,44 m` + Nhãn dệt |
| **Bộ ấn phẩm số** (`screen/`) | Avatar `800×800` (cho khung tròn), Cover Facebook `1640×624`, Khung Live, 3 thẻ bài đăng | Avatar `800×800` (triện `seal.svg`, cho khung tròn), Cover `1600×900` (16:9), Khung Live, 3 thẻ bài đăng |
| **Tình trạng kiểm định** | `validate: ok` (chờ 6 cổng duyệt), `check_words.py` đạt (hồ sơ lưu `artwork.json`, `tokens.json`, `report-production.md`). Lưu ý: `source/habit_sheet.py` ở thư mục `paper/` chưa dựng lại ở vòng cuối; có 1 số bề mặt may/gỗ chưa có kiểm khuôn tự động. | `validate: ok` (chờ 6 cổng duyệt), `design-os-brand look` L1–L5 sai số **0,00 mm²** trên 10/10 bề mặt, `check_words.py` đạt, đủ 5 file `checks/*.json`, đã chạy **L6 + L15 kiểm mù bằng model `PRO`** (`checks/strangers-report.md`). |
| **Điểm mạnh / cần cân nhắc** | Cử chỉ **mở quạt — kẹp đỏ** rất trực quan cho biên độ an toàn; tuy nhiên sản xuất nan quạt tre & đinh tán thực tế phức tạp hơn, giá thành mẫu thử cao hơn. | Cấu trúc **đĩa xoay + triện son + sổ chữ chi + gạch gỗ bần** thực tế hơn cho bộ đồ tập ở nhà và dễ in/bế theo lô vừa; vẫn cần 2 lưu ý nhỏ trước khi chốt Mức 2 (xem mục 5). |

---

## 2. Tờ tổng quan hai Phương án (`board/board.jpg`)

### Phương án 01 — *Quạt Giấy*
[![Tờ thương hiệu Phương án 01 — Quạt Giấy](./option-1-quat-giay/board/board.jpg)](./option-1-quat-giay/board/board.jpg)

→ Xem thư mục đầy đủ: [`option-1-quat-giay/`](./option-1-quat-giay/README.md) · Báo cáo xưởng: [`checks/report-production.md`](./option-1-quat-giay/checks/report-production.md) · Phiếu giao trọn bộ: [`DOC-TRUOC.md`](./option-1-quat-giay/goi-ban-giao-261224/DOC-TRUOC.md) · Sổ thương hiệu: [`so-thuong-hieu.pdf`](./option-1-quat-giay/goi-ban-giao-261224/so-thuong-hieu.pdf) · Tài sản: [`proof/`](./option-1-quat-giay/proof/), [`print/`](./option-1-quat-giay/print/), [`paper/habit-sheet.pdf`](./option-1-quat-giay/paper/habit-sheet.pdf), [`archive/`](./option-1-quat-giay/archive/)

### Phương án 02 — *Mực & Hơi Thở*
[![Tờ thương hiệu Phương án 02 — Mực và Hơi Thở](./option-2-muc-hoi-tho/board/board.jpg)](./option-2-muc-hoi-tho/board/board.jpg)

→ Xem thư mục đầy đủ: [`option-2-muc-hoi-tho/`](./option-2-muc-hoi-tho/README.md) · Báo cáo xưởng: [`checks/report-production.md`](./option-2-muc-hoi-tho/checks/report-production.md) · Nhật ký kiểm mù `PRO`: [`checks/strangers-report.md`](./option-2-muc-hoi-tho/checks/strangers-report.md) · Phiếu giao trọn bộ: [`DOC-TRUOC.md`](./option-2-muc-hoi-tho/goi-ban-giao-261224/DOC-TRUOC.md) · Hướng dẫn xưởng in: [`GUI-XUONG.md`](./option-2-muc-hoi-tho/goi-ban-giao-261224/file-in/GUI-XUONG.md) · Sổ thương hiệu: [`so-thuong-hieu.pdf`](./option-2-muc-hoi-tho/goi-ban-giao-261224/so-thuong-hieu.pdf) · Tài sản: [`proof/`](./option-2-muc-hoi-tho/proof/), [`print/`](./option-2-muc-hoi-tho/print/)

---

## 3. Bộ Logo SVG & Ấn phẩm Số

| Thành phần | Phương án 01 (*Quạt Giấy*) | Phương án 02 (*Mực & Hơi Thở*) |
|---|---|---|
| **Logo chính (`master.svg`)** | <img src="./option-1-quat-giay/mark/master.svg" width="320" alt="Option 1 Master Logo"> | <img src="./option-2-muc-hoi-tho/mark/master.svg" width="320" alt="Option 2 Master Logo"> |
| **Biểu tượng (`symbol.svg`) & Triện (`seal.svg`)** | <img src="./option-1-quat-giay/mark/symbol.svg" width="140" alt="Option 1 Symbol"> <img src="./option-1-quat-giay/mark/seal.svg" width="90" alt="Option 1 Seal"> | <img src="./option-2-muc-hoi-tho/mark/symbol.svg" width="140" alt="Option 2 Symbol"> <img src="./option-2-muc-hoi-tho/mark/seal.svg" width="90" alt="Option 2 Seal"> |
| **Ảnh đại diện (`avatar.png`)** | <img src="./option-1-quat-giay/screen/avatar.png" width="180" alt="Option 1 Avatar"> | <img src="./option-2-muc-hoi-tho/screen/avatar.png" width="180" alt="Option 2 Avatar"> |
| **Ảnh bìa (`cover.png`)** | <img src="./option-1-quat-giay/screen/cover.png" width="320" alt="Option 1 Cover"> | <img src="./option-2-muc-hoi-tho/screen/cover.png" width="320" alt="Option 2 Cover"> |

<details>
<summary>Xem thêm 3 mẫu bài đăng & khung lớp Live của cả 2 Phương án</summary>

#### Phương án 01 — Bài đăng & Khung Live
| `post-1.png` | `post-2.png` | `post-3.png` | `live-frame.png` |
|---|---|---|---|
| ![Opt1 Post 1](./option-1-quat-giay/screen/post-1.png) | ![Opt1 Post 2](./option-1-quat-giay/screen/post-2.png) | ![Opt1 Post 3](./option-1-quat-giay/screen/post-3.png) | ![Opt1 Live](./option-1-quat-giay/screen/live-frame.png) |

#### Phương án 02 — Bài đăng & Khung Live
| `post-1.png` | `post-2.png` | `post-3.png` | `live-frame.png` |
|---|---|---|---|
| ![Opt2 Post 1](./option-2-muc-hoi-tho/screen/post-1.png) | ![Opt2 Post 2](./option-2-muc-hoi-tho/screen/post-2.png) | ![Opt2 Post 3](./option-2-muc-hoi-tho/screen/post-3.png) | ![Opt2 Live](./option-2-muc-hoi-tho/screen/live-frame.png) |

</details>

---

## 4. Ảnh 3D dựng trực tiếp từ file in (`stage/*.jpg`)

### Phương án 01 — *Quạt Giấy* (ảnh dựng Blender)

| Tổng thể cả bộ (`family.jpg`) | Quạt Hôm Nay (`quat-hom-nay.jpg`) | Quạt Thở Chậm (`quat-tho-cham.jpg`) |
|---|---|---|
| ![Opt1 Family](./option-1-quat-giay/stage/family.jpg) | ![Opt1 Fan Today](./option-1-quat-giay/stage/quat-hom-nay.jpg) | ![Opt1 Fan Slow](./option-1-quat-giay/stage/quat-tho-cham.jpg) |

| Thư chào (`thu.jpg`) | Thẻ kéo (`the-keo.jpg`) | Bộ 10 thẻ (`the-xoe.jpg`) |
|---|---|---|
| ![Opt1 Letter](./option-1-quat-giay/stage/thu.jpg) | ![Opt1 Pull](./option-1-quat-giay/stage/the-keo.jpg) | ![Opt1 Cards](./option-1-quat-giay/stage/the-xoe.jpg) |

| Gối 3 tầng (`goi.jpg`) | Dây tập 2,44 m (`day.jpg`) | Kẹp gỗ đỏ (`kep.jpg`) |
|---|---|---|
| ![Opt1 Cushion](./option-1-quat-giay/stage/goi.jpg) | ![Opt1 Strap](./option-1-quat-giay/stage/day.jpg) | ![Opt1 Peg](./option-1-quat-giay/stage/kep.jpg) |

---

### Phương án 02 — *Mực & Hơi Thở* (ảnh dựng Blender)

| Tổng thể cả bộ (`family.jpg`) | Vòng Thở Hôm Nay (`vong-tho.jpg`) | Vòng Khớp Hôm Nay (`vong-khop.jpg`) |
|---|---|---|
| ![Opt2 Family](./option-2-muc-hoi-tho/stage/family.jpg) | ![Opt2 Wheel Breath](./option-2-muc-hoi-tho/stage/vong-tho.jpg) | ![Opt2 Wheel Joint](./option-2-muc-hoi-tho/stage/vong-khop.jpg) |

| Hộp Dấu Nhịp Thở (`hop-dau.jpg`) | Sổ Dấu Nhịp Thở (`so-dau.jpg`) | Phiếu Tự Soi 3 Phút (`phieu-tu-soi.jpg`) |
|---|---|---|
| ![Opt2 Stamp Box](./option-2-muc-hoi-tho/stage/hop-dau.jpg) | ![Opt2 Journal](./option-2-muc-hoi-tho/stage/so-dau.jpg) | ![Opt2 Folio](./option-2-muc-hoi-tho/stage/phieu-tu-soi.jpg) |

| Gạch Kê Gỗ Bần (`gach-ke.jpg`) | Khăn Gấp Nệm & Dây (`khan-gap.jpg`) | Tỷ lệ kích thước (`kich-thuoc.jpg`) |
|---|---|---|
| ![Opt2 Cork Block](./option-2-muc-hoi-tho/stage/gach-ke.jpg) | ![Opt2 Blanket](./option-2-muc-hoi-tho/stage/khan-gap.jpg) | ![Opt2 Size](./option-2-muc-hoi-tho/stage/kich-thuoc.jpg) |

---

### Quá trình tìm ý & xuất 2D Vector (`workflow-kit-2d-process/`)

Toàn bộ hồ sơ chạy thực tế qua 5 Stage / 5 Gate của `brand-design-workflow-kit` trước khi sang chế bản in được lưu đầy đủ tại [`workflow-kit-2d-process/`](./workflow-kit-2d-process/BRIEF.md):

- **Hồ sơ & bàn giao 2D:** [`BRIEF.md`](./workflow-kit-2d-process/BRIEF.md) · [`deliverables/README.md`](./workflow-kit-2d-process/deliverables/README.md) · [`deliverables/tokens/brand-tokens.json`](./workflow-kit-2d-process/deliverables/tokens/brand-tokens.json) · [`deliverables/fonts/`](./workflow-kit-2d-process/deliverables/fonts/README.md) (kèm TTF/WOFF2 & gói ZIP).

<details>
<summary>Xem bảng phác thảo sáng tạo, kiểm khớp IoU Gate 4 và bộ biến thể SVG (workflow-kit-2d-process/)</summary>

| Tổng quan hướng sáng tạo v3 | Kiểm khớp IoU Concept vs Master (`Gate 4`) | Toàn bộ biến thể Logo SVG (`Stage 5`) |
|---|---|---|
| ![Creative Directions v3](./workflow-kit-2d-process/concepts/creative_directions_v3/_creative_directions_v3_overview.png) | ![Gate 4 IoU Diff](./workflow-kit-2d-process/concepts/_gate4_concept_vs_master.png) | ![SVG Variants Proof](./workflow-kit-2d-process/deliverables/logo-svg/_preview_all_variants.png) |

</details>

---

## 5. Sau duyệt Mức 2 (24/12/2026) — việc còn lại trước in thật

1. **Đã chốt:** **Phương án 01 (*Quạt Giấy*)** làm hướng chủ đạo; toàn bộ copy tiếng Việt Mức 2 trên `brand-kit-mau/` và bề mặt in Phương án 01; khối liên hệ mặt sau (Fanpage inbox); nhắc **KHÔNG GÒ ÉP** trên đĩa vòng khớp (lưu trữ Phương án 02). Chi tiết: `docs/DECISIONS-NEEDED.md`.
2. **Trước ký in hàng loạt:** đặt **mẫu thử 1/1** theo `option-1-quat-giay/goi-ban-giao-261224/file-in/GUI-XUONG.md` (giấy không tráng, nan quạt, kẹp, may/dệt).
3. **Tham chiếu kiểm mù `PRO` (Phương án 02 — lưu trữ):** đọc lại khi dùng ảnh/món từ bộ 02:
   - **Tên thương hiệu (`L7`):** Tên *Yoga Đúng Biên Độ* an toàn ở cả 3 miền Bắc – Trung – Nam, **nhưng bắt buộc viết đủ dấu tiếng Việt** (không viết không dấu ở bất kỳ logo phụ, tên tag hay handle gây hiểu lầm sang tiếng Anh).
   - **Ảnh sản phẩm thương mại (`L15`):** Qua 2 vòng test mù khi làm mờ chữ, con dấu gỗ và tách trà đã nhận diện tốt, **riêng khối gỗ bần đặt đơn lẻ trên bàn trắng vẫn dễ bị người lạ nhìn nhầm thành xà phòng yến mạch / mút nhám**. Trước khi dùng ảnh thật truyền thông, cần chụp đặt cạnh thảm tập & bàn tay thao tác.
4. **Re-export PNG/PDF** sau thay đổi artwork: `brand-kit-mau/previews/*.png`, `option-1-quat-giay/goi-ban-giao-261224/`, `print/*-draft.pdf` — chưa chạy tự động trong PR này; Owner hoặc xưởng xuất lại từ HTML/proof khi sẵn sàng in.

---

## 6. Muốn tự làm lại từ đầu theo quy trình chuẩn?

Mở file hướng dẫn chi tiết từng bước dành riêng cho Yến tại đây:

👉 **[Hướng dẫn Từ Số 0 → Bàn Giao (From Scratch → Final)](./HUONG-DAN-TU-DAU-DEN-CUOI.md)**
