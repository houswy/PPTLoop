# AssemblyBench · From a failed insertion to a controlled comparison

**English** · [简体中文](README.zh-CN.md) · [Back to PPTLoop](../../README.md)

The example is a 14-slide, 12-minute research talk in Chinese about [AssemblyBench](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf) by Danrui Li and colleagues, presented at CVPR 2026. The audience needs to understand why checking only the final pose can miss failures during assembly.

## Selected slides

**Slide 1 · Cover.** An AI-generated illustration of an exploded bearing introduces the topic. The evidence comes from the research paper.

![AssemblyBench cover with an exploded bearing](../../docs/images/assemblybench-cover.png)

**Slide 9 · Method comparison.** The original deck uses an editable PowerPoint chart. Compare the two models within each group, then follow the dark blue bars from the final-pose test to the simulation.

![Two methods evaluated on final poses and in simulation](../../docs/images/assemblybench-chart.png)

**Slide 10 · Ablation study.** In the editable table, the highlighted rows keep the learned trajectory predictor and change the source of the part order.

![Ablation table showing the effect of providing the correct part order](../../docs/images/assemblybench-ablation.png)

PPTLoop rebuilt the chart and table from the values in [Table 2 of the paper](https://openaccess.thecvf.com/content/CVPR2026/papers/Li_AssemblyBench_Physics-Aware_Assembly_of_Complex_Industrial_Objects_CVPR_2026_paper.pdf#page=8). See [credits and sources](../../ACKNOWLEDGMENTS.md).

## Try the workflow

Use the paper, its [supplement](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Li_AssemblyBench_Physics-Aware_Assembly_CVPR_2026_supplemental.pdf), and the [authors’ project page](https://www.merl.com/research/highlights/assemblybench). The paper and original animations remain at their sources.

> Use `$ppt-workflow` to prepare a 14-slide lab talk in Chinese, including a cover and agenda. Explain why evaluating final poses alone can miss assembly failures. Outline the slides first. Compare the predicted and simulated motion of the same part, identify the evaluation conditions, and distinguish observations from hypotheses. Review the outline, render key pages, and revise the finished deck.

| Slides | Question for the audience | Evidence |
|---|---|---|
| 1–2 | How does a manual specify a sequence of motions? | Title, agenda, and an example from the authors |
| 3–5 | What makes part matching difficult? How common are complex motions? | Main paper, Figures 1–3 |
| 6–7 | How does the model predict a path, and how can contact alter it? | Figures 4, 5, and 7 |
| 8 | Does the outer shell on example 638 actually close? | Simulator demo, enlarged final frames |
| 9 | Why does the performance gap widen in simulation? | Table 2, standard setting, shared zero baseline |
| 10–11 | What changes with known part order or without text? | Table 2 and supplementary Figure 2 |
| 12–13 | Can endpoint and full-path errors disagree? Does friction matter? | Supplementary Table 1 and Figures 4 and 5 |
| 14 | How might we locate the first failed step? | Supplementary Figure 5 and a proposed follow-up test |

## Review decisions

- **Slide 8.** A static export could hide the failure by showing the animation’s first frame. Use an informative frame and include a close-up.
- **Slide 9.** The methods differ by 11.78 percentage points in simulation. The 21.07-point drop compares AssemblyDyno with itself across evaluation protocols. The baseline also needs a constructed path, which affects the comparison.
- **Slide 10.** The move from 13.57% to 33.57% uses ground-truth part order. State what extra information the model received.
- **Slide 13.** Preserve the simulator’s gravity and friction settings. A robot operating in the field would need its own evaluation.
