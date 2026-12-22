# 从装配失败实例到实验对照

[English](README.md) · **简体中文** · [返回 PPTLoop](../../README.zh-CN.md)

这个案例以 CVPR 2026 论文 [AssemblyBench](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf) 为材料，演示如何把研究问题、原始图表和独立判断安排在一次约 12 分钟的中文组会里。

## 选页预览

**第 1 页 · 封面**　轴承分解图由 AI 生成，用于引入主题。实验结果见后面的图表。

![AssemblyBench 轴承分解图封面](../../docs/images/assemblybench-cover.png)

**第 9 页 · 方法对照**　原稿使用 PowerPoint 原生柱形图。横向比较同一条件下的两种方法，再追踪同一方法从静态评分到仿真评分的变化。

![终态和仿真成功率的两组对照](../../docs/images/assemblybench-chart.png)

**第 10 页 · 消融实验**　原稿使用可编辑表格，两条浅蓝色行使用相同的轨迹预测方式。只改变零件顺序来源，就能看清这一条件的影响。

![给定装配顺序对仿真成功率的影响](../../docs/images/assemblybench-ablation.png)

图表来自 Li 等人的 [AssemblyBench 正文表 2](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8)，由本项目根据数值重新排制。完整出处见[致谢与参考](../../ACKNOWLEDGMENTS.zh-CN.md)。

## 重做这份汇报

准备论文正文、[补充材料](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Li_AssemblyBench_Physics-Aware_Assembly_CVPR_2026_supplemental.pdf)和[作者项目页](https://www.merl.com/research/highlights/assemblybench)。示例提供设计方案和出处，原图与动图请在原始页面查看。

> 用 `$ppt-workflow` 做一份 14 页的中文技术组会 PPT，包含封面和目录。希望听众能解释，为什么只看最终位姿会漏掉装配过程中的失败。先写逐页图文大纲，用同一个零件对比预测和仿真，保留实验条件与不确定性。请自行试排、审稿和修订。

## 逐页计划

| 页 | 听众要理解什么 | 展示材料 |
|---|---|---|
| 1–2 | 论文研究如何从手册预测装配过程 | 论文题名、章节和作者演示 |
| 3–5 | 为什么零件匹配困难，复杂运动在样本中占多少 | 正文图 1–3 的任务、数据生成和统计 |
| 6–7 | 模型如何得到顺序与轨迹，碰撞怎样改变执行结果 | 正文图 4、5、7，对照模型与仿真 |
| 8 | 样本 638 的外壳最终是否合拢 | 项目页的物理仿真演示，放大中列末帧 |
| 9 | 为什么静态结果接近，仿真结果却拉开差距 | 正文表 2 标准设置，两组柱形图共用零起点 |
| 10–11 | 给定真实顺序或去掉文字，结果如何变化 | 正文表 2 的消融对照及补充图 2 |
| 12–13 | 全程和末帧指标为何可能给出不同排序，参数是否影响结论 | 补充表 1、图 4 和图 5 |
| 14 | 如何定位首次装配失败 | 以补充图 5 为例，提出逐步记录接触对象和偏差的建议，标明属于讲者判断 |

## 交稿前最值得复查的地方

- 第 8 页如果动图停在第一帧，听众可能看不到关键错位。保留静态特写，并为 PDF 选择关键帧。
- 第 9 页比较两种模型时，仿真成功率相差 11.78 个百分点。对同一个 AssemblyDyno 模型，静态与仿真成功率则相差 21.07 个百分点。两项比较回答的问题不同。
- 第 10 页从 13.57% 到 33.57% 的变化来自给定真实装配顺序。需要明确标出这项额外输入。
- 第 13 页保留重力与摩擦的设定，避免把模拟器中的结果解释为实体机器人的成功率。

[返回项目介绍](../../README.zh-CN.md)
