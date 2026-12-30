# Yoga Đúng Biên Độ — Phương án 02 (Mực & Hơi Thở)

> Ý niệm cốt lõi: **Vòng mực hở một hơi, một triện son.** Vòng tròn mực không ép khép hết vòng — dừng lại ở biên độ dễ chịu hôm nay, chỉ đóng dấu son khi hơi thở còn êm.

**Tham chiếu lưu trữ** — Owner đã chốt **Phương án 01 *Quạt Giấy*** làm hướng Mức 2 (24/12/2026). Phương án 02 giữ nguyên hồ sơ kiểm định `design-os-brand` để đối chiếu ý tưởng *mực & hơi thở*; **không** dùng làm bộ sản xuất chính. Đĩa vòng khớp đã đổi nhắc **KHÔNG GÒ ÉP** (không còn cụm thuộc `rules/banned-terms.yaml`). Chưa món nào in thật — ảnh 3D Blender từ file in.

![Tờ thương hiệu Phương án 02](board/board.jpg)

## Cấu trúc thư mục

- `brand.json`: Hồ sơ thương hiệu (`design-os-brand/1`), lưu 10 bề mặt in + 1 bộ màn hình, 6 màu bảng mực và 3 phông chữ OFL tĩnh hỗ trợ đầy đủ tiếng Việt (`Newsreader-SemiBold.ttf`, `IBMPlexMono-Medium.ttf`, `BeVietnamPro-Medium.ttf`).
- `board/`: Bảng tổng quan một trang (`board/board.jpg`) và cấu hình sổ thương hiệu (`board/board.json`).
- `mark/`: Bộ logo thuần nét vector (`master.svg`, `stacked.svg`, `symbol.svg`, `small.svg` dùng 1 bản mực chàm nét đặc cho cỡ dưới 150 mm, và `seal.svg` triện son khắc nét sóng hơi thở đứng riêng).
- `screen/`: Bộ ấn phẩm số (`avatar.{svg,png}`, `cover.{svg,png}`, `post-1..3.{svg,png}`, `live-frame.{svg,png}`).
- `wheel/`, `wheel-joint/`: Món 1 — **Vòng Thở Hôm Nay** (nền Đá ấm `#e6dfd3`) & **Vòng Khớp Hôm Nay** (nền Đất nung nhạt `#ebd6cb`), đĩa xoay 140 mm trong áo túi trượt 146 × 106 mm.
- `stamp/`: Món 2 — **Hộp Dấu Nhịp Thở** (khay kéo đất nung 80 × 68 × 24 mm, áo bọc 82 × 70 × 25,5 mm, bản vẽ `stamp-drawing.svg` cho triện gỗ phong 24 × 24 × 58 mm và hộp mực son chu sa 36 × 36 × 14 mm).
- `journal/`: Món 3 — **Sổ Dấu Nhịp Thở** (giấy gạo 250 gsm gấp chữ chi 6 trang 420 × 126 mm + đai ôm sổ 48 mm).
- `folio/`: Món 4 — **Phiếu Tự Soi Thói Quen Cơ Thể 3 Phút** (A4 297 × 210 mm gấp ba cánh, gồm 7 câu hỏi thói quen trích từ `daily-ergonomic-self-check-guide.md` của repo `yoga-mantra`, ô đóng dấu son và ghi chú tự quan sát phi y khoa).
- `block/`: Món 5 — **Gạch Kê Gỗ Bần** (đai ôm 471 × 64 mm + bản vẽ `block-drawing.svg` cho khối gỗ bần 228 × 152 × 76 mm bo cạnh 8 mm).
- `blanket/`, `tag/`: Món 6 — **Khăn Gấp Nệm & Dây Cotton** (`strap-art.svg`, `blanket-drawing.svg` cho khăn lanh thô 180 × 125 cm và dây cotton 2,44 m hai khoen D thép; `woven-tag.svg`, `tag-drawing.svg` cho nhãn dệt 82 × 19 mm).
- `proof/`, `print/`: 10 tờ duyệt (`*.svg`) và 10 file PDF in nháp tách mực (`*-draft.pdf`, chưa phải PDF/X).
- `stage/`: 10 cảnh Blender 5.2 ánh sáng bàn ban ngày (`*.json`, `*.jpg`) và mã tạo hình học/vật liệu (`mesh.py`, `stamp.py`, `block.py`, `blanket.py`, `teacup.py`).
- `source/`: Mã Python sinh toàn bộ logo, dieline, layout, màn hình và script kiểm từ cấm (`check_words.py`, `check_all.sh`).
- `checks/`: Biên lai đo kiểm `design-os-brand` (`tokens.json`, `mark.json`, `colour.json`, `type.json`, `artwork.json`), nhật ký kiểm mù `PRO` (`strangers-report.md`) và báo cáo sản xuất (`report-production.md`).
