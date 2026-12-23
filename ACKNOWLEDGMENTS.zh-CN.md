# 致谢与参考

[English](ACKNOWLEDGMENTS.md) · [返回 PPTLoop](README.zh-CN.md)

感谢公开研究、讲稿、设计方法和代码的作者。以下记录按用途整理，来源包括早期论文阅读清单、制稿流程、样张记录和实际制作过程。参考方法、调研候选与运行依赖分别列出。被列入调研清单不代表运行过该项目或获得其作者背书。

## 如何安排和审阅一场汇报

| 工作与作者 | 参考或使用方式 |
|---|---|
| [RehgLab/ArcDeck](https://github.com/RehgLab/ArcDeck) | 先确定听众、核心论点、内容取舍和时间，再按叙事顺序复查整稿。 |
| [yigengjiang/paper-to-slides](https://github.com/yigengjiang/paper-to-slides) · [Transformer example](https://github.com/yigengjiang/paper-to-slides/tree/main/examples/attention-oral-10min-original-figures) | 重点参考 Transformer 范例的第 4、9 页，把原图、阅读顺序、比较条件和转场落实到逐页方案。 |
| [riteouschris-max/journal-club-ppt](https://github.com/riteouschris-max/journal-club-ppt) | 区分论文的论证类型，记录原图和分图去向，保留原始证据，说明重要取舍。 |
| [MLNLP-World/Paper-Presentation-Tips](https://github.com/MLNLP-World/Paper-Presentation-Tips) · [ZhenHaoFu810/research-talkcraft](https://github.com/ZhenHaoFu810/research-talkcraft) | 用具体实例引入概念，检查前后矛盾，从听众角度预想追问。 |
| [jtleek/talkguide](https://github.com/jtleek/talkguide) · [J. R. Faeder lab course guidelines](https://github.com/jrfaeder/CSMM2026-materials/blob/main/Journal%20Club/Guidelines.md) · [Simon Peyton Jones](https://simon.peytonjones.org/great-research-talk/) | 参考研究汇报的组织方式、讲图顺序和现场讨论安排。 |
| [PUITAR/DeepSlide](https://github.com/PUITAR/DeepSlide) · [icip-cas/PPTAgent](https://github.com/icip-cas/PPTAgent) · [PresentBench](https://presentbench.github.io/) | 参考分阶段制稿、检查后修订和多维度评价。PPTLoop 自行设定各项权重。 |
| [Michael Alley and collaborators, Assertion–Evidence](https://www.assertion-evidence.org/) · [Templates](https://www.craftscicom.org/ae_templates.html) · [ASEE study](https://peer.asee.org/assertion-evidence-slides-appear-to-lead-to-better-comprehension-and-recall-of-more-complex-concepts.pdf) | 检查听众能否在页上指出支撑判断的证据。这种方式适合展示结果，不限制所有标题的写法。 |
| [Kristen M. Naegle, Ten simple rules for effective presentation slides](https://doi.org/10.1371/journal.pcbi.1009554) · [Steve Lee, Northwestern CLIMB](https://www.northwestern.edu/climb/pdfs-powerpoints/resources-oral/sticky%20scientific%20presentations%202012.pdf#page=18) · [Carnegie Mellon Libraries](https://guides.library.cmu.edu/c.php?g=883178) | 参考页面主旨、文字量、视觉层级、章节定位与放映可读性。 |

## 论文阅读与证据核查

| 工作与作者 | 参考或使用方式 |
|---|---|
| [S. Keshav, How to Read a Paper](https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf) · [Jason Eisner, How to Read a Technical Paper](https://www.cs.jhu.edu/~jason/advice/how-to-read-a-paper.html) | 按目的分层阅读，随读随记，追踪关键引用。 |
| [jtleek/readingpapers](https://github.com/jtleek/readingpapers) · [jtleek/reviews](https://github.com/jtleek/reviews) | 核对数据、方法和结果能否支持主张，将质疑定位到原文。 |
| [KaleabTessera/Research-Paper-Reading-Template](https://github.com/KaleabTessera/Research-Paper-Reading-Template) · [Kingslayer-bot/paper-reading-skill](https://github.com/Kingslayer-bot/paper-reading-skill) | 围绕问题组织笔记，区分作者结论与讲者解读。 |
| [FeijiangHan/PaperForge](https://github.com/FeijiangHan/PaperForge) · [sodalone/paper-reading-skill](https://github.com/sodalone/paper-reading-skill) | 还原实验想回答的问题，说明哪些证据会改变当前判断。 |
| [snake-fan/Paper-Reading-Skills](https://github.com/snake-fan/Paper-Reading-Skills) · [UAACC/how-to-read-paper-skill](https://github.com/UAACC/how-to-read-paper-skill) · [thisisrick25/how-to-read-a-paper](https://github.com/thisisrick25/how-to-read-a-paper) | 确定阅读深度和停止条件，分清受托判断和实际核实。 |
| [research-compendium/how-to-read-a-research-compendium](https://github.com/research-compendium/how-to-read-a-research-compendium) · [RISE-MICCAI/Journal-Club](https://github.com/RISE-MICCAI/Journal-Club) | 从正文追到代码与数据，并为组会讨论和问答预留空间。 |

## 演示范例、视觉参考与案例数据

| 工作与作者 | 参考或使用方式 |
|---|---|
| [Kaiwen Zha et al., TexTok](https://openaccess.thecvf.com/content/CVPR2025/papers/Zha_Language-Guided_Image_Tokenization_for_Generation_CVPR_2025_paper.pdf) · [CVPR 2025 slides 12–15](https://cvpr.thecvf.com/media/cvpr-2025/Slides/35330.pdf#page=12) | 早期练习参考作者在相同位置对齐输入和输出、逐步呈现图像差异的方法。 |
| [Lihe Yang et al., Depth Anything V2](https://depth-anything-v2.github.io/) · [ArcDeck evaluation example](https://arcdeck.org/slides/qualitative/qual_gpt5_result_ex01-13.png) | 早期试制用方法图、并排结果和一道具体例题检验听众能否看懂评价指标。 |
| [Xianghao Xu et al., CVPR 2023](https://cvpr.thecvf.com/media/cvpr-2023/Slides/21334.pdf#page=10) · [David Stotko, Nils Wandel and Reinhard Klein, CVPR 2024](https://cvpr.thecvf.com/media/cvpr-2024/Slides/31176.pdf) | AssemblyBench 制稿参考了前一份演讲第 10、20 页的零件对照，以及后一张海报将方法、重建和误差分区展示的方式。 |
| [Danrui Li et al., AssemblyBench, CVPR 2026](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8) · [Supplement](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Li_AssemblyBench_Physics-Aware_Assembly_CVPR_2026_supplemental.pdf) · [MERL](https://www.merl.com/research/highlights/assemblybench) | 表 2 提供柱形图和消融表的数值，正文、补充材料及作者演示支撑 14 页案例。图库展示了 AI 生成的封面插图和本次重新排制的图表。 |
| [Jiahao Zhang et al., Manual-PA, ICCV 2025](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_Manual-PA_Learning_3D_Part_Assembly_from_Instruction_Diagrams_ICCV_2025_paper.pdf#page=5) | 对照方法及零件正确率与整机成功率的区别。 |
| [Slidesgo](https://slidesgo.com/) · [SlidesCarnival](https://www.slidescarnival.com/) · [SlidesMania](https://slidesmania.com/) · [PresentationGO](https://www.presentationgo.com/) · [lucide-icons/lucide](https://github.com/lucide-icons/lucide) | 早期试排参考过这些模板、章节导航和图标资源。发布包不含第三方模板或图标包。 |

## 调研过的相关流程与工具

| 工作与作者 | 参考或使用方式 |
|---|---|
| [addsumtech/slides_maker](https://github.com/addsumtech/slides_maker) · [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) · [HKUDS/Paper2Slides](https://github.com/HKUDS/Paper2Slides) | 调研论文转幻灯片、可编辑布局和视觉规划的不同实现方式。 |
| [QuZhan51496/paper2anything](https://github.com/QuZhan51496/paper2anything) · [OpenDCAI/Paper2Any](https://github.com/OpenDCAI/Paper2Any) · [ningzimu/codex-ppt-skill](https://github.com/ningzimu/codex-ppt-skill) | 比较文档抽取、分页制稿和整页图像的工作方式。 |
| [Google NotebookLM](https://notebooklm.google/) · [Kimi Slides](https://www.kimi.ai/zh-hans/help/slides/ppt-overview) | 对比基于来源的提纲起草与演示稿预览。 |
| [xubinrui/Awesome-Presentation-Generation](https://github.com/xubinrui/Awesome-Presentation-Generation) · [lgwanai/ppt-skill](https://github.com/lgwanai/ppt-skill) · [ken861222/PPT-Skill](https://github.com/ken861222/PPT-Skill) · [hubingkang/ppt-agent](https://github.com/hubingkang/ppt-agent) · [qybaihe/codex-ppt](https://github.com/qybaihe/codex-ppt) · [cneuralnetwork/ppt-gen](https://github.com/cneuralnetwork/ppt-gen) · [archworks/pptflow](https://github.com/archworks/pptflow) · [gyan-sharma/pptforge](https://github.com/gyan-sharma/pptforge) | 整理同类工具和仓库命名时查到的项目，仅作背景参考。 |
| [nkrusch/awesome-research-guides](https://github.com/nkrusch/awesome-research-guides) · [shaily99/advice](https://github.com/shaily99/advice) · [jbhuang0604/awesome-tips](https://github.com/jbhuang0604/awesome-tips) · [mli/paper-reading](https://github.com/mli/paper-reading) · [pliang279/awesome-phd-advice](https://github.com/pliang279/awesome-phd-advice) | 早期阅读清单、研究建议和论文精读示范。 |
| [NJUAgent/Research-Starter-Kit](https://github.com/NJUAgent/Research-Starter-Kit) · [pengsida/learning_research](https://github.com/pengsida/learning_research) · [zLanqing/codex-claude-academic-skills](https://github.com/zLanqing/codex-claude-academic-skills) · [YCC-Lover/research-starter-skills](https://github.com/YCC-Lover/research-starter-skills) | 早期调研记录中的延伸阅读和其他学术工作流，部分资料仅核对过目录。 |
| [binary-husky/gpt_academic](https://github.com/binary-husky/gpt_academic) · [kaixindelele/ChatPaper](https://github.com/kaixindelele/ChatPaper) · [Future-House/paper-qa](https://github.com/Future-House/paper-qa) · [stephenlzc/AI-Powered-Literature-Review-Skills](https://github.com/stephenlzc/AI-Powered-Literature-Review-Skills) · [wdcpclover/ai4paper](https://github.com/wdcpclover/ai4paper) · [windingwind/zotero-better-notes](https://github.com/windingwind/zotero-better-notes) | 早期考察的文献分析、检索与笔记工具。 |
| [DeepSeek-V3.2, Figure 1](https://arxiv.org/abs/2512.02556) · [Paper2Slides sample](https://github.com/HKUDS/Paper2Slides/blob/main/assets/academic_slides.pdf) | 早期对照生成稿和原论文图表的练习，促使我们逐项核对数值和指标名称。 |

## 制作与验证工具

| 工作与作者 | 参考或使用方式 |
|---|---|
| [openai/codex](https://github.com/openai/codex) · [Codex skills](https://developers.openai.com/codex/skills/) | Codex 辅助编写流程、代码和测试。示例演示稿通过本地演示文稿环境中的 OpenAI Artifact Tool 制作。仓库分发技能与检查脚本。 |
| [Python](https://www.python.org/) · [pypdf](https://pypdf.readthedocs.io/) · [WPS Office](https://www.wps.com/) | 基础检查依赖 Python 标准库。PDF 对照使用 pypdf，可选的 WPS 命令行工具在 macOS 上导出预览。 |
| [Node.js](https://nodejs.org/) · [Sharp](https://sharp.pixelplumbing.com/) · [Pillow](https://python-pillow.org/) · [Poppler](https://poppler.freedesktop.org/) · [LibreOffice](https://www.libreoffice.org/) · [openpyxl](https://openpyxl.readthedocs.io/) · [lxml](https://lxml.de/) | 在案例与测试阶段分别用于制稿、检查图片、提取原图、核对内嵌工作簿和渲染 PDF。基础检查不需要安装这些工具。 |

## 验证案例的后续交流

感谢 [forsakenhug 的 slide-list-check](https://github.com/forsakenhug/slide-list-check) 和 [PPTAgent #269 下的独立复测](https://github.com/icip-cas/PPTAgent/issues/269#issuecomment-7957437607)。PPTLoop 原有检查器已按演示页序计数。这次交流促使我们补充未列入页序的文件提示、关系校验及相关测试。

## 图像和许可证

[AssemblyBench 案例](examples/assemblybench/README.zh-CN.md)的论文作者为 Danrui Li、Jiahao Zhang、Bernhard Egger、Moitreya Chatterjee、Suhas Lohit、Tim K. Marks 和 Anoop Cherian。封面由 OpenAI 图像生成工具绘制，用于说明主题。英文计价对比图源自独立试排，价格均为虚构数据。两组预览都来自实际导出的页面。

PPTLoop 的原创代码与文档采用 [MIT 许可证](LICENSE)。外部论文、原始图表、演示、商标、软件和链接资源的权利归各自权利人所有，沿用各自的许可条款。若发现遗漏或署名不准确，欢迎[提交来源及更正建议](https://github.com/houswy/PPTLoop/issues)。
