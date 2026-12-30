# Hướng dẫn Tự làm Bộ Nhận Diện Thương Hiệu: Từ Số 0 → Bàn Giao (From Scratch → Final)

> **Dành cho:** Owner Nguyễn Thị Yến (và AI đồng hành trong Claude Code / Antigravity / Cursor)  
> **Phạm vi:** Hướng dẫn chuẩn hóa để Yến có thể **tự tay khởi tạo, khoá gu, kiểm định, dựng 3D và đóng gói bàn giao** một bộ nhận diện mới từ số 0 — hoặc tự chỉnh sửa **Phương án 01 / Phương án 02** trong nhánh này mà không bỏ sót ranh giới an toàn nào của `yoga-mantra`.

---

## Mục lục nhanh

1. [Tổng quan kiến trúc 3 tầng](#1-tổng-quan-kiến-trúc-3-tầng)
2. [Chuẩn bị môi trường & công cụ từ số 0](#2-chuẩn-bị-môi-trường--công-cụ-từ-số-0)
3. [Giai đoạn 1 — Khoá nền tảng ngôn từ của Yoga Đúng Biên Độ](#3-giai-đoạn-1--khoá-nền-tảng-ngôn-từ-của-yoga-đúng-biên-độ)
4. [Giai đoạn 2 — Dẫn hướng Gu & Khóa 2D Vector (brand-design-workflow-kit)](#4-giai-đoạn-2--dẫn-hướng-gu--khóa-2d-vector-brand-design-workflow-kit)
5. [Giai đoạn 3 — Sản xuất Bao bì, Kiểm định In & Bàn giao (design-os-brand — 15 bước)](#5-giai-đoạn-3--sản-xuất-bao-bì-kiểm-định-in--bàn-giao-design-os-brand--15-bước)
6. [Cách tự chỉnh sửa Phương án 01 hoặc Phương án 02 sẵn có](#6-cách-tự-chỉnh-sửa-phương-án-01-hoặc-phương-án-02-sẵn-có)
7. [Kỷ luật làm việc với AI (để không ra kết quả sáo rỗng hoặc sai luật)](#7-kỷ-luật-làm-việc-với-ai-để-không-ra-kết-quả-sáo-rỗng-hoặc-sai-luật)

---

## 1. Tổng quan kiến trúc 3 tầng

Bộ 2 phương án trong PR này không vẽ cảm tính mà đi qua **3 tầng ghép nối** rất rõ vai:

```text
Tầng 1: yoga-mantra (Gốc nội dung & ranh giới an toàn)
  ├── Khung thương hiệu, 7 thuật ngữ Q22, phân tầng PAR-Q+, từ cấm & kiểm PII/PDPL
  └── scripts/lint-copy.py + rules/banned-terms.yaml
        │
        ▼
Tầng 2: QuangLaam/brand-design-workflow-kit (Giám đốc Nghệ thuật & Khoá Gu 2D)
  ├── 5 Stage · 5 Hard Gate (Gate 1 → Gate 4)
  ├── Thu gom ảnh mẫu thật → phỏng vấn khoá gu → Peer Sheet → Kiểm mù
  └── Pure-<path> SVG + Gate 4 IoU >= 85% + Font tiếng Việt + Tokens W3C DTCG
        │
        ▼
Tầng 3: jangtrinh/design-os-brand + design-os-origami (Chế bản In & Đóng gói Bàn giao)
  ├── Một hồ sơ duy nhất: brand.json · 15 bước thực thi · 6 cổng duyệt của Owner
  ├── Khuôn bế theo mm (origami), kiểm nét mỏng/khe hở logo, profile mực máy in
  └── Kiểm định L1–L15 (Blender 3D dựng từ file in) → Tờ tổng quan, Sổ & Thư mục bàn giao
```

| Khi nào dùng công cụ nào? | Công cụ chính |
|---|---|
| Rà ngôn từ, tránh phóng đại / hứa hẹn y khoa, khóa ranh giới lớp tập | `yoga-mantra` (`lint-copy.py`, `.agents/brand-context.md`) |
| Từ con số 0 chưa có gu rõ ràng -> gom ảnh tham chiếu, tìm hướng logo & bộ chữ web/social | `brand-design-workflow-kit` (skill `brand-design`) |
| Ra bộ thẻ, quạt, sổ, hộp kéo, nhãn dệt, bản vẽ xưởng, PDF tách mực & ảnh Blender | `design-os-brand` + `design-os-origami` (skill `es-brand-identity`) |

---

## 2. Chuẩn bị môi trường & công cụ từ số 0

### 2.1. Cài đặt phần mềm nền (macOS dùng Homebrew)

```sh
# 1. Python 3.10+, librsvg (rsvg-convert), Poppler (pdftoppm)
brew install python librsvg poppler

# 2. (Tuỳ chọn, chỉ cần ở bước render ảnh 3D studio/)
brew install --cask blender
```

Kiểm tra nhanh trong Terminal:
- `python3 --version` (từ `3.10` trở lên)
- `rsvg-convert --version` (chuyển SVG sang PNG sắc nét ở bước 4–5 và bước kiểm màu)
- `pdftoppm -v` (so sánh từng điểm ảnh giữa PDF xuất cho xưởng với SVG gốc ở bước L2)
- Nếu dùng Node cho bước xuất CSS web ở bước 13: kiểm tra `node --version`

### 2.2. Tải 4 repo cần dùng về cùng một thư mục làm việc (1 repo nội dung + 3 repo công cụ)

```sh
mkdir -p ~/Products && cd ~/Products

# Repo nội dung của Yến (chứa copy rules & banned-terms)
git clone https://github.com/nguyenthiyen2692-bit/yoga-mantra.git

# Bộ workflow Stage 1-5 + SVG thuần path + Google Fonts tiếng Việt
git clone https://github.com/QuangLaam/brand-design-workflow-kit.git

# Bộ công cụ đóng gói in ấn + kiểm định màu mực + Blender studio
git clone https://github.com/jangtrinh/design-os-brand.git
git clone https://github.com/jangtrinh/design-os-origami.git
```

### 2.3. Tạo môi trường ảo & kiểm tra sức khỏe công cụ

```sh
# Cho design-os-brand & design-os-origami
cd ~/Products/design-os-brand
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -e ../design-os-origami

# Kiểm tra các lệnh cốt lõi
design-os-brand --help
design-os-brand profiles    # Xem hồ sơ màu ICC máy in đang có trên máy

# Kiểm tra rasterizer cho brand-design-workflow-kit
cd ~/Products/brand-design-workflow-kit
pip install pillow
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py doctor
```

> **Lưu ý về hồ sơ màu ICC (`DESIGN_OS_BRAND_PROFILES`):** Khi `design-os-brand profiles` báo thiếu profile máy in thực tế (ví dụ `EuroscaleUncoated.icc` cho giấy mỹ thuật không tráng phủ), tải bộ profile chuẩn ICC của xưởng/Adobe và trỏ biến môi trường:
> ```sh
> export DESIGN_OS_BRAND_PROFILES="$HOME/icc-profiles"
> ```
> Chưa có profile phù hợp thì phép kiểm `colour` chưa thể tính là đạt chuẩn in.

---

## 3. Giai đoạn 1 — Khoá nền tảng ngôn từ của Yoga Đúng Biên Độ

Trước khi đụng tới hình ảnh, mọi chữ đặt lên logo, thẻ tập hay mạng xã hội phải đi qua 4 tài liệu gốc trong repo `yoga-mantra`:

1. **[`.agents/brand-context.md`](../../../.agents/brand-context.md)**: Giữ đúng **7 thuật ngữ Q22** và phân tầng an toàn khớp PAR-Q+ (người tập văn phòng & người lớn tuổi cứng khớp).
2. **[`docs/BRAND-BUILDING-PLAYBOOK.md`](../../../docs/BRAND-BUILDING-PLAYBOOK.md)**: Định vị tiếng nói thực tế, bình tĩnh — *không tô vẽ cảm tính, không hứa hẹn kết quả theo số ngày/số buổi*.
3. **[`rules/banned-terms.yaml`](../../../rules/banned-terms.yaml)**: Danh sách cụm từ cấm, số cấp cứu sai quốc gia, viết tắt/lỗi gõ và đường dẫn nội bộ nhạy cảm.
4. **`scripts/lint-copy.py`**: Chạy tự động trước mọi lần chốt nội dung:
   ```sh
   cd ~/Products/yoga-mantra
   python3 -m unittest scripts/test_lint_copy.py -v
   python3 scripts/lint-copy.py .
   ```
   Phải thấy `AGENT_OK` với `"violations": 0`.

---

## 4. Giai đoạn 2 — Dẫn hướng Gu & Khóa 2D Vector (`brand-design-workflow-kit`)

Nguyên tắc tối thượng của kit này là **`Exemplary Taste Parity Before Production`**: không đưa một mẫu logo nào đi sản xuất chỉ vì nó qua hết test kỹ thuật nếu đặt cạnh ảnh chuẩn `5★` nó vẫn trông như hình cắt dán đại trà.

### Bước A — Khởi tạo dự án & thu gom ảnh tham chiếu (Stage 1 · 🛑 Gate 1)

```sh
cd ~/Products/brand-design-workflow-kit
python3 scripts/new_project.py yoga-bien-do --name "Yoga Đúng Biên Độ"
```

Chép toàn bộ ảnh Yến thật sự thích và ghét vào `./projects/yoga-bien-do/references/raw/` (hoặc nạp từ Eagle nếu dùng Eagle: `ingest_refs.py projects/yoga-bien-do --from-eagle "<duong-dan.library>"`), rồi chạy:

```sh
python3 .agents/skills/brand-design/scripts/ingest_refs.py projects/yoga-bien-do
# Sau khi phân loại xong index.json:
python3 .agents/skills/brand-design/scripts/build_moodboard.py projects/yoga-bien-do/references/index.json
```

Mở `./projects/yoga-bien-do/references/north_star_digest.md` (dưới 150 dòng) và trả lời **Phỏng vấn Khoá Gu Gate 1** để chốt thành văn bản trong `BRIEF.md`:
- **Cấu trúc mark (`Mark Architecture`):** `wordmark_led` (chữ dẫn chính), `combination` (biểu tượng + chữ độc lập như Phương án 01 & 02), hay `integrated` (lồng chữ thành biểu tượng).
- **Ảnh neo (`Hero Taste Anchors`):** Nói rõ thích *đúng điểm nhìn thấy được nào* (ví dụ: *đầu cọ mực xước khô trên giấy dó*, *triện son nhỏ nằm lệch góc dưới*), tuyệt đối tránh chữ mơ hồ như "hiện đại, tinh tế, sang".
- **Điều từ chối (`Personal Anti-Taste`):** Ví dụ: không hoa sen, không dáng người bẻ cong lưng, không mặt trời/luân xa.

🛑 **Dừng ở Gate 1:** AI chỉ đi tiếp khi Yến xác nhận rõ hướng gu ở `BRIEF.md`.

### Bước B — Khóa Bề Mặt Thực & Ngưỡng In (Stage 2 · 🛑 Gate 2)

```sh
python3 scripts/gate_check.py projects/yoga-bien-do --stage 2
```

Liệt kê đủ 2 nhóm bề mặt trong `BRIEF.md`:
- **Vật lý (`Physical`):** Quạt / đĩa xoay / sổ gấp / hộp dấu / đai gạch gỗ bần / nhãn dệt (`>= 1,2 mm` khoảng hở an toàn hoặc theo chuẩn máy in cụ thể).
- **Số (`Digital`):** Ảnh đại diện tròn `40×40 px` (Facebook/Zalo), ảnh bìa, thẻ bài đăng `4:5`, khung lớp học online.
- **Chế độ chữ & ngôn ngữ:** Khai báo `Target Languages: vietnamese` để mọi phép kiểm font sau này bắt buộc check dấu tiếng Việt.

🛑 **Dừng ở Gate 2** chờ duyệt thông số bề mặt.

### Bước C — Phác thảo 2D, Kiểm ngang hàng & Kiểm mù (Stage 3A · 🛑 Gate 3A)

```sh
python3 scripts/gate_check.py projects/yoga-bien-do --stage 3a
```

1. Tách riêng **Track S** (vẽ biểu tượng 0% chữ) và **Track W** (chữ 0% icon thừa) nếu là `combination`.
2. Nếu dùng ảnh mẫu dẫn hướng cho công cụ sinh ảnh, dùng `stage_clean_refs.py` để giữ đúng `<= 3` ảnh cùng một làn phong cách (`--verify-batch`), tuyệt đối không trộn 2 gu đối lập vào cùng 1 lượt vẽ.
3. Tạo **tờ kiểm ngang hàng** đặt phương án của mình đứng ngay cạnh ảnh chuẩn `5★` và phiên bản 1 màu thu nhỏ `40 px`:
   ```sh
   python3 .agents/skills/brand-design/scripts/build_peer_sheet.py \
     --refs projects/yoga-bien-do/concepts/_staged_refs/hero1.png \
     --drafts draft1.png draft2.png draft3.png \
     --labels "Ý 1" "Ý 2" "Ý 3" \
     --micro-mode avatar40 \
     --out projects/yoga-bien-do/concepts/_peer_taste_sheet.png
   ```
4. **Kiểm mù độc lập (chạy bằng model `PRO`):** Cho 2 người xem hoàn toàn không biết tên thương hiệu xem bản 1 màu đen `#1c232b` ở **5 hướng** (thẳng, lật ngang, lộn ngược, xoay 90°, thu nhỏ 40 px). **Hễ có 1 người nhìn ra vật thô tục, chữ xấu hoặc dấu hiệu cấm -> bỏ hẳn ý đó, không cố sửa tỉ lệ hay đổi màu.**

🛑 **Dừng ở Gate 3A:** Cắt bản 2D được chọn lưu vào `projects/yoga-bien-do/concepts/_locked_3a/`.

### Bước D — Kiểm Font Tiếng Việt & Bảng Ứng Dụng 16:9 (Stage 3B · 🛑 Gate 3B)

```sh
python3 scripts/gate_check.py projects/yoga-bien-do --stage 3b

# Bắt buộc chạy kiểm định font TRƯỚC khi chốt chữ trên bảng ứng dụng:
python3 .agents/skills/brand-design/scripts/verify_google_fonts.py \
  --brief projects/yoga-bien-do/BRIEF.md \
  --font "Newsreader:600" \
  --font "IBM Plex Mono:500" \
  --font "Be Vietnam Pro:500"
```

Chỉ giữ các font trả exit code `0`, có tập con `vietnamese` và là font tĩnh `.ttf` (`ttf_glyf`, không lấy variable font gây lỗi xuất đường in).  
Sau đó dựng board 16:9 và dùng `stage_clean_refs.py --compose-3b-panel ...` để phần panel mẫu 2D bên trái bám chính xác tuyệt đối với `_locked_3a/`.

🛑 **Dừng ở Gate 3B** chờ chọn bảng ứng dụng & cặp chữ cuối.

### Bước E — Chuyển thành SVG Thuần `<path>`, Đo IoU >= 85% & Đóng gói (Stage 4 & Stage 5 · 🛑 Gate 4)

```sh
# Stage 4: dựng duy nhất 1 file master từ path thuần (font chữ xuất thành outline, không live text)
python3 scripts/gate_check.py projects/yoga-bien-do --stage 4

# Chuyển font sang SVG path (nếu dùng ttf_derived; bỏ --standalone-svg nếu chỉ muốn lấy thẻ <g> ra stdout):
python3 .agents/skills/brand-design/scripts/font_to_svg_path.py \
  --family "Newsreader" --weight 600 --text "Yoga Đúng Biên Độ" --size 120 \
  --standalone-svg wordmark.svg

# Trace nét hữu cơ / vẽ tay thành path mượt (nếu là nét bút / triện):
python3 .agents/skills/brand-design/scripts/trace_organic_svg.py \
  --input projects/yoga-bien-do/concepts/_locked_3a/locked_symbol.png --out symbol.svg

# Ghép master & kiểm khớp hình ảnh gốc >= 85% IoU (--min-iou 85 để script tự fail nếu tụt ngưỡng):
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py gate4-diff \
  --concept projects/yoga-bien-do/concepts/board_chon.png \
  --master-svg projects/yoga-bien-do/deliverables/logo-svg/_00_master_lockup.svg \
  --min-iou 85 \
  --out projects/yoga-bien-do/concepts/_gate4_concept_vs_master.png
```

🛑 **Dừng ở Gate 4** kiểm tra `_gate4_concept_vs_master.png` đạt độ trùng khớp **Overlay IoU >= 85%** rồi mới mở Stage 5:

```sh
python3 scripts/gate_check.py projects/yoga-bien-do --stage 5

# Kiểm toàn bộ biến thể SVG & độ tương phản mù màu CVD (đường dẫn thư mục là tham số vị trí đầu tiên):
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py audit \
  projects/yoga-bien-do/deliverables/logo-svg \
  --style organic --check-cmyk --strict-warn
python3 .agents/skills/brand-design/scripts/verify_svg_suite.py render-proof \
  projects/yoga-bien-do/deliverables/logo-svg \
  --cvd-strip --out projects/yoga-bien-do/deliverables/logo-svg/_preview_all_variants.png

# Đóng gói font tĩnh + WOFF2 + giấy phép OFL + file tokens cho web:
python3 .agents/skills/brand-design/scripts/package_google_fonts.py \
  --brand yoga-bien-do \
  --brief projects/yoga-bien-do/BRIEF.md \
  --out projects/yoga-bien-do/deliverables/fonts \
  --font "display=Newsreader:600" --font "label=IBM Plex Mono:500" --font "text=Be Vietnam Pro:500" --zip

# export_brand_tokens.py tự tạo thư mục tokens/ và file DESIGN.md bên trong --out (không thêm /tokens ở cuối --out):
python3 .agents/skills/brand-design/scripts/export_brand_tokens.py \
  --brand "Yoga Đúng Biên Độ" \
  --brief projects/yoga-bien-do/BRIEF.md \
  --svg-dir projects/yoga-bien-do/deliverables/logo-svg \
  --out projects/yoga-bien-do/deliverables
```

> **Ví dụ chạy thật đã commit sẵn trong PR này:** Yến có thể mở thư mục [`workflow-kit-2d-process/`](./workflow-kit-2d-process/BRIEF.md) để xem trọn bộ sản phẩm thực tế của quy trình Stage 1 → Stage 5 (bao gồm [`BRIEF.md`](./workflow-kit-2d-process/BRIEF.md), các vòng phác thảo & bảng kiểm `concepts/`, bộ SVG thành phẩm `deliverables/logo-svg/`, tokens `deliverables/tokens/` và gói font `deliverables/fonts/`).

---

## 5. Giai đoạn 3 — Sản xuất Bao bì, Kiểm định In & Bàn giao (`design-os-brand` — 15 bước)

Khi đã có logo vector & bảng màu ban đầu từ Giai đoạn 2 (hoặc khởi chạy thẳng quy trình 15 bước từ `design-os-brand/docs/quy-trinh-a-z.md`), mọi thông số sẽ gom về **một hồ sơ duy nhất là `brand.json`** và tuân thủ đúng 15 bước sau. Yến có thể copy nguyên khối lệnh trong khung gửi cho AI ở từng bước.

### Lệnh gọi chạy trọn 15 bước bằng 1 câu (nếu giao cho AI có cài `es-brand-identity`)

```text
Dùng es-brand-identity, đi theo workflow.md từ bước 1. Xong mỗi bước thì cho tôi xem kết quả và nói bước kế là gì. Dừng ở sáu chỗ cần tôi duyệt.
```

Hoặc đi từng bước có kiểm soát như bảng dưới:

| Bước | Tên bước | Việc máy làm / Lệnh CLI (`design-os-brand`) | Kết quả & Cửa duyệt |
|---|---|---|---|
| **1** | **Cài đặt** | Kiểm cài đặt `design-os-brand`, `design-os-origami`, `design-os-brand profiles` & chạy thử ví dụ (`validate`). | Máy đủ `rsvg-convert`, `pdftoppm`, ICC profile, Blender. |
| **2** | **Mở hồ sơ** | `design-os-brand -C BRAND init --name "..." --language vi --category ... --offer "..." --owner "..."`<br>Ghi các dữ kiện thật vào `foundation`, điều chưa biết ghi vào `unknown`. Chạy `design-os-brand -C BRAND status`. | `brand.json` · **🛑 Cổng 1: `foundation`** |
| **3** | **Kệ hàng & cái tên** | Giao 2 luồng tìm hiểu độc lập: (a) 10 món đứng cạnh cùng ngành hàng + đường dẫn; (b) soát tên theo 3 miền, bỏ dấu & sai 1 dấu. | Ghi chú trong `refs/`. *Tên Yoga Đúng Biên Độ luôn giữ đủ dấu.* |
| **4** | **Gu** | Lưu ảnh mẫu thật vào `refs/`, ghi `taste` (`heroes` chỉ vào điểm nhìn thấy được, `lane`, `vetoes`) + `refs/taste.md`. | `taste` trong `brand.json` · **🛑 Cổng 2: `taste`** |
| **5** | **Logo trên bề mặt thật** | Khai báo `surfaces` (`id`, `object`, `material`, `process`, `mark_width_mm`). Chạy `look --idea ... --out ...` để kiểm mù L6/L7 (`PRO`). Ghi `mark` rồi chạy `design-os-brand -C BRAND mark`. | `mark/*.svg`, `checks/mark.svg` đạt khe in thật · **🛑 Cổng 3: `mark`** |
| **6** | **Màu & chữ** | Điền `colours` (mực spot + CMYK), `pairs`, `type` (font OFL tĩnh vẽ đủ `ẫ ữ ợ Ằ`) và `press`. Chạy `design-os-brand -C BRAND colour`, `type`, `look --out FOLDER`. | `colours-look.png`, giấy phép OFL đầy đủ · **🛑 Cổng 4: `system`** |
| **7** | **Dạng bao bì** | Nghiên cứu cấu trúc mở — đóng — giữ lại của ít nhất 3 dạng khác nhau (cấm hộp chữ nhật dải màu phẳng). Chạy `compose` & `look` xuất `packs-look.png` đặt 3 dạng đã gấp cạnh nhau. | Hình 3 dạng bao bì cùng tỷ lệ, chọn hướng chế tác. |
| **8** | **Khuôn bế & bản vẽ** | Chạy `design-os-brand -C BRAND box` (hoặc loại `drawn` với `poses`), viết `layout.json` (tọa độ mm), chạy `compose` và `check` kiểm tràn lề, đường cấn, vùng dán, chữ nhỏ nhất. | `dieline.svg`, `layout.json`, `artwork.svg` không lỗi `artwork`. |
| **9** | **Nhãn & câu chữ** | Viết copy theo cách nói tự nhiên; số lượng/địa chỉ chưa có để ô trống `[ĐỊA CHỈ]`; chạy `scripts/lint-copy.py` (cho file `*.md`) & `check_words.py` (cho chữ trên SVG/bản vẽ — nhớ đồng bộ danh sách từ cấm từ `rules/banned-terms.yaml`). | `other_amounts` khớp, không còn `label-missing`, sạch từ cấm trên cả file `.md` lẫn artwork `.svg`. |
| **10** | **Phiếu thử & duyệt** | `design-os-brand -C BRAND proof`, `status`. Chờ Yến đọc 3 con số sát giới hạn nhất rồi tự xác nhận từng cổng bằng `design-os-brand -C BRAND approve <cong> --who "Nguyễn Thị Yến" --words "..."`. | `proof/*.svg` · **🛑 Cổng 5: `packaging`** |
| **11** | **Ảnh 3D & người lạ L15** | Từ thư mục `design-os-brand/` (cần macOS Apple Silicon / Metal, hoặc nói AI dựng giúp theo `SCENE.json`):<br>`python studio/export.py BRAND SCENE.json OUT`<br>`blender -b --factory-startup --python-exit-code 1 --python studio/stage.py -- OUT/ready.json stage/anh.jpg 192`<br>Làm mờ toàn bộ chữ, hỏi 4 người lạ (`PRO`) món hàng là gì — dưới 3/4 đoán đúng hoặc nhầm thành thuốc/xà phòng/mồi thú thì sửa vật liệu/bố cục rồi dựng lại. | `stage/*.jpg` (đồng nhất 1 mặt bàn, ánh sáng ban ngày) + nhật ký L15 (`strangers-report.md`). |
| **12** | **File cho xưởng in** | `design-os-brand -C BRAND print --draft` & `design-os-brand -C BRAND look --out FOLDER` kiểm L1–L5 (sai số Poppler vs librsvg `<= 0,1 mm²`, 0 live fonts, đúng tên mực spot). Chỉ bỏ `--draft` sau khi Owner đã chốt duyệt. | `print/*-draft.pdf` (PDF chính thức chỉ chạy sau khi ký cổng `packaging`). |
| **13** | **Màn hình & Web Token** | Tạo bộ `screen/` (`avatar`, `cover`, `live-frame`, `post-1..3`) từ cùng file vector/token với bao bì. Chạy `design-os-brand -C BRAND tokens` (cần Node nếu biên dịch CSS: `npx ease-design tokens compile BRAND/tokens/brand.tokens.json --target css`). | `screen/*.{svg,png}`, `tokens/brand.tokens.json`. |
| **14** | **Tờ tổng quan, Sổ & Bàn giao** | Cấu hình `BRAND/board/board.json`, chạy:<br>`python studio/board.py BRAND` (tự ghi ra `BRAND/board/board.jpg` nếu không dùng ảnh hero `.png` riêng)<br>`python studio/book.py BRAND /tmp/so-thuong-hieu.pdf`<br>`python studio/pack.py BRAND /tmp/goi-ban-giao` (thêm arg thứ 3 chỉ khi có thư mục ảnh render `.png` đầy đủ)<br>Cuối cùng chạy `design-os-brand -C BRAND validate`. | `board/board.jpg`, sổ PDF, gói bàn giao kèm `DOC-TRUOC.md` liệt kê rõ việc chưa test & cổng chờ · **🛑 Cổng 6: `release`** |
| **15** | **Sửa về sau** | **Chỉ sửa file nguồn (`brand.json`, `layout.json`, `source/*.py`), tuyệt đối không sửa tay lên ảnh/PDF kết quả.** Chạy `status` xem cổng nào mở lại, rồi chạy `design-os-brand -C BRAND rebuild && design-os-brand -C BRAND validate`. | Toàn bộ proof, bản in, board dựng lại đồng bộ, không còn file lệch đời. |

---

## 6. Cách tự chỉnh sửa Phương án 01 hoặc Phương án 02 sẵn có

Nếu Yến đã chọn một trong hai phương án và muốn tự đổi chữ, điền liên hệ lớp học hay sửa chi tiết nhỏ:

1. **Sao chép ra thư mục làm việc riêng** (để giữ nguyên bản gốc trên Git để đối chiếu):
   ```sh
   mkdir -p ~/Products/yoga-brand-final
   cp -R ~/Products/yoga-mantra/docs/drafts/brand-options-261224/option-2-muc-hoi-tho/* ~/Products/yoga-brand-final/
   ```
2. **Sửa đúng ở nguồn:**
   - **Nếu sửa chữ trên các món Phương án 02:** mở các file trong `source/` (`wheel.py`, `hop_dau.py`, `so_dau.py`, `phieu_tu_soi.py`, `gach_ke.py`, `khan_gap.py`, `tag.py`, `screens.py`) và sửa nội dung tiếng Việt (ví dụ sửa dòng chữ trên `source/wheel.py` dòng 52 sang `"KHÔNG GÒ ÉP"`, đồng thời bổ sung các từ cấm của `rules/banned-terms.yaml` vào `source/check_words.py` vì `scripts/lint-copy.py` chỉ quét `.md`, không quét `.svg`/`.py`).
   - **Nếu sửa chữ trên các món Phương án 01:** mở các file tương ứng trong `source/` (`paper_fan.py`, `tho_cham.py`, `the_keo.py`, `the_xoe.py`, `thu.py`, `day.py`, `goi.py`, `kep.py`, `tag.py`, `screens.py`).
   - **Nếu sửa thông tin thương hiệu / màu / font / quy tắc:** sửa trong `brand.json` và `board/board.json`.
3. **Dựng lại & chạy toàn bộ bộ kiểm (không sửa tay SVG/PDF):**
   ```sh
   cd ~/Products/yoga-brand-final
   export DESIGN_OS_BRAND=~/Products/design-os-brand
   export PY="$DESIGN_OS_BRAND/.venv/bin/python"
   export PYTHONPATH="$DESIGN_OS_BRAND/src:$PYTHONPATH"

   # Với Phương án 02 (dựng lại toàn bộ vector + screens):
   "$PY" source/build_all.py

   # Với Phương án 01 (không có build_all.py — chạy các file source đã sửa, ví dụ:):
   # "$PY" source/paper_fan.py && "$PY" source/screens.py

   # Chạy chuỗi kiểm định công cụ + kiểm từ cấm cục bộ:
   sh source/check_all.sh
   ```
4. **Dựng lại ảnh Blender & Gói bàn giao (nếu đổi chữ/hình in lên sản phẩm 3D):**
   ```sh
   cd ~/Products/design-os-brand
   source .venv/bin/activate
   # board.py luôn ghi ra BRAND/board/board.jpg (arg 2 nếu truyền phải là ảnh render .png lớn)
   python studio/board.py ~/Products/yoga-brand-final
   python studio/book.py  ~/Products/yoga-brand-final /tmp/so-thuong-hieu.pdf
   # Bỏ qua arg 3 vì thư mục stage/ đang lưu .jpg (pack.py chỉ tìm .png khi truyền arg 3)
   python studio/pack.py  ~/Products/yoga-brand-final /tmp/goi-ban-giao
   ```
   *(Lưu ý `.gitignore`: kho Git mặc định vẫn chặn toàn bộ `*.pdf` để bảo vệ PDPL, chỉ mở ngoại lệ riêng cho tài sản nhận diện thương hiệu không chứa PII ở `!docs/drafts/brand-options-261224/**/*.pdf`. Mọi file PDF/dữ liệu cá nhân học viên hay hồ sơ cơ thể vẫn tuyệt đối giữ ngoài Git theo `DATA-PRIVACY-AND-COMPLIANCE.md`.)*
5. **Chạy linter của `yoga-mantra` trước khi commit mọi file `.md` mới:**
   ```sh
   cd ~/Products/yoga-mantra
   python3 -m unittest scripts/test_lint_copy.py -v
   python3 scripts/lint-copy.py .
   ```

---

## 7. Kỷ luật làm việc với AI (để không ra kết quả sáo rỗng hoặc sai luật)

Khi Yến dùng AI (Claude / Antigravity / Cursor) để chạy tiếp từ bộ này hoặc mở thương hiệu mới, giữ đúng **6 nguyên tắc** sau:

1. **Tách vai Model theo nhiệm vụ:** Giao việc đánh giá, phản biện mù (`L6`, `L7`, `L15`), hoặc rà soát/audit cho model **`PRO`**; không dùng model nhẹ đánh giá gu thẩm mỹ hay độ nhạy cảm văn hóa.
2. **Không bao giờ tự viết chữ `APPROVED` thay Owner:** AI chỉ tổng hợp số đo và phiếu kiểm định; Yến tự xác nhận từng cổng bằng lời của Yến (`foundation`, `taste`, `mark`, `system`, `packaging`, `release`).
3. **Không bịa dữ kiện chưa có:** Số điện thoại, địa chỉ cơ sở, số công bố, giá tiền hoặc định mức chưa chốt phải hiện nguyên dạng ô trống có tên như `[ĐỊA CHỈ]`, `[LIÊN HỆ]`.
4. **Hễ lỗi thô tục / hiểu nhầm ở kiểm mù thì bỏ hẳn ý:** Đừng cố sửa màu hoặc nới nhẹ kích thước nếu hình 1 màu đã bị người lạ đọc ra vật phản cảm hoặc tên không dấu bị đọc lái thành nghĩa xấu.
5. **Ảnh 3D luôn phải ghi chú rõ là ảnh dựng từ file in:** Chỉ công bố ảnh thật sau khi đã có mẫu test 1/1 in, bế, may, dệt thực tế ở xưởng.
6. **Không sửa trực tiếp file kết quả:** Mọi thay đổi phải quay lại `brand.json`, `layout.json` hoặc `source/*.py` rồi chạy `rebuild` — nếu bỏ qua bước này, tờ duyệt và PDF in sẽ lệch nhau ngay lập tức.
