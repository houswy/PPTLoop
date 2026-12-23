# PPTLoop

**English** · [简体中文](README.zh-CN.md) · [Slide gallery](examples/assemblybench/README.md) · [PPTX checker](skills/ppt-workflow/scripts/check_pptx.py) · [Credits](ACKNOWLEDGMENTS.md) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

**An AI skill for creating, reviewing, and revising editable PowerPoint slides.** Give Codex a paper, report, or brief. PPTLoop guides it through a slide-by-slide outline, a first render, a critique, and a second look at the revised deck.

| Cover | Results |
|:---:|:---:|
| [![AssemblyBench cover with an exploded bearing assembly](docs/images/assemblybench-cover.png)](docs/images/assemblybench-cover.png) | [![PowerPoint chart comparing two assembly methods before and after simulation](docs/images/assemblybench-chart.png)](docs/images/assemblybench-chart.png) |

*Actual slides from a 14-slide [AssemblyBench research talk](examples/assemblybench/README.md). The cover illustration was AI-generated. The editable chart uses the [paper’s Table 2](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8). Click either image to enlarge.*

**v0.1.0** checks navigation paths, damaged images, slide counts and PDF link positions. [Get the skill bundle](https://github.com/houswy/PPTLoop/releases/tag/v0.1.0) or read the [checker guide](skills/ppt-workflow/references/checks.en.md).

## Get started

**To make a deck**, use Codex with a presentation tool that can create and render PPTX files. Paste this into Codex to install the skill.

```text
Use $skill-installer to install https://github.com/houswy/PPTLoop/tree/main/skills/ppt-workflow
```

Alternatively, copy the entire [ppt-workflow directory](skills/ppt-workflow/) to `$HOME/.agents/skills/ppt-workflow`. Preserve any customizations if you already have a skill with that name. If the skill does not appear, restart Codex. [Codex skill documentation](https://developers.openai.com/codex/skills/)

Attach your material and try this prompt. The repository is called **PPTLoop**. Invoke the installed skill as **`$ppt-workflow`**.

```text
Use $ppt-workflow to turn the attached paper into a 10-minute lab talk.
Show the failure case before the main result. Keep the chart editable.
Review the outline, render the slides, fix any issues, and deliver the PPTX.
```

**To check a deck you already have**, skip the skill installation and [run the Python scripts](#check-a-pptx-locally). They work without an AI account.

## What happens in the loop?

1. **Plan each slide.** Identify what the audience needs to learn or decide. Write the actual on-screen copy, locate the evidence, and choose a reading order.
2. **Try the hardest page first.** Test a dense chart, a complicated diagram, or an important screenshot with real content. The visual style follows the current brief. A previous template is reused only when requested.
3. **Review the rendered deck.** Check facts, narrative, interpretation, figures, layout, and legibility. A missing figure or wrong number calls for a fix regardless of the overall score.
4. **Revise and verify.** Correct the source, outline, or layout, render again, and compare the affected slides. The agent makes the edits. The Python tools report differences for review.

### A revision you can see

On the first export, the text touched the table borders. The revised slide adds cell padding and lighter rules. The fictional prices stay the same.

| First render | After review |
|:---:|:---:|
| [![Pricing table with text against thick grid lines](docs/images/pricing-before.png)](docs/images/pricing-before.png) | [![Same table with more padding and lighter rules](docs/images/pricing-after.png)](docs/images/pricing-after.png) |

## Other ways to use it

| Goal | Prompt |
|---|---|
| Outline only | `$ppt-workflow Plan a five-slide budget review. Give me the actual slide text and evidence for each page. Stop before building the deck.` |
| Review only | `$ppt-workflow Review the attached deck. Flag unsupported claims and hard-to-read slides by page number. Do not edit it.` |
| Revise or translate | `$ppt-workflow Translate this deck into English. Keep the layout, check figures and chart labels, and verify the navigation.` |

## Check a PPTX locally

Run from the repository root with Python 3.9 or later. The tests and basic checks use only the standard library. Replace the example filenames with your own.

```bash
git clone https://github.com/houswy/PPTLoop.git
cd PPTLoop
python3 -B skills/ppt-workflow/scripts/test_checks.py
python3 -B skills/ppt-workflow/scripts/check_pptx.py "deck.pptx" --details --lang en
python3 -B skills/ppt-workflow/scripts/check_pptx.py "revised.pptx" --compare "original.pptx" --lang en
```

| Option | What it checks |
|---|---|
| `--details` | Slide order, notes, tables, chart values, embedded image references, and internal links |
| `--compare original.pptx` | Numeric changes by table cell, image replacements or crops, swapped link targets, and changes to chart series. Both decks should have the same slide order. |
| `--same-table-text` | With `--compare`, compare table labels and text as well as numbers. Useful for layout-only edits. |
| `--pages 12`, `--no-notes`, `--english` | Optional checks for a page count, empty speaker notes, or remaining Chinese characters in supported text fields |
| `--pdf deck.pdf` | Page count and internal destinations, plus the positions of directly comparable link areas. Requires `pypdf`. |

The checker reads files locally and prints JSON. An empty `issues` list means the requested checks found no differences or errors. A nonzero exit code calls for review. An intentional image replacement can also trigger a difference. Check the original evidence, visual layout, and media playback separately.

The optional [WPS preview script](skills/ppt-workflow/scripts/render_wps.py) requires macOS and a WPS installation with `wpscli`. Web research, image generation, and PPTX creation depend on the tools available to the agent.

### Check an interactive deck

For a deck with contents on slide 2 and four section starts, verify that the contents links reach the expected sections and that each has a way back. Add the PDF option to check the locations of the corresponding clickable areas.

```bash
python3 -B skills/ppt-workflow/scripts/check_pptx.py deck.pptx --lang en --toc 2 --sections 3 6 9 13
python3 -B skills/ppt-workflow/scripts/check_pptx.py deck.pptx --lang en --pdf deck.pdf --strict-pdf-links
```

| Other checks | When to use them |
|---|---|
| `--backup-pages 15 16` | Verify paths between the main deck and backup slides. Links to the current page cannot supply a path. |
| `--check-navigation` · `--nav-from 1` | Flag self-only links, or check that every page is reachable from a starting page by links alone. Both are optional. |
| `--require-image 8:2` | Require at least two embedded pictures on page 8. Repeat for other pages. |
| `--decode-images` | Use Pillow to decode common raster formats, including individual animation frames. |
| `--lang en` | Request English output without changing which slides or languages are checked. |

An unmatched PDF link area produces a warning unless strict matching is requested. Exit codes are `0` for a completed check without findings, `1` for findings or differences, and `2` for invalid arguments, input or missing dependencies.

## Project files

- [English skill instructions](skills/ppt-workflow/SKILL.en.md) · [Skill entry point](skills/ppt-workflow/SKILL.md)
- [12-step workflow and review rubric](skills/ppt-workflow/references/workflow.en.md)
- [Validation guide and limitations](skills/ppt-workflow/references/checks.en.md)
- [AssemblyBench example and sources](examples/assemblybench/README.md)

[Contributing](CONTRIBUTING.md) covers report templates, local tests and generated PPTX/PDF fixtures.

## Upstream contributions

The [slides_maker self-link fix](https://github.com/addsumtech/slides_maker/pull/11) was merged. We also submitted a [missing-figure check to Paper2Slides](https://github.com/HKUDS/Paper2Slides/pull/49) and reported [two slide-count edge cases to PPTAgent](https://github.com/icip-cas/PPTAgent/issues/269). Follow the links for current status. These independent projects do not need PPTLoop to run.

## Acknowledgments

[ArcDeck](https://github.com/RehgLab/ArcDeck) informed the narrative review. [paper-to-slides](https://github.com/yigengjiang/paper-to-slides) and [journal-club-ppt](https://github.com/riteouschris-max/journal-club-ppt) shaped how we connect slide text to original figures. [Assertion–Evidence](https://www.assertion-evidence.org/) informed the visual approach. [DeepSlide](https://github.com/PUITAR/DeepSlide), [PPTAgent](https://github.com/icip-cas/PPTAgent), and [PresentBench](https://presentbench.github.io/) helped shape our drafting and review process.

The [full credits](ACKNOWLEDGMENTS.md) describe the research guides, example talks, tools surveyed, and data sources behind the project.

## License

PPTLoop’s original code and documentation use the [MIT license](LICENSE). Third-party works and tools retain their own terms.
