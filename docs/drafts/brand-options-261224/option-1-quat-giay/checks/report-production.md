# Yoga set: production files and pictures

Nothing was made, printed, sewn, woven or shown to a maker. Every picture is built from the files.

| Piece | File a maker works from | Picture |
|---|---|---|
| Two fans and sleeves | `print/fan-*-draft.pdf`, `fan/`, `fan-slow/` | `stage/quat-hom-nay.jpg`, `stage/quat-tho-cham.jpg` |
| Letter, both sides | `print/letter*-draft.pdf`, `letter/` | `stage/thu.jpg` |
| Pull card and sleeve | `print/pull-*-draft.pdf`, `pull/` | `stage/the-keo.jpg` |
| Ten cards and cover | `print/cards-draft.pdf`, `cards/` | `stage/the-xoe.jpg` |
| Strap | `strap/strap-drawing.svg`, `strap-front.svg`, `strap-back.svg` | `stage/day.jpg` |
| Cushion | `goi/goi-drawing.svg`, `goi/cover.svg`, `goi/top.svg`, `goi/strip-a.svg` to `strip-c.svg`, `goi/loop.svg` | `stage/goi.jpg` |
| Woven tag, for strap and cushion | `tag/tag-drawing.svg`, `tag/woven-tag.svg` | on both |
| Peg | `peg/peg-drawing.svg`, `peg/peg-stamp.svg` | `stage/kep.jpg` |
| Size, beside a tea glass | none, the glass is not a product | `stage/kich-thuoc.jpg` |
| Close-up on the first page of the book | none | `stage/bia.jpg` |
| All together | `stage/family.json` | `stage/family.jpg` |

**Ready for a printer to quote and proof** (not for release): fans, sleeves, letter, pull card, cards. Tokens, artwork, proof, draft print and validate pass; validate still waits for the owner's approvals. The PDFs are drafts, not PDF/X. The letter's 12 holes and the deck's rivet holes are in the print files.

**Our own checks**, each catching a planted fault; `source/check_all.sh` runs them after the tool's: brush lines and gaps against the press (`check_strokes.py`), every word a reader meets, the drawings included (`check_words.py`), every seal in sight and clear of guards, folds and words (`check_seal.py`), the woven name, the cushion's wall strip against the panel seam, the pull card's ears against the sleeve mouth, the letter's two sides.

**No tool check covers** strap, cushion, tag or peg.

**The stroke.** On paper no line is under 0.24 mm and no gap under 0.56 mm. Hairs and gaps taper below that at their ends, for at most ten times the limit: the longest are about 1.3 mm for a line and 4.9 mm for a gap. The tool's press check passes; the ten times is our own tolerance, not a printer's, so a printer may lose the last bit of a point. On cloth the limits (0.4 and 0.8 mm on webbing, 0.8 and 1.2 mm on canvas) are our own guess.

**A maker must confirm**
- Paper: stock, thickness, scoring, colour. The second fan's pink is four inks; a 25 % screen of Yoga Son may be better.
- Bare backs: on the fan sleeves and the pull card's sleeve the tint stops exactly on a crease. That needs good register between print and die; a shift of half a millimetre will show.
- Fan: ribs, guards, rivet, gluing, fit in the sleeve.
- Sewer and weaver: material, thickness, shrinkage, colour fastness, ring size. Seam allowance, ring fold-back and tail are blanks on the drawings. The numbers count, not the size a drawing is printed at.
- Strap: it takes a person's weight. Strength, ring slip and wear of the print are untested.
- Woven tag: 82 x 19 mm finished, small letters 3.7 mm high, thinnest line 0.33 mm. The weaver says whether the loom holds that.
- Cushion: `cover.svg` is the pictured cut (300 x 220 mm panels, 40 mm corners, one 45 mm wall strip). In the picture model one filled layer stands 101 mm high, three under the loop 198 mm, and the loop is 896 mm once round. These three numbers are read from the model, not measured. The model lets each layer sink 48 mm into the domed one under it, strapped or not; a firm filling will stand higher and need a longer loop. Opening and filling are not designed. The stroke crosses three covers: it only meets if the sewer keeps the walls in line.
- Peg: wood, red finish, pale ink on red, smallest stamp stroke, spring, child safety. The jaws open 8.1 mm by calculation; the thickest thing they hold, a shut fan with its outer stick, is about 6.2 mm in the model. Neither was measured.

**Needs the owner's yes**
- Seals and names on paper and cloth print in ink; the stamp on the peg is pale. The peg is the only red thing. The red rule and the use text of the small logo and the seal in `brand.json` say so now.
- The name stands on bare paper, because the small logo needs 139 mm of width on a tint and only 60 mm on bare paper.
- The pull card's sleeve lost its thumb notches: they showed slices of the next line.
- The peg was redrawn so that its jaws can take a fan.
- Cushion: the stroke moved from the top to the walls and gets shorter with each layer taken away.
- Pull card sleeve has a tuck flap, never tried.
- "Kẹp Son" became "Kẹp Đỏ"; the colours are now "Đỏ son" and "Hồng nhạt". The two spot plates keep the names Yoga Muc and Yoga Son.
- Contact on backs (fan sleeves, pull sleeve, cards cover): **Lớp online**, **Fanpage facebook.com/yensac10**, inbox Fanpage — no personal phone (Owner Mức 2, 24/12/2026).

**Drafts for the teacher:** all wording. New in the last round: the title of the second post ("Để ý dáng trong việc hằng ngày"), the greeting "Chào bạn," and the packing line at the foot of the letter, the line under the strap, the words on the four drawings. New in the round before: the ten lines on the cards, the two lines on the cushion, the three post titles, the name of the live lesson, every line of the board and the book, and in `brand.json` the promise, the audience, the first proof, the reasons for the fan and the stroke, the use of the logo forms, two colour names and both rules.

**Guesses:** dieline numbers (fin 13, side flap 12, tuck 20, ear height, glue corners, 2/4/2 mm clearances); in the pictures, every thickness, bamboo, wood grain, rivet, cords, rings, cloth, the cushion's swelling, and how things rest.

**Known fault outside this set:** `source/habit_sheet.py` asks `screens.py` for functions that no longer exist, since before this round. `paper/` was not rebuilt.
