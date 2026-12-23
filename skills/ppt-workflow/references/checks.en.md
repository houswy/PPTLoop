# Checking the final presentation

[简体中文](checks.md) · [Planning and review](workflow.en.md)

Choose checks that reflect the brief. A linear presentation can have no links, and a slide can have no pictures. A clean structural report still needs a visual and factual review.

## Inspect the actual exports

1. Scan thumbnails for sequence and repetition. Enlarge every slide and compare it with the approved outline. Check crops, labels, contrast, font substitutions, line breaks and the smallest essential detail.
2. Verify source versions, units, denominators, rounding and category order. Inspect both the displayed chart and the embedded data. Preserve required editability.
3. For revisions, inspect untouched pages and manual edits. For translations, check images, notes, layouts, tooltips and embedded files. Mark illustrative translations and generated media.
4. Check the destination and clickable area of each relevant link. Play animations and media in the target environment when permitted. Static output alone cannot confirm playback.
5. Recheck adjacent pages and affected data after every substantive change. Document any unverified conditions.

## Run the checker

Use Python 3.9 or later. Run these examples from the installed skill directory. The basic checks use only the standard library. Replace the filenames and page numbers with the actual requirements.

```bash
python3 -B scripts/check_pptx.py deck.pptx --lang en --details
python3 -B scripts/check_pptx.py new.pptx --compare old.pptx --same-table-text --lang en
python3 -B scripts/check_pptx.py deck.pptx --toc 2 --sections 3 6 9 13 --lang en
python3 -B scripts/check_pptx.py deck.pptx --backup-pages 15 16 --lang en
python3 -B scripts/check_pptx.py deck.pptx --require-image 3 --require-image 8:2 --decode-images --lang en
python3 -B scripts/check_pptx.py deck.pptx --pdf slides.pdf --strict-pdf-links --lang en
```

Use `--lang en` for English reports or `--lang zh` for Chinese (default). The separate `--english` check scans supported fields for remaining Chinese characters. It cannot assess language quality, inspect text inside images or check all inherited content.

| Check | What it tells you |
|---|---|
| Slide list | Resolves presentation order and checks relationship types, targets and slide XML roots. Listed hidden slides and custom filenames count. Extra numbered files appear in `unlisted_slide_parts`. |
| Charts | Checks cached numbers against simple single-column references in embedded XLSX files. Check other formulas, recalculation, missing cache points, and external sources separately. |
| `--pages N`, `--no-notes` | Check an explicit total or require empty speaker notes. Page numbers are one-based and include the cover. |
| `--compare original.pptx` | Compare decks in the same order. Reports table dimensions and cell numbers, embedded image fingerprints and crop changes, per-object slide targets, and chart series values. Use `--same-table-text` for strict cell text comparison. |
| `--details` | Include slide part paths, hidden status, chart values, image fingerprints and link maps. Image references may include fallback previews. |

Recompression, renumbered shape IDs and approved changes can produce differences. Compare reports in the same language. The checker does not fetch external images.

### Optional navigation rules

- `--check-navigation` flags a slide whose only explicit jumps point to itself. A self-link accompanied by a real jump is allowed. The inventory retains self-links for fidelity.
- `--toc N --sections A B` requires a direct link from N to each listed section and a path back. It cannot verify that a button label describes the right destination.
- `--backup-pages A B` requires that each backup slide can be reached from, and can return to, the remaining slides. Indirect paths are allowed. A cycle confined to the backup set fails.
- `--nav-from N` checks that every slide is reachable from page N via links alone. Reserve this for interactive decks.

These checks follow explicit internal click destinations. They ignore self-links during path traversal. Keyboard advancement, external URLs and relative next/previous actions do not count as explicit routes.

### Pictures and PDF links

Empty embedded images and missing references are reported. The checker inspects PNG chunk integrity, basic JPEG, GIF and WebP structure and SVG root elements. Other formats receive basic reference and empty-file checks. With Pillow, `--decode-images` loads all frames of common PNG, JPEG, GIF, WebP, BMP and TIFF images. Use `--require-image PAGE[:MIN]` for a known visual requirement. A missing count means one. Repeat this flag as needed. Pictures are counted once per embedded picture object. Fallback previews, background fills, linked files and video posters do not satisfy this minimum. The tool cannot identify the intended subject.

Install `pypdf` for `--pdf`. In addition to comparing destinations, the checker pairs unrotated whole-shape hit areas by position. It follows unambiguous layout and master placeholders. Review `matched_pdf_boxes`, `unmatched_pdf_boxes` and `unmatched_pdf_pages`. Rotations, nested groups, text runs and ambiguous areas can require manual inspection. Unmatched areas generate a warning by default. `--strict-pdf-links` treats them as issues.

### Results

The checker prints JSON. Exit 0 means the selected checks found no issues. Review any warnings. Exit 1 means findings or differences. Exit 2 means a command-line, input or dependency problem prevented completion. Invalid command-line arguments use standard error.

## Optional macOS WPS preview

For a trusted local file with WPS and `wpscli` installed, use a new output directory.

```bash
python3 -B scripts/render_wps.py deck.pptx preview-01 --lang en
```

The script runs structural checks, then asks the CLI to export a temporary copy. It stops on structural issues, an unexpected image count or an invalid PNG signature. Inspect the resulting images manually. If WPS is unavailable, state which renderer you used instead.

## Maintenance

Run `python3 -B scripts/test_checks.py` for the in-memory tests. The repository’s [contribution guide](https://github.com/houswy/PPTLoop/blob/main/CONTRIBUTING.md) covers full-file tests. When changing the workflow, also try two different communication goals and record what failed, what changed and what was retested.
