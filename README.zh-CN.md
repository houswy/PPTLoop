# PPTLoop

[English](README.md) · **简体中文** · [效果图与案例](examples/assemblybench/README.zh-CN.md) · [检查脚本](skills/ppt-workflow/scripts/check_pptx.py) · [完整致谢](ACKNOWLEDGMENTS.zh-CN.md) · [MIT](LICENSE)

**用 AI 制作、审阅和修改可编辑的 PowerPoint 演示文稿。** 给 Codex 一篇论文、一份报告或一个主题。PPTLoop 会引导它先写逐页图文大纲，试排关键页，再看实际放映效果，修正问题后重新检查。

| 封面 | 实验结果 |
|:---:|:---:|
| [![AssemblyBench 论文汇报封面，右侧为轴承分解图](docs/images/assemblybench-cover.png)](docs/images/assemblybench-cover.png) | [![用可编辑柱形图比较两种装配方法的终态和仿真成功率](docs/images/assemblybench-chart.png)](docs/images/assemblybench-chart.png) |

*选自 14 页的 [AssemblyBench 论文汇报](examples/assemblybench/README.zh-CN.md)。封面插画由 AI 生成，原稿中的柱形图可以编辑，数据来自[论文表 2](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8)。点击图片可放大。*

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

## 项目文件

- [技能入口](skills/ppt-workflow/SKILL.md)
- [12 步制作流程与六维审稿标准](skills/ppt-workflow/references/PPT制作与复用SOP.md)
- [检查指南及适用范围](skills/ppt-workflow/references/checks.md)
- [AssemblyBench 案例及原始来源](examples/assemblybench/README.zh-CN.md)

项目介绍与示例提供中英文两个版本。详细流程、技能指令和检查脚本的提示信息目前使用中文。

## 致谢

制作流程参考了 [ArcDeck](https://github.com/RehgLab/ArcDeck) 的叙事审查、[paper-to-slides](https://github.com/yigengjiang/paper-to-slides) 的原图与逐页讲解方法，以及 [journal-club-ppt](https://github.com/riteouschris-max/journal-club-ppt) 的证据核查思路。[Assertion–Evidence](https://www.assertion-evidence.org/) 启发了页面构图，[DeepSlide](https://github.com/PUITAR/DeepSlide)、[PPTAgent](https://github.com/icip-cas/PPTAgent) 与 [PresentBench](https://presentbench.github.io/) 为分阶段制稿与复核提供了参考。

[完整致谢与参考](ACKNOWLEDGMENTS.zh-CN.md) 逐项列出方法来源、公开讲稿、工具调研和案例数据。

## 许可证

原创代码与文档采用 [MIT 许可证](LICENSE)。第三方作品与工具适用各自的许可条款。
