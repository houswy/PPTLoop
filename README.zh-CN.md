# PPTLoop

[English](README.md) · **简体中文** · [效果图与案例](examples/assemblybench/README.zh-CN.md) · [检查脚本](skills/ppt-workflow/scripts/check_pptx.py) · [完整致谢](ACKNOWLEDGMENTS.zh-CN.md) · [参与贡献](CONTRIBUTING.zh-CN.md) · [MIT](LICENSE)

**用 AI 制作、审阅和修改可编辑的 PowerPoint 演示文稿。** 给 Codex 一篇论文、一份报告或一个主题。PPTLoop 会引导它先写逐页图文大纲，试排关键页，再看实际放映效果，修正问题后重新检查。

| 封面 | 实验结果 |
|:---:|:---:|
| [![AssemblyBench 论文汇报封面，右侧为轴承分解图](docs/images/assemblybench-cover.png)](docs/images/assemblybench-cover.png) | [![用可编辑柱形图比较两种装配方法的终态和仿真成功率](docs/images/assemblybench-chart.png)](docs/images/assemblybench-chart.png) |

*选自 14 页的 [AssemblyBench 论文汇报](examples/assemblybench/README.zh-CN.md)。封面插画由 AI 生成，原稿中的柱形图可以编辑，数据来自[论文表 2](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8)。点击图片可放大。*

**v0.1.0** 支持检查目录往返、备答页入口、图片损坏、真实页数和 PDF 链接位置。可[下载独立技能包](https://github.com/houswy/PPTLoop/releases/tag/v0.1.0)，或查看[完整检查指南](skills/ppt-workflow/references/checks.md)。

## 快速开始

**要生成 PPT**，请在具备 PPTX 制作和渲染能力的 Codex 环境中使用。将下面这句话发给 Codex 安装技能。

```text
用 $skill-installer 安装 https://github.com/houswy/PPTLoop/tree/main/skills/ppt-workflow
```

也可以把 [ppt-workflow 整个目录](skills/ppt-workflow/) 复制到 `$HOME/.agents/skills/ppt-workflow`。已有同名技能时，先保留自己的修改。如果技能列表没有更新，重启 Codex。详见 [Codex 官方技能说明](https://developers.openai.com/codex/skills/)。

仓库名是 **PPTLoop**，安装后的调用名是 **`$ppt-workflow`**。附上材料，试试这段话。

```text
用 $ppt-workflow 把附件论文做成 10 分钟的中文组会汇报。
先放一个失败实例，再解释主要结果。数据图要能编辑。
请自行审阅大纲，渲染后检查页面，修正问题并交付 PPTX。
```

**只想检查已有 PPT**，可以跳过技能安装，直接[在本机运行 Python 脚本](#在本机检查-pptx)，无需 AI 账号。

## Loop 具体指什么

1. **逐页策划。** 先明确听众要理解什么、决定什么。写出屏幕上的原句，确定配图、证据出处和阅读顺序。
2. **先试最难的一页。** 用真实数据试排最密集的图表、最复杂的结构图或最关键的操作截图。每次按当前主题选择风格，明确要求后才沿用旧模板。
3. **对照放映画面审稿。** 从准确性、叙事、独立判断、素材、排版、可读性六方面检查。数字有误或关键图缺失时，优先解决这些问题。
4. **修改后再验。** 回到来源、大纲或版面修订，重新渲染受影响的页。AI 负责修改，Python 工具负责指出需要复核的差异。

### 一次看得见的返修

第一次导出时，表格文字紧贴边线。复查后增大单元格内边距，改用更轻的分隔线。两张图里的虚构价格保持一致。

| 首次导出 | 审阅后重新导出 |
|:---:|:---:|
| [![修改前，数字紧贴表格边线](docs/images/pricing-before.png)](docs/images/pricing-before.png) | [![修改后，表格边距更宽、分隔线更轻](docs/images/pricing-after.png)](docs/images/pricing-after.png) |

## 也可以只做其中一步

| 目标 | 可直接复制的提示词 |
|---|---|
| 只要大纲 | `$ppt-workflow 把月报整理成 5 页预算评审大纲，逐页写出投影上的文字和数据出处。先不做 PPT。` |
| 只做审阅 | `$ppt-workflow 审阅附件，按页码标出证据不足的结论、读不清的图和具体改法，不修改文件。` |
| 改版或翻译 | `$ppt-workflow 把附件翻成英文，保留版式，核对图片、图表标签、内嵌数据和导航。` |

## 在本机检查 PPTX

需要 Python 3.9 或更高版本。基础检查和测试只需标准库。进入仓库根目录后，将命令中的文件名替换成自己的文件。

```bash
git clone https://github.com/houswy/PPTLoop.git
cd PPTLoop
python3 -B skills/ppt-workflow/scripts/test_checks.py
python3 -B skills/ppt-workflow/scripts/check_pptx.py "deck.pptx" --details
python3 -B skills/ppt-workflow/scripts/check_pptx.py "revised.pptx" --compare "original.pptx"
```

| 参数 | 检查内容 |
|---|---|
| `--details` | 列出页序、备注、表格、图表数值、嵌入图片引用和内部跳转 |
| `--compare original.pptx` | 按相同页序比较表格数字、图像替换和裁切、按钮目标、图表系列数值 |
| `--same-table-text` | 与 `--compare` 合用，连同表格文字一起比较，适合只改排版的任务 |
| `--pages 12`、`--no-notes`、`--english` | 按需检查页数、演讲者备注是否为空、支持的文字字段是否仍含汉字 |
| `--pdf deck.pdf` | 核对页数、内部跳转目标和能直接匹配的链接位置。需安装 `pypdf` |

检查器在本地读取文件并输出 JSON。`issues` 为空，表示所选检查没有发现问题。退出码非零时，查看具体差异或错误。主动换图也会触发差异提示。数据是否真实、画面是否清楚、动画能否播放，仍需结合原始资料和目标软件核验。

可选的 [WPS 后台预览脚本](skills/ppt-workflow/scripts/render_wps.py) 适用于安装了 `wpscli` 的 macOS 环境。联网调研、图片生成和 PPTX 制作取决于 AI 助手可用的工具。

### 检查互动演示

假设第 2 页是目录，第 3、6、9、13 页是各章首页。第一条命令检查目录能否直达各章，以及能否经链接回到目录。第二条对照 PDF，要求每个内部链接都能按位置配对。

```bash
python3 -B skills/ppt-workflow/scripts/check_pptx.py deck.pptx --toc 2 --sections 3 6 9 13
python3 -B skills/ppt-workflow/scripts/check_pptx.py deck.pptx --pdf deck.pdf --strict-pdf-links
```

| 其他参数 | 用途 |
|---|---|
| `--backup-pages 15 16` | 检查能否从正文进入备答页并返回。自链接不计入有效往返。 |
| `--check-navigation` · `--nav-from 1` | 分别用于检查只跳向自己的页面，以及能否从指定页仅靠链接到达全稿。普通线性放映无需启用。 |
| `--require-image 8:2` | 第 8 页至少需要两张内嵌图片，可以重复指定其他页。 |
| `--decode-images` | 使用 Pillow 解码常见位图，包含动画的各帧。 |
| `--lang en` | 报告切换成英文，不改变检查内容。 |

默认将未匹配的 PDF 热区列为警告。退出码 `0` 表示完成且无问题，`1` 表示有问题或差异，`2` 表示参数、输入或依赖导致检查未完成。

## 项目文件

- [技能入口](skills/ppt-workflow/SKILL.md)
- [12 步制作流程与六维审稿标准](skills/ppt-workflow/references/PPT制作与复用SOP.md)
- [检查指南及适用范围](skills/ppt-workflow/references/checks.md)
- [AssemblyBench 案例及原始来源](examples/assemblybench/README.zh-CN.md)

[参与贡献](CONTRIBUTING.zh-CN.md)包含反馈模板、测试说明与真实文件的验证方法。

## 上游贡献

[slides_maker 的自链接修复](https://github.com/addsumtech/slides_maker/pull/11)已合并。我们还向 [Paper2Slides 提交了缺图检查](https://github.com/HKUDS/Paper2Slides/pull/49)，向 [PPTAgent 报告了两种页数误计](https://github.com/icip-cas/PPTAgent/issues/269)。后两项进度以原仓库为准。以上项目均能独立使用。

## 致谢

制作流程参考了 [ArcDeck](https://github.com/RehgLab/ArcDeck) 的叙事审查、[paper-to-slides](https://github.com/yigengjiang/paper-to-slides) 的原图与逐页讲解方法，以及 [journal-club-ppt](https://github.com/riteouschris-max/journal-club-ppt) 的证据核查思路。[Assertion–Evidence](https://www.assertion-evidence.org/) 启发了页面构图，[DeepSlide](https://github.com/PUITAR/DeepSlide)、[PPTAgent](https://github.com/icip-cas/PPTAgent) 与 [PresentBench](https://presentbench.github.io/) 为分阶段制稿与复核提供了参考。

[完整致谢与参考](ACKNOWLEDGMENTS.zh-CN.md) 逐项列出方法来源、公开讲稿、工具调研和案例数据。

## 许可证

原创代码与文档采用 [MIT 许可证](LICENSE)。第三方作品与工具适用各自的许可条款。
