# Dual-Route Academic Deck · 演示模板 · 逐页讲稿

- 完整路线：共 8 页
- 精简路线：第 1, 3, 5, 8 页（共 4 页）

## 第 1 页 · Dual-Route Deck（精简路线核心页）

**页面要点：** 一套数据源，同步产出离线交互 HTML 与原生可编辑 PPTX

**中文讲述：** 欢迎使用 Dual-Route Academic Deck 开源模板。本演示展示了如何用一套结构化源码，同时维护交互式网页幻灯片和可编辑的 PowerPoint 讲义。

**英文口述：** Welcome to Dual-Route Academic Deck. This template builds an offline interactive HTML presentation and an editable PowerPoint file from a single Python source.

**完整路线转场：** 先看看这套模板的整体结构与双路线设计。

**精简路线转场：** 下面直接进入精简路线：依次体验原文带读、闭环交互与总结。 Let us walk through the 4-slide short route: close reading, flow diagram, and summary.

## 第 2 页 · 单一数据源与双路线设计（完整路线扩展页）

**页面要点：** 同一套内容支持完整展开与限时精简两种演讲节奏。

**中文讲述：** 在实际汇报中，往往既有完整答辩版需求，也有 5–10 分钟精简版需求。通过配置 SHORT_ROUTE 数组，可以避免维护两份割裂的文稿。

**英文口述：** By defining a short route in code, presenters can switch cleanly between a full deep-dive and a time-boxed talk without maintaining duplicate decks.

**完整路线转场：** 接下来演示学术汇报中最常用的英文原文分步带读页面。

## 第 3 页 · 原文分步带读组件（精简路线核心页）

**页面要点：** 键盘左右键按序聚焦句法短语，同步更新底部解析。

**中文讲述：** 这一页演示了原文带读组件。在 HTML 放映时，按右方向键会先依次高亮四个短语，全部讲完后自动进入下一页。

**英文口述：** This close-reading slide highlights four grammatical structures one step at a time using standard arrow keys before advancing to the next slide.

**完整路线转场：** 读完例句后，我们看三栏术语词卡组件。

**精简路线转场：** 看完了原文分步带读，接着体验交互式系统闭环图。 With close reading covered, let us step through the interactive closed-loop diagram.

## 第 4 页 · 四层术语词卡组件（完整路线扩展页）

**页面要点：** 英文术语、中文释义、高频搭配与语境例句一目了然。

**中文讲述：** 词卡组件将术语、中文含义、常见搭配和完整例句分成四层排版，既适合专业英语教学，也适合技术概念科普。

**英文口述：** Each vocabulary card layers the term, translation, domain collocation, and an in-context example sentence for crisp classroom delivery.

| 英文术语 | 中文释义 | 常用搭配 | 例句 |
| --- | --- | --- | --- |
| **digital twin** | 数字孪生 | validate a controller in a digital twin | Engineers test edge cases inside a **digital twin** before field deployment. |
| **closed-loop control** | 闭环控制 | maintain stability via closed-loop control | Sensor feedback enables fast **closed-loop control** under disturbances. |
| **ablation study** | 消融实验 | quantify each module with an ablation study | An **ablation study** isolates the contribution of each architectural component. |

**完整路线转场：** 下面看交互式闭环流程图组件。

## 第 5 页 · 交互式系统闭环图（精简路线核心页）

**页面要点：** 支持手动步进、一键自动播放一轮与重置讲解。

**中文讲述：** 流程闭环图在静态状态下依然完整可读；放映时按右键或点击“播放一轮”，会沿矢量路径逐段点亮因果流向。

**英文口述：** The closed-loop diagram remains completely readable at rest and animates causal signal paths step by step during live delivery.

**完整路线转场：** 再看一个带滑块的参数扰动与校准示意实验。

**精简路线转场：** 最后用一页回顾本模板的核心能力与快捷键。 Finally, let us wrap up with the template capabilities and shortcuts.

## 第 6 页 · 参数扰动与校准实验（完整路线扩展页）

**页面要点：** 拖动滑块观察误差偏离，点击校准演示误差收敛。

**中文讲述：** 对于需要解释数学直觉或工程误差的页面，内嵌离线 D3 曲线组件可以让听众当场看到参数变化的效果。

**英文口述：** An offline D3 curve lets the presenter adjust disturbance amplitude live and toggle calibration on stage.

**完整路线转场：** 接着看可切换统计视图的数据柱状图。

## 第 7 页 · 双视图交互对比图表（完整路线扩展页）

**页面要点：** 一键在“原始计数”与“百分比”之间平滑切换。

**中文讲述：** 图表页同时支持按绝对次数和按百分比两种视角切换，右侧点阵条直观展示总样本分布。

**英文口述：** The results view toggles cleanly between raw counts and percentages while summarizing all 30 trials in a compact unit strip.

**完整路线转场：** 最后做个简短总结。

## 第 8 页 · 模板核心优势与快速开始（精简路线核心页）

**页面要点：** 修改 src/deck_data.py，一行命令重新生成全部交付物。

**中文讲述：** 以上就是 Dual-Route Academic Deck 的全部核心组件演示。直接编辑 src/deck_data.py 即可快速套用到你自己的学术汇报或课程演讲中。

**英文口述：** Edit src/deck_data.py and run the build scripts to regenerate the offline HTML deck, native PowerPoint files, and bilingual notes in one pass.
