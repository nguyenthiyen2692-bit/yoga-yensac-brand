# Yoga Đúng Biên Độ · Bộ Nhận Diện Thương Hiệu Chính Thức (Stage 5 Handoff)

> **Phong cách chủ đạo:** *Mực Hơi Thở* (Modern Kyoto–Saigon Ink Gallery) — **Thảm Tập An Tâm**  
> **Nguyên tắc gốc:** *Nét Mực Có Điểm Dừng · Dấu Đỏ Khẳng Định Bản Sắc*

---

## 1. Danh Mục Tệp Bàn Giao (`deliverables/`)

### A. Bộ Vector Chuẩn Sản Xuất (`logo-svg/` — Pure `<path>`, 0 `<text>`, 0 `<filter>`, 0 lỗi Audit)
| Tệp | Kích thước (`viewBox`) | Quy chuẩn màu / cấu trúc | Khi nào dùng |
| :--- | :--- | :--- | :--- |
| `logo_full_stacked.svg` | `1000×800` | `#1C232B` + `#C8523B` (2 màu) | Cover dọc, bìa tài liệu in A4, khung mở đầu Zoom/Meet, trang chủ hero trên nền giấy gạo `#FBF8F2`. |
| `logo_full_horizontal.svg` | `1400×480` | `#1C232B` + `#C8523B` (tỷ lệ khớp `board_2_print_tactile`) | Navbar web, header slide/tài liệu ngang, banner Facebook `1640×624`, thảm/túi tote nhãn ngang. |
| `logo_mono_dark.svg` | `1000×800` | Đơn sắc `#1C232B` (`1` bản in) | In lụa 1 màu, khắc dấu mộc cao su, đóng dấu hóa đơn/nhãn hộp kraft, giấy sáng. |
| `logo_mono_light.svg` | `1000×800` | Đơn sắc `#FBF8F2` (**thu 96%** chống chói irradiation) | Mọi nền tối (`#1C232B`), footer tối, thanh overlay video Zoom/YouTube. **Khuyên dùng cho bề mặt tối cỡ nhỏ** thay vì dấu triện đỏ mảnh (`3.57:1`). |
| `avatar_submark.svg` | `800×800` | Nền `<g id="carrier">` `#FBF8F2` + biểu tượng `#1C232B` & `#C8523B` | Ảnh đại diện Facebook/YouTube/Zalo (`40–48px` đến `800×800`), favicon lớn. Giữ nguyên nền `#FBF8F2` bên trong khi nền tảng tự cắt bo tròn. |
| `wordmark_only.svg` | `1200×240` | Chữ vector `Be Vietnam Pro 500` (`#1C232B`, tracking `+0.10`) | Dải chân trang hẹp, nhãn phụ, hoặc nơi vòng tròn mực sumi đã đứng riêng gần đó. |
| `_preview_all_variants.png` | Proof Sheet | Kiểm tra nền sáng/tối + mô phỏng mù màu CVD (Machado 2009) | Tệp đối chiếu nhanh cho designer & nhà in trước khi xuất bản. |

> **Bản gốc lưu trữ:** `_00_master_lockup.svg` được lưu nguyên vẹn SHA-256 trong `../concepts/_00_master_lockup.svg` (IoU Stage 4 đạt `87.61%`).

---

## 2. Hệ Màu Thương Hiệu (HEX · OKLCH · CMYK · WCAG)

| Vai trò | Tên gọi | HEX | OKLCH | CMYK Ước Lượng (TAC) | Tương phản WCAG (`#FBF8F2` / `#1C232B` / `#FFFFFF`) | Quy tắc sử dụng |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `surface-light` | Giấy gạo ấm (*Rice Paper*) | `#FBF8F2` | `oklch(98.0% 0.009 84.6)` | `C0 M1 Y4 K2` (`7%`) | `1.0:1` / `14.96:1` / `1.06:1` | Nền chính web, thẻ bài đăng 4:5, A4 Lead Magnet. |
| `primary` / `surface-dark` | Mực chàm Sumi | `#1C232B` | `oklch(25.3% 0.018 252.0)` | `C35 M19 Y0 K83` (`137%`) | `14.96:1 (AAA)` / `1.0:1` / `15.85:1` | Chữ chính, vòng mực sumi, nút chính, nền tối. |
| `accent` | Son chu sa triện `YĐ` | `#C8523B` | `oklch(58.9% 0.156 32.9)` | `C0 M59 Y70 K22` (`151%`) | `4.19:1 (AA-large)` / `3.57:1` / `4.44:1` | Dấu triện `YĐ`, số thứ tự lớn, nhấn đồ họa `>= 18pt` / `3:1`. |
| `accent-aa` | Son chu sa chuẩn AA | `#A2341F` | `oklch(48.5% 0.149 32.9)` | `C0 M68 Y81 K36` (`185%`) | `6.50:1 (AA)` / `2.30:1` / `6.89:1 (AA)` | **Bắt buộc cho link, chữ nhấn & nút CTA chữ trắng/kem trên nền sáng.** |
| `accent-dark-ui` | San hô trên nền tối | `#E36F58` | `oklch(67.4% 0.149 32.7)` | `C0 M51 Y61 K11` (`123%`) | `2.97:1` / `5.04:1 (AA)` / `3.14:1` | Text nhấn / link / tag đỏ trên bề mặt `#1C232B`. |
| `muted` | Xám đá trung | `#656B70` | `oklch(52.4% 0.011 243.0)` | `C10 M4 Y0 K56` (`70%`) | `5.09:1 (AA)` / `2.94:1` / `5.40:1 (AA)` | Chú thích ảnh, phụ đề, metadata, placeholder. |
| `border` | Sương đá | `#9AA1A8` | `oklch(70.6% 0.013 248.0)` | `C8 M4 Y0 K34` (`46%`) | `2.46:1` / `6.07:1 (AA)` / `2.61:1` | **Chỉ dùng cho đường kẻ mảnh, viền chia ô; không dùng làm màu chữ.** |

---

## 3. Quy Chuẩn Quang Học, Bố Cục & Chế Bản In Ấn (Prepress)

### Khoảng thở & kích thước tối thiểu
- **Khoảng thở an toàn (Clearspace):** Tối thiểu **`0.25×` chiều cao biểu tượng sumi** xung quanh cả 4 phía. Không đặt chữ hoặc mép khung chạm sát vào dấu triện `YĐ`.
- **Kích thước tối thiểu (Minimum Size):**
  - Lockup đầy đủ (`stacked` / `horizontal`): **rộng `>= 24mm`** khi in (hoặc **`>= 140px`** trên màn hình).
  - Biểu tượng độc lập / avatar (`avatar_submark.svg`): **rộng `>= 12mm`** khi in (hoặc **`>= 40px`** trên màn hình).
- **Quy tắc nền avatar (`avatar_submark.svg`):** Luôn giữ phần nền `#FBF8F2` bên trong khi tải lên avatar tròn Facebook/Zalo/YouTube — giữ tương phản `14.96:1 (AAA)` cho vòng mực và tách triện đỏ `#C8523B` sạch khỏi nền trắng hay giao diện dark-mode.
- **Quy tắc đảo âm trên nền tối:** Dùng `logo_mono_light.svg` (đã bù trừ giãn quang học `96%`) thay vì ghép trực tiếp triện `#C8523B` nét mảnh trên nền tối kích thước nhỏ (`3.57:1`).

### Kỹ thuật in ấn (Print / Merch / A4 Offset & Screen Print)
- **Tổng lượng mực (TAC):** Tất cả màu thương hiệu có TAC rất an toàn (`70%–185%`), đạt chuẩn tuyệt đối dưới ngưỡng **`<= 280%` giấy không tráng phủ (uncoated)** và **`<= 300%` giấy tráng phủ (coated)**. Không sử dụng `#000000` ghép nhiều kẽm.
- **Sàn tram tối thiểu (Screen Tint Floor):** Tránh in tram `< 7%` (coated) hoặc `< 10%` (uncoated) vì dễ mất hạt khi lên bản in. Với nền `#FBF8F2` (`C0 M1 Y4 K2`), **không in phủ tram CMYK** lên giấy — hãy chọn trực tiếp **giấy mỹ thuật màu kem/ngà tự nhiên** (Munken Pure / giấy gạo uncoated) rồi mới in mực chàm + đỏ lên trên.
- **Bù trừ nở điểm tram (-5% Press Dot-Gain):** Khi in offset/in lụa trên giấy thấm mực hoặc vải canvas/vải lanh chưa tráng phủ, nhắc nhà in thiết lập **giảm `-5%` dot-gain** ở vùng nét chổi lông mảnh (whisks) của `sumi_ring_path` và giữ khoảng hở âm bản cắt dấu tối thiểu **`>= 1.2mm` (`>= 2.0pt`)**.
- **Chữ nhỏ `<= 10pt` trong bản in (A4 Lead Magnet / PAR-Q+):** Đặt `K100%` (**overprint Black**) thay vì in 4 màu tách lớp (`C35 M19 Y0 K83`) để tránh lệch tram mờ chữ tiếng Việt có dấu.

---

## 4. Hệ Font Tiếng Việt Đóng Gói Offline (`fonts/`)

Mọi font đều mang giấy phép mở **SIL OFL**, hỗ trợ đầy đủ bảng mã **`latin`, `latin-ext`, `vietnamese`** và giữ nguyên vẹn dấu chồng tiếng Việt (`ắ, ệ, ữ, Đ, Ộ`):

| Vai trò | Họ font | Weights đóng gói | Ứng dụng cụ thể |
| :--- | :--- | :--- | :--- |
| **Display & UI Sans** | `Be Vietnam Pro` | `400, 500, 600` | Tiêu đề lớn, chữ khóa nhận diện, thanh điều hướng, nút bấm, biểu mẫu PAR-Q+. |
| **Editorial Serif** | `Newsreader` | `400, 500` | Tài liệu A4 Lead Magnet *"Phiếu Tự Soi Thói Quen Cơ Thể 3 Phút"*, bài đọc dài, trích dẫn định vị **"An tâm"**. |
| **Monospace / Nhịp thở** | `IBM Plex Mono` | `400, 500` | Đếm nhịp **Thở Để Hạ Nhiệt** (`4-6`, `04:00`), mã bước sàng lọc 3 tầng & 12 nhóm 115. |

- **Cài đặt máy tính / Canva / Figma / Affinity:** Giải nén `fonts/yoga-dung-bien-do-google-fonts.zip` → thư mục `desktop/*.ttf`.
- **Self-host Web:** Copy thư mục `fonts/web/` (`.woff2`) cùng `fonts/fonts.css` — không phụ thuộc CDN ngoài, tuân thủ sạch quyền riêng tư PDPL.

---

## 5. Hệ Token Lập Trình & AI (`tokens/` + `DESIGN.md`)

- `tokens/brand-tokens.json`: Chuẩn **W3C DTCG 2 tầng** (`primitive` + `semantic` + `$extensions.brandkit` chứa WCAG & CMYK). Đã kiểm định biên dịch thành công (`exit 0`) sang `css`, `tailwind`, và `figma` qua `design-os` CLI (`ui tokens compile`).
- `tokens/tokens.css`: Biến CSS `:root` và `[data-theme="dark"]` dùng trực tiếp trên web.
- `DESIGN.md`: Tài liệu hệ thống chuẩn hóa 8 mục cho công cụ thiết kế & AI coding agent, đã kiểm định qua `ui designmd audit` (`13 PASS, 0 FAIL`; cảnh báo duy nhất `source-tokens-available` do bộ nhận diện mới chưa có HTML nguồn để crawl).
