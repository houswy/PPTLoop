# Acknowledgments and sources

[简体中文](ACKNOWLEDGMENTS.zh-CN.md) · [Back to PPTLoop](README.md)

Thank you to the authors who shared their research, slides, design methods, and code. This record draws on the reading lists, workflow drafts, slide experiments, and production notes behind PPTLoop. It separates influences, survey entries, and software used. A survey entry does not imply that the project was run or that its authors endorse PPTLoop.

## Planning and reviewing a talk

| Work and authors | What we learned or used |
|---|---|
| [RehgLab/ArcDeck](https://github.com/RehgLab/ArcDeck) | Define the audience, central claim, scope, and time budget before designing slides. Review the sequence a second time as a narrative. |
| [yigengjiang/paper-to-slides](https://github.com/yigengjiang/paper-to-slides) · [Transformer example](https://github.com/yigengjiang/paper-to-slides/tree/main/examples/attention-oral-10min-original-figures) | The method and result pages, especially slides 4 and 9, informed how we pair source figures with reading order, comparisons, and transitions. |
| [riteouschris-max/journal-club-ppt](https://github.com/riteouschris-max/journal-club-ppt) | Identify the argument type and track what happens to each source figure or panel. Preserve original evidence and explain omissions. |
| [MLNLP-World/Paper-Presentation-Tips](https://github.com/MLNLP-World/Paper-Presentation-Tips) · [ZhenHaoFu810/research-talkcraft](https://github.com/ZhenHaoFu810/research-talkcraft) | Introduce an idea through an example, check for contradictions, and anticipate questions from different listeners. |
| [jtleek/talkguide](https://github.com/jtleek/talkguide) · [J. R. Faeder lab course guidelines](https://github.com/jrfaeder/CSMM2026-materials/blob/main/Journal%20Club/Guidelines.md) · [Simon Peyton Jones](https://simon.peytonjones.org/great-research-talk/) | Guides to organizing a research talk, explaining a figure, and leaving space for discussion. |
| [PUITAR/DeepSlide](https://github.com/PUITAR/DeepSlide) · [icip-cas/PPTAgent](https://github.com/icip-cas/PPTAgent) · [PresentBench](https://presentbench.github.io/) | Staged slide preparation, revision after inspection, and evaluation along several dimensions. PPTLoop defines its own scoring weights. |
| [Michael Alley and collaborators, Assertion–Evidence](https://www.assertion-evidence.org/) · [Templates](https://www.craftscicom.org/ae_templates.html) · [ASEE study](https://peer.asee.org/assertion-evidence-slides-appear-to-lead-to-better-comprehension-and-recall-of-more-complex-concepts.pdf) | Check whether the audience can point to what supports a claim on a slide. The approach is useful for evidence-heavy pages. |
| [Kristen M. Naegle, Ten simple rules for effective presentation slides](https://doi.org/10.1371/journal.pcbi.1009554) · [Steve Lee, Northwestern CLIMB](https://www.northwestern.edu/climb/pdfs-powerpoints/resources-oral/sticky%20scientific%20presentations%202012.pdf#page=18) · [Carnegie Mellon Libraries](https://guides.library.cmu.edu/c.php?g=883178) | Message focus, amount of text, hierarchy, navigation, and checking what an audience can read. |

## Reading a paper and checking its claims

| Work and authors | What we learned or used |
|---|---|
| [S. Keshav, How to Read a Paper](https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf) · [Jason Eisner, How to Read a Technical Paper](https://www.cs.jhu.edu/~jason/advice/how-to-read-a-paper.html) | Read in passes for a specific purpose. Trace citations and record questions as you go. |
| [jtleek/readingpapers](https://github.com/jtleek/readingpapers) · [jtleek/reviews](https://github.com/jtleek/reviews) | Ask whether data, methods, and results support a claim. Locate the source of each objection. |
| [KaleabTessera/Research-Paper-Reading-Template](https://github.com/KaleabTessera/Research-Paper-Reading-Template) · [Kingslayer-bot/paper-reading-skill](https://github.com/Kingslayer-bot/paper-reading-skill) | Structure reading notes around questions. Separate the author’s conclusions from the presenter’s interpretation. |
| [FeijiangHan/PaperForge](https://github.com/FeijiangHan/PaperForge) · [sodalone/paper-reading-skill](https://github.com/sodalone/paper-reading-skill) | Reconstruct the reasoning behind an experiment and identify what evidence could change a judgment. |
| [snake-fan/Paper-Reading-Skills](https://github.com/snake-fan/Paper-Reading-Skills) · [UAACC/how-to-read-paper-skill](https://github.com/UAACC/how-to-read-paper-skill) · [thisisrick25/how-to-read-a-paper](https://github.com/thisisrick25/how-to-read-a-paper) | Set reading depth, decide when to stop, and separate a delegated assessment from a verified fact. |
| [research-compendium/how-to-read-a-research-compendium](https://github.com/research-compendium/how-to-read-a-research-compendium) · [RISE-MICCAI/Journal-Club](https://github.com/RISE-MICCAI/Journal-Club) | Look beyond the manuscript to the code and data, and make room for questions in a group discussion. |

## Talks, visual examples, and case data

| Work and authors | What we learned or used |
|---|---|
| [Kaiwen Zha et al., TexTok](https://openaccess.thecvf.com/content/CVPR2025/papers/Zha_Language-Guided_Image_Tokenization_for_Generation_CVPR_2025_paper.pdf) · [CVPR 2025 slides 12–15](https://cvpr.thecvf.com/media/cvpr-2025/Slides/35330.pdf#page=12) | An early reading exercise explored how aligned inputs and outputs make image comparisons easier to follow. |
| [Lihe Yang et al., Depth Anything V2](https://depth-anything-v2.github.io/) · [ArcDeck evaluation example](https://arcdeck.org/slides/qualitative/qual_gpt5_result_ex01-13.png) | An early test of method diagrams, side-by-side results, and explaining a metric through one concrete task. |
| [Xianghao Xu et al., CVPR 2023](https://cvpr.thecvf.com/media/cvpr-2023/Slides/21334.pdf#page=10) · [David Stotko, Nils Wandel and Reinhard Klein, CVPR 2024](https://cvpr.thecvf.com/media/cvpr-2024/Slides/31176.pdf) | The AssemblyBench outline drew on the first talk’s part comparisons on slides 10 and 20, and the second poster’s grouping of method, reconstruction, and error. |
| [Danrui Li et al., AssemblyBench, CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8) · [Supplement](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Li_AssemblyBench_Physics-Aware_Assembly_CVPR_2026_supplemental.pdf) · [MERL](https://www.merl.com/research/highlights/assemblybench) | Table 2 supplies the chart and ablation numbers. The paper, supplement and author demos informed the 14-slide case. The gallery shows a generated cover illustration and charts and tables rebuilt for the talk. |
| [Jiahao Zhang et al., Manual-PA, ICCV 2025](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_Manual-PA_Learning_3D_Part_Assembly_from_Instruction_Diagrams_ICCV_2025_paper.pdf#page=5) | Baseline context and the distinction between individual part accuracy and whole-assembly success. |
| [Slidesgo](https://slidesgo.com/) · [SlidesCarnival](https://www.slidescarnival.com/) · [SlidesMania](https://slidesmania.com/) · [PresentationGO](https://www.presentationgo.com/) · [lucide-icons/lucide](https://github.com/lucide-icons/lucide) | Reference libraries for comparing layouts, navigation and icons in early experiments. The distribution contains no template or icon packs. |

## Related workflows and tools surveyed

| Work and authors | What we learned or used |
|---|---|
| [addsumtech/slides_maker](https://github.com/addsumtech/slides_maker) · [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) · [HKUDS/Paper2Slides](https://github.com/HKUDS/Paper2Slides) | Alternative approaches to paper-to-slides generation, editable layouts and visual planning. |
| [QuZhan51496/paper2anything](https://github.com/QuZhan51496/paper2anything) · [OpenDCAI/Paper2Any](https://github.com/OpenDCAI/Paper2Any) · [ningzimu/codex-ppt-skill](https://github.com/ningzimu/codex-ppt-skill) | Options for document extraction, slide authoring and image-based presentation workflows. |
| [Google NotebookLM](https://notebooklm.google/) · [Kimi Slides](https://www.kimi.ai/zh-hans/help/slides/ppt-overview) | Product references for source-based drafting and presentation previews. |
| [xubinrui/Awesome-Presentation-Generation](https://github.com/xubinrui/Awesome-Presentation-Generation) · [lgwanai/ppt-skill](https://github.com/lgwanai/ppt-skill) · [ken861222/PPT-Skill](https://github.com/ken861222/PPT-Skill) · [hubingkang/ppt-agent](https://github.com/hubingkang/ppt-agent) · [qybaihe/codex-ppt](https://github.com/qybaihe/codex-ppt) · [cneuralnetwork/ppt-gen](https://github.com/cneuralnetwork/ppt-gen) · [archworks/pptflow](https://github.com/archworks/pptflow) · [gyan-sharma/pptforge](https://github.com/gyan-sharma/pptforge) | Related projects encountered during the survey of public slide tools and repository names. These are listed for context. |
| [nkrusch/awesome-research-guides](https://github.com/nkrusch/awesome-research-guides) · [shaily99/advice](https://github.com/shaily99/advice) · [jbhuang0604/awesome-tips](https://github.com/jbhuang0604/awesome-tips) · [mli/paper-reading](https://github.com/mli/paper-reading) · [pliang279/awesome-phd-advice](https://github.com/pliang279/awesome-phd-advice) | Reading lists, research advice and examples of full paper discussions. |
| [NJUAgent/Research-Starter-Kit](https://github.com/NJUAgent/Research-Starter-Kit) · [pengsida/learning_research](https://github.com/pengsida/learning_research) · [zLanqing/codex-claude-academic-skills](https://github.com/zLanqing/codex-claude-academic-skills) · [YCC-Lover/research-starter-skills](https://github.com/YCC-Lover/research-starter-skills) | Further reading and alternative academic workflows identified during the original survey. Some entries were checked only at the index level. |
| [binary-husky/gpt_academic](https://github.com/binary-husky/gpt_academic) · [kaixindelele/ChatPaper](https://github.com/kaixindelele/ChatPaper) · [Future-House/paper-qa](https://github.com/Future-House/paper-qa) · [stephenlzc/AI-Powered-Literature-Review-Skills](https://github.com/stephenlzc/AI-Powered-Literature-Review-Skills) · [wdcpclover/ai4paper](https://github.com/wdcpclover/ai4paper) · [windingwind/zotero-better-notes](https://github.com/windingwind/zotero-better-notes) | Literature analysis, retrieval, and note-taking options considered in earlier work. |
| [DeepSeek-V3.2, Figure 1](https://arxiv.org/abs/2512.02556) · [Paper2Slides sample](https://github.com/HKUDS/Paper2Slides/blob/main/assets/academic_slides.pdf) | An early comparison of a generated figure with its source motivated checking individual values and metric labels. |

## Software and production credits

| Work and authors | What we learned or used |
|---|---|
| [openai/codex](https://github.com/openai/codex) · [Codex skills](https://developers.openai.com/codex/skills/) | Codex assisted with implementation, drafting, and tests. The local presentation runtime used OpenAI Artifact Tool for the example decks. The repository distributes the skill and its checking scripts. |
| [Python](https://www.python.org/) · [pypdf](https://pypdf.readthedocs.io/) · [WPS Office](https://www.wps.com/) | The checker uses the Python standard library. PDF comparison uses pypdf. The optional WPS command line exports slide previews on macOS. |
| [Node.js](https://nodejs.org/) · [Sharp](https://sharp.pixelplumbing.com/) · [Pillow](https://python-pillow.org/) · [Poppler](https://poppler.freedesktop.org/) · [LibreOffice](https://www.libreoffice.org/) · [openpyxl](https://openpyxl.readthedocs.io/) · [lxml](https://lxml.de/) | Tools used across examples and tests for authoring, inspecting images, extracting figures, checking embedded workbooks, and rendering PDFs. They are optional for running the core checker. |

## Follow-up on slide-count validation

Thanks to [forsakenhug's slide-list-check](https://github.com/forsakenhug/slide-list-check) and the [independent follow-up on PPTAgent #269](https://github.com/icip-cas/PPTAgent/issues/269#issuecomment-7957437607). PPTLoop already counted the slide list. The discussion informed our additional reporting of unlisted parts, relationship validation and regression cases.

## Images and license

The [AssemblyBench case](examples/assemblybench/README.md) is based on work by Danrui Li, Jiahao Zhang, Bernhard Egger, Moitreya Chatterjee, Suhas Lohit, Tim K. Marks, and Anoop Cherian. The cover was illustrated with OpenAI image generation. The English print-pricing example uses fictional prices. Both sets of previews are actual slide exports.

The [MIT license](LICENSE) covers PPTLoop’s original code and documentation. Third-party papers, original figures, talks, trademarks, software, and linked materials remain subject to their respective terms. Please [open an issue](https://github.com/houswy/PPTLoop/issues) with a source if we missed a credit or described it incorrectly.
