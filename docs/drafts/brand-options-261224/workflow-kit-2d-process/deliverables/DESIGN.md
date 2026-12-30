---
name: "Yoga Đúng Biên Độ"
description: "Hướng dẫn vận động chậm đúng biên độ, hơi thở hạ nhiệt (**Thở Để Hạ Nhiệt**) và công thái học đời thường (**Chỉnh Từ Đời Thường**) có sàng lọc an toàn vận động PAR-Q+ 3 tầng & 12 nhóm 115. Gói đang triển khai: **Gói B — Lớp live nhỏ 6–10 người bật camera**; **Gói A — Tự học Async** là giai đoạn 2."
version: "alpha"

colors:
  brand:
    primary: "#1c232b"
    accent: "#c8523b"
    accent-aa: "#a2341f"
    accent-dark-ui: "#e36f58"
  neutral:
    bg: "#fbf8f2"
    bg-dark: "#1c232b"
    fg: "#1c232b"
    fg-dark: "#fbf8f2"
    muted: "#656b70"
    border: "#9aa1a8"

typography:
  display:
    lg:
      fontFamily: '"Be Vietnam Pro", sans-serif'
      fontSize: "48px"
      fontWeight: 600
      lineHeight: "1.1"
      letterSpacing: "-0.02em"
  body:
    md:
      fontFamily: '"Be Vietnam Pro", sans-serif'
      fontSize: "16px"
      fontWeight: 400
      lineHeight: "1.55"
  editorial:
    md:
      fontFamily: '"Newsreader", Georgia, serif'
      fontSize: "18px"
      fontWeight: 400
      lineHeight: "1.65"
  mono:
    sm:
      fontFamily: '"IBM Plex Mono", monospace'
      fontSize: "14px"
      fontWeight: 400
      lineHeight: "1.5"

rounded:
  sm: "4px"
  md: "10px"
  lg: "18px"
  full: "9999px"

spacing:
  "0": "0px"
  "1": "4px"
  "2": "8px"
  "4": "16px"
  "8": "32px"
  "16": "64px"

components:
  button-primary:
    backgroundColor: "{colors.brand.primary}"
    textColor: "{colors.neutral.fg-dark}"
    typography: "{typography.body.md}"
    rounded: "{rounded.md}"
    padding: "{spacing.2} {spacing.4}"
  button-accent:
    backgroundColor: "{colors.brand.accent-aa}"
    textColor: "{colors.neutral.fg-dark}"
    typography: "{typography.body.md}"
    rounded: "{rounded.md}"
    padding: "{spacing.2} {spacing.4}"
  card:
    backgroundColor: "{colors.neutral.bg}"
    textColor: "{colors.neutral.fg}"
    rounded: "{rounded.lg}"
    padding: "{spacing.4}"
---

## Overview
Yoga Đúng Biên Độ (Hướng dẫn vận động chậm đúng biên độ, hơi thở hạ nhiệt (**Thở Để Hạ Nhiệt**) và công thái học đời thường (**Chỉnh Từ Đời Thường**) có sàng lọc an toàn vận động PAR-Q+ 3 tầng & 12 nhóm 115. Gói đang triển khai: **Gói B — Lớp live nhỏ 6–10 người bật camera**; **Gói A — Tự học Async** là giai đoạn 2.). Governing first principle: *Nét Mực Có Điểm Dừng · Dấu Đỏ Khẳng Định Bản Sắc* (Expressive handcrafted sumi breath with crisp print/micro-scale separation — never muddy watercolor blur or sterile flat clip-art).

## Colors
| Role | HEX | Approx. CMYK | Contrast (Light / Dark) | Print Gamut |
| :--- | :--- | :--- | :--- | :--- |
| `primary` | `#1c232b` | `C35 M19 Y0 K83` | `14.96:1` / `1.0:1` | Print-safe |
| `accent` | `#c8523b` | `C0 M59 Y70 K22` | `4.19:1` / `3.57:1` | Print-safe |
| `accent-aa` | `#a2341f` | `C0 M68 Y81 K36` | `6.5:1` / `2.3:1` | Print-safe |
| `accent-dark-ui` | `#e36f58` | `C0 M51 Y61 K11` | `2.97:1` / `5.04:1` | Print-safe |
| `surface-light` | `#fbf8f2` | `C0 M1 Y4 K2` | `1.0:1` / `14.96:1` | Print-safe |
| `surface-dark` | `#1c232b` | `C35 M19 Y0 K83` | `14.96:1` / `1.0:1` | Print-safe |
| `ink-on-light` | `#1c232b` | `C35 M19 Y0 K83` | `14.96:1` / `1.0:1` | Print-safe |
| `ink-on-dark` | `#fbf8f2` | `C0 M1 Y4 K2` | `1.0:1` / `14.96:1` | Print-safe |
| `muted` | `#656b70` | `C10 M4 Y0 K56` | `5.09:1` / `2.94:1` | Print-safe |
| `border` | `#9aa1a8` | `C8 M4 Y0 K34` | `2.46:1` / `6.07:1` | Print-safe |

## Typography
| Slot | Font Family | Size | Weight | Line Height |
| :--- | :--- | :--- | :--- | :--- |
| Display (`display.lg`) | `Be Vietnam Pro` | `48px` | `600` | `1.1` |
| Body (`body.md`) | `Be Vietnam Pro` | `16px` | `400` | `1.55` |
| Editorial (`editorial.md`) | `Newsreader` | `18px` | `400` | `1.65` |
| Mono / Cadence (`mono.sm`) | `IBM Plex Mono` | `14px` | `400` | `1.5` |

## Layout
Use a `4px` base spacing grid (`4, 8, 12, 16, 24, 32, 48, 64px`) with clearspace around logo marks equal to at least `0.25x` the symbol height (`>= 24mm` min print lockup width, `>= 12mm` / `40px` min standalone symbol/avatar).

## Elevation & Depth
Prefer flat tonal separation between `#fbf8f2` and `#1c232b` surfaces; keep drop shadows subtle and brand-neutral rather than heavy glow effects.

## Shapes
Radius preset: `soft` (`sm: 4px`, `md: 10px`, `lg: 18px`, `full: 9999px`). Keep nested rounded corners concentric (`outer = inner + padding`).

## Components
- `button-primary`: High-contrast brand primary fill (`{colors.brand.primary}`) paired with light ink (`{colors.neutral.fg-dark}`, `14.96:1 AAA`) and `10px` radius.
- `button-accent`: Accessible vermilion CTA fill (`{colors.brand.accent-aa}`, `#a2341f`) paired with `{colors.neutral.fg-dark}` (`> 6.5:1 AA`) — use `#a2341f` for small text/UI CTAs and reserve `#c8523b` for large display accents and the `YĐ` chop seal.
- `card`: Clean tonal container on `{colors.neutral.bg}` with `18px` radius and `16px` inner padding.

## Do's and Don'ts
- **Do:** Keep all logo masters in pure `<path>` SVG outlines, preserve the warm `#FBF8F2` carrier ground on `avatar_submark.svg`, and use `logo_mono_light.svg` (`96%` irradiation-scaled) on small dark surfaces.
- **Do:** Consume semantic tokens from `tokens/brand-tokens.json` or `tokens/tokens.css` rather than hardcoding hex values; use `#a2341f` (`accent-aa`) for text/UI buttons on light backgrounds.
- **Don't:** Use flat primitive geometric PowerPoint blobs, lotus/chakras/pretzel splits, dusty traditional calligraphy clutter, or muddy low-contrast greens/browns.
- **Don't:** Use `< 1.5pt` hairlines, watercolor alpha gradients or speckled spray dust that breaks `1-bit` printing, `3+` stacked motifs, or unverified Latin-only fonts lacking Vietnamese stacked diacritics (`ắ, ệ, ữ, Đ, Ộ`).
