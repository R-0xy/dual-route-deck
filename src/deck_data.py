"""Generic 8-slide bilingual academic demo deck (zero course-specific or copyrighted assets)."""
from html import escape

META = {
    "title": "Dual-Route Academic Deck · 演示模板",
    "description": "Single-source offline HTML & native PPTX academic presentation template with dual routes.",
    "presenter": "Presenter · R-0xy",
    "storage_key": "dual-route-deck-demo-v1",
    "export_filename": "dual-route-deck-edited.html",
    "full_label": "完整演示 · 8 页",
    "short_label": "精简路线 · 4 页",
}

CHAPTERS = [
    (2, "背景与结构"),
    (4, "精读与术语"),
    (7, "交互与数据"),
    (8, "总结"),
]

SHORT_ROUTE = [1, 3, 5, 8]


def chapter_for(page: int) -> tuple[int, str]:
    return next((idx, name) for idx, (last, name) in enumerate(CHAPTERS, 1) if page <= last)


READINGS = {
    3: {
        "source": "Sample Technical Excerpt · Passive Voice & Relative Clause",
        "lines": [
            [("The controller ", None), ("was calibrated", 0), (" ", None), ("in a digital twin", 1)],
            [("where the policy adapted", 2), (" ", None), ("through iterative feedback", 3), (".", None)],
        ],
        "labels": ["被动语态", "运行环境", "定语从句", "方法短语"],
        "explanations": [
            "was calibrated：过去时被动语态，突出被校准的对象而非操作者。",
            "in a digital twin：介词短语交代仿真验证环境。",
            "where the policy adapted：where 引导定语从句，修饰前面的环境名词。",
            "through iterative feedback：方式短语，说明策略迭代优化的途径。",
        ],
        "meaning": "该控制器在数字孪生环境中完成校准，并在其中通过迭代反馈实现策略自适应。",
    }
}

CARDS = {
    4: [
        (
            "digital twin",
            "数字孪生",
            "validate a controller in a digital twin",
            "Engineers test edge cases inside a *digital twin* before field deployment.",
        ),
        (
            "closed-loop control",
            "闭环控制",
            "maintain stability via closed-loop control",
            "Sensor feedback enables fast *closed-loop control* under disturbances.",
        ),
        (
            "ablation study",
            "消融实验",
            "quantify each module with an ablation study",
            "An *ablation study* isolates the contribution of each architectural component.",
        ),
    ]
}

FLOW_STEPS = {
    5: [
        {"code": "01", "label": "Sense", "sub": "采集输入", "title": "01 · Sense（采集输入）", "text": "多源传感器同步记录环境状态与系统响应。", "en": "Sensors acquire synchronized measurements from the environment."},
        {"code": "02", "label": "Estimate", "sub": "状态估计", "title": "02 · Estimate（状态估计）", "text": "滤波与融合算法抑制观测噪声并输出实时状态。", "en": "Filtering fuses observations into a clean state estimate."},
        {"code": "03", "label": "Decide", "sub": "策略决策", "title": "03 · Decide（策略决策）", "text": "控制策略将状态映射为可执行指令。", "en": "The policy maps the estimated state to control actions."},
        {"code": "04", "label": "Feedback", "sub": "闭环更新", "title": "04 · Feedback（闭环更新）", "text": "执行结果改变环境状态，新观测立刻驱动下一轮循环。", "en": "New observations close the loop for the next control cycle."},
    ]
}

CHART_DATA = [
    {"name": "Baseline A", "wins": 6, "total": 10},
    {"name": "Baseline B", "wins": 8, "total": 10},
    {"name": "Baseline C", "wins": 9, "total": 10},
]


def rich_example(sentence: str) -> str:
    before, term, after = map(escape, sentence.split("*"))
    return f"{before}<strong>{term}</strong>{after}"


def render_reading(page: int) -> str:
    spec = READINGS[page]
    lines = [
        "".join(escape(w) if k is None else f'<span data-phrase="{k}">{escape(w)}</span>' for w, k in line)
        for line in spec["lines"]
    ]
    keys = "".join(f'<button type="button" data-grammar="{i}" aria-pressed="false">{escape(lbl)}</button>' for i, lbl in enumerate(spec["labels"]))
    return (
        f'<div class="citation"><div class="citation-source">{escape(spec["source"])}</div>'
        f'<blockquote lang="en">{"<br>".join(lines)}</blockquote>'
        f'<div class="grammar-keys">{keys}</div></div>'
        f'<p class="reading-explain" aria-live="polite">{escape(spec["meaning"])}</p>'
    )


def render_cards(page: int) -> str:
    items = []
    for i, (term, cn, phrase, ex) in enumerate(CARDS[page]):
        items.append(
            f'<article class="word-card">'
            f'<button type="button" class="word-title" data-card="{i}" aria-pressed="false"><b data-edit>{escape(term)}</b></button>'
            f'<p class="word-cn" data-edit>{escape(cn)}</p>'
            f'<p class="collocation"><span data-edit>{escape(phrase)}</span></p>'
            f'<p class="example"><small>Example</small><span data-edit>{rich_example(ex)}</span></p>'
            f"</article>"
        )
    return f'<div class="word-grid count-{len(items)}">{"".join(items)}</div>'


def render_flow(page: int) -> str:
    steps = FLOW_STEPS[page]
    nodes = []
    for i, s in enumerate(steps):
        nodes.append(
            f'<button type="button" class="pipe" data-pipe="{i}" aria-pressed="{"true" if i == 0 else "false"}">'
            f'<span>{escape(s["code"])}</span><strong>{escape(s["label"])}</strong><small>{escape(s["sub"])}</small></button>'
        )
    return (
        '<div class="flow-diagram">'
        '<svg class="flow-wires" viewBox="0 0 1720 320" aria-hidden="true">'
        '<defs><marker id="flowArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="14" markerHeight="14" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
        '<path d="M1 1 L9 5 L1 9" fill="none" stroke="#94a3b8" stroke-width="2"/></marker></defs>'
        '<path class="flow-track" d="M355 102 H455" marker-end="url(#flowArrow)"/>'
        '<path class="flow-trace" d="M355 102 H455"/>'
        '<path class="flow-track" d="M810 102 H910" marker-end="url(#flowArrow)"/>'
        '<path class="flow-trace" d="M810 102 H910"/>'
        '<path class="flow-track" d="M1265 102 H1365" marker-end="url(#flowArrow)"/>'
        '<path class="flow-trace" d="M1265 102 H1365"/>'
        '<path class="flow-track" d="M1542 205 V280 Q1542 304 1518 304 H201 Q177 304 177 280 V205" marker-end="url(#flowArrow)"/>'
        '<path class="flow-trace" d="M1542 205 V280 Q1542 304 1518 304 H201 Q177 304 177 280 V205"/>'
        "</svg>"
        f'<div class="pipeline">{"<i>→</i>".join(nodes)}</div>'
        '<div class="loop-line">闭环反馈驱动下一轮迭代</div>'
        "</div>"
        f'<div class="lab-detail" aria-live="polite"><h3 id="flowTitle">{escape(steps[0]["title"])}</h3>'
        f'<p id="flowText">{escape(steps[0]["text"])}</p>'
        f'<p class="muted" id="flowEnglish">{escape(steps[0]["en"])}</p></div>'
        '<div class="btn-row">'
        '<button type="button" class="btn btn--primary" id="flowStep">推进闭环 →</button>'
        '<button type="button" class="btn btn--secondary" id="flowReplay">播放一轮</button>'
        '<button type="button" class="btn btn--secondary" id="flowReset">重置</button>'
        "</div>"
    )


COVER_SVG = """
<svg viewBox="0 0 820 760" width="760" height="700" role="img" aria-label="双路线单源演示架构示意图">
  <rect x="20" y="20" width="780" height="720" rx="20" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>
  <text x="64" y="88" font-family="ui-monospace, monospace" font-size="22" fill="#475569">SINGLE SOURCE ARCHITECTURE</text>
  <rect x="64" y="128" width="692" height="126" rx="14" fill="#eff6ff" stroke="#1e3a8a" stroke-width="2.5"/>
  <text x="98" y="182" font-size="30" font-weight="600" fill="#1e3a8a">src/deck_data.py</text>
  <text x="98" y="224" font-size="23" fill="#475569">Slides · Bilingual Notes · Full &amp; Short Routes</text>
  <path d="M220 254 V328 M410 254 V328 M600 254 V328" stroke="#0d9488" stroke-width="3" stroke-dasharray="8 6"/>
  <rect x="64" y="330" width="212" height="160" rx="12" fill="#f8fafc" stroke="#0d9488" stroke-width="2"/>
  <text x="88" y="388" font-size="26" font-weight="600" fill="#0f172a">HTML Deck</text>
  <text x="88" y="426" font-size="20" fill="#475569">Offline single-file</text>
  <text x="88" y="458" font-size="20" fill="#0d9488">Interactive + Print</text>
  <rect x="304" y="330" width="212" height="160" rx="12" fill="#f8fafc" stroke="#1e3a8a" stroke-width="2"/>
  <text x="328" y="388" font-size="26" font-weight="600" fill="#0f172a">Native PPTX</text>
  <text x="328" y="426" font-size="20" fill="#475569">Editable + Notes</text>
  <text x="328" y="458" font-size="20" fill="#1e3a8a">Custom Short Show</text>
  <rect x="544" y="330" width="212" height="160" rx="12" fill="#f8fafc" stroke="#d97706" stroke-width="2"/>
  <text x="568" y="388" font-size="26" font-weight="600" fill="#0f172a">Notes &amp; ZIP</text>
  <text x="568" y="426" font-size="20" fill="#475569">Markdown Outline</text>
  <text x="568" y="458" font-size="20" fill="#d97706">SHA-256 Verified</text>
  <rect x="64" y="544" width="692" height="148" rx="14" fill="#0f172a"/>
  <text x="98" y="602" font-family="ui-monospace, monospace" font-size="24" fill="#94a3b8">AUTOMATED VERIFICATION</text>
  <text x="98" y="650" font-size="26" fill="#ffffff">Playwright Offline Check  ·  python-pptx Integrity Audit</text>
</svg>
"""

SLIDES = [
    {
        "title": "Dual-Route Deck",
        "cn": "一套数据源，同步产出离线交互 HTML 与原生可编辑 PPTX",
        "kind": "cover",
        "source": "dual-route-deck · MIT License",
        "body": (
            '<div class="cover-copy">'
            '<div class="eyebrow">OPEN-SOURCE PRESENTATION TEMPLATE</div>'
            '<h1 data-edit>Dual-Route<span>Academic Deck</span></h1>'
            '<p class="cover-cn" data-edit>双路线 · 单文件离线交互演示与原生 PPTX 构建模板</p>'
            '<p class="cover-sub" data-edit>Author slides once in Python; ship offline HTML, editable PowerPoint, bilingual notes, and automated checks.</p>'
            f'<p class="cover-presenter" data-edit>{escape(META["presenter"])}</p>'
            '<button type="button" class="btn btn--primary" data-go="2">开始演示 →</button>'
            "</div>"
            f'<div class="cover-art">{COVER_SVG}</div>'
        ),
        "pptx_bullets": [
            "一套 Python 数据源同步生成单文件离线 HTML、原生可编辑 PPTX 与双语讲稿",
            "内置完整版与精简版双演讲路线，一键切换课堂限时节奏",
            "零外网依赖，配套 Playwright 与 python-pptx 自动化回归测试",
        ],
        "note": "欢迎使用 Dual-Route Academic Deck 开源模板。本演示展示了如何用一套结构化源码，同时维护交互式网页幻灯片和可编辑的 PowerPoint 讲义。\n\n转场：先看看这套模板的整体结构与双路线设计。",
        "en": "Welcome to Dual-Route Academic Deck. This template builds an offline interactive HTML presentation and an editable PowerPoint file from a single Python source.",
    },
    {
        "title": "单一数据源与双路线设计",
        "cn": "同一套内容支持完整展开与限时精简两种演讲节奏。",
        "kind": "",
        "source": "Architecture Overview",
        "body": (
            '<div class="split">'
            '<div class="card-box"><span class="eyebrow">01 · Full Route</span>'
            '<h3 data-edit>完整 8 页路线</h3>'
            '<p data-edit>覆盖背景架构、原文精读、术语词卡、闭环交互、参数实验与统计对比，适合深度研讨或课后自学。</p></div>'
            '<div class="card-box"><span class="eyebrow">02 · Short Route</span>'
            '<h3 data-edit>精简 4 页路线</h3>'
            '<p data-edit>按第 1、3、5、8 页直达核心内容；HTML 右下角菜单实时切换，PPTX 内置原生“自定义放映”与独立精简版。</p></div>'
            '</div><p class="takeaway" data-edit>核心原则：只修改源码，不手工修改生成产物，保证所有版本始终同步。</p>'
        ),
        "pptx_bullets": [
            "完整路线（8 页）：覆盖全部原理、交互示例与数据对比",
            "精简路线（第 1、3、5、8 页）：直达核心结论，适配限时课堂汇报",
            "HTML 支持底部菜单实时切换路线；PPTX 内置自定义放映与独立精简文件",
        ],
        "note": "在实际汇报中，往往既有完整答辩版需求，也有 5–10 分钟精简版需求。通过配置 SHORT_ROUTE 数组，可以避免维护两份割裂的文稿。\n\n转场：接下来演示学术汇报中最常用的英文原文分步带读页面。",
        "en": "By defining a short route in code, presenters can switch cleanly between a full deep-dive and a time-boxed talk without maintaining duplicate decks.",
    },
    {
        "title": "原文分步带读组件",
        "cn": "键盘左右键按序聚焦句法短语，同步更新底部解析。",
        "kind": "",
        "source": "Interactive Close-Reading Component",
        "body": render_reading(3) + '<p class="takeaway" data-edit>按右方向键或点击标签，依次聚焦四个句法结构。</p>',
        "pptx_bullets": [
            '原文："The controller was calibrated in a digital twin where the policy adapted through iterative feedback."',
            "was calibrated：过去时被动语态，突出系统对象",
            "in a digital twin / where … / through iterative feedback：交代环境与方法",
        ],
        "note": "这一页演示了原文带读组件。在 HTML 放映时，按右方向键会先依次高亮四个短语，全部讲完后自动进入下一页。\n\n转场：读完例句后，我们看三栏术语词卡组件。",
        "en": "This close-reading slide highlights four grammatical structures one step at a time using standard arrow keys before advancing to the next slide.",
    },
    {
        "title": "四层术语词卡组件",
        "cn": "英文术语、中文释义、高频搭配与语境例句一目了然。",
        "kind": "",
        "source": "Vocabulary Card Grid",
        "body": render_cards(4) + '<p class="takeaway" data-edit>点击任意词卡或按方向键，可逐卡高亮方便课堂领读。</p>',
        "pptx_bullets": [
            "digital twin（数字孪生）— validate a controller in a digital twin",
            "closed-loop control（闭环控制）— maintain stability via closed-loop control",
            "ablation study（消融实验）— quantify each module with an ablation study",
        ],
        "note": "词卡组件将术语、中文含义、常见搭配和完整例句分成四层排版，既适合专业英语教学，也适合技术概念科普。\n\n转场：下面看交互式闭环流程图组件。",
        "en": "Each vocabulary card layers the term, translation, domain collocation, and an in-context example sentence for crisp classroom delivery.",
    },
    {
        "title": "交互式系统闭环图",
        "cn": "支持手动步进、一键自动播放一轮与重置讲解。",
        "kind": "",
        "source": "SVG Causal Trace Diagram",
        "body": render_flow(5),
        "pptx_bullets": [
            "01 Sense：多源传感器同步采集环境状态与系统响应",
            "02 Estimate：滤波融合抑制观测噪声并输出实时状态",
            "03 Decide：控制策略将状态映射为可执行指令",
            "04 Feedback：执行结果产生新观测，形成实时闭环",
        ],
        "note": "流程闭环图在静态状态下依然完整可读；放映时按右键或点击“播放一轮”，会沿矢量路径逐段点亮因果流向。\n\n转场：再看一个带滑块的参数扰动与校准示意实验。",
        "en": "The closed-loop diagram remains completely readable at rest and animates causal signal paths step by step during live delivery.",
    },
    {
        "title": "参数扰动与校准实验",
        "cn": "拖动滑块观察误差偏离，点击校准演示误差收敛。",
        "kind": "",
        "source": "D3 + Anime.js Interactive Lab",
        "body": (
            '<div class="gap-lab">'
            '<div><svg id="gapSvg" viewBox="0 0 1040 460" role="img" aria-label="基准曲线与扰动校准对比">'
            '<path id="idealPath" d="M70 310 C250 310 240 120 490 120 S740 310 960 220" fill="none" stroke="#94a3b8" stroke-width="6" stroke-dasharray="12 12"/>'
            '<path id="realPath" fill="none" stroke="#0d9488" stroke-width="7"/>'
            '<text x="70" y="416">灰色虚线：基准轨迹　青色实线：扰动与校准轨迹</text></svg></div>'
            '<div><h3 id="gapTitle">1 · 基准曲线</h3>'
            '<p id="gapCaption">灰色虚线表示理想模型给出的基准轨迹。</p>'
            '<label for="noise">扰动强度　<output id="noiseValue">0</output> / 100</label>'
            '<input id="noise" type="range" min="0" max="100" value="0">'
            '<button type="button" class="btn btn--secondary" id="calibrate" aria-pressed="false">开启参数校正</button>'
            '<p class="muted" data-edit>支持键盘步进自动切换三阶段状态，也可现场自由拖动滑块。</p></div></div>'
        ),
        "pptx_bullets": [
            "阶段 1（基准曲线）：理想模型生成的参考轨迹",
            "阶段 2（扰动偏差）：传感器噪声与外部扰动导致实际路径偏离",
            "阶段 3（校准收敛）：引入实测残差拟合后，轨迹误差显著收窄",
        ],
        "note": "对于需要解释数学直觉或工程误差的页面，内嵌离线 D3 曲线组件可以让听众当场看到参数变化的效果。\n\n转场：接着看可切换统计视图的数据柱状图。",
        "en": "An offline D3 curve lets the presenter adjust disturbance amplitude live and toggle calibration on stage.",
    },
    {
        "title": "双视图交互对比图表",
        "cn": "一键在“原始计数”与“百分比”之间平滑切换。",
        "kind": "",
        "source": "D3 Responsive Data View",
        "body": (
            '<div class="results">'
            '<div><div class="btn-row">'
            '<button type="button" class="btn btn--primary" data-chart="count" aria-pressed="true">按计数查看</button>'
            '<button type="button" class="btn btn--secondary" data-chart="percent" aria-pressed="false">按比例查看</button>'
            '</div><svg id="resultsChart" viewBox="0 0 1100 450" role="img" aria-label="三组基线对比图"></svg></div>'
            '<div class="result-summary">'
            '<strong class="score-count" data-edit>23 / 30</strong>'
            '<strong class="score-share" hidden>76.7%</strong>'
            '<div class="score-strip" aria-hidden="true"></div>'
            '<small class="score-key">每格代表 1 次独立评测 · 共 30 组</small>'
            '<p data-edit>跨三组基线均实现稳定领先</p>'
            '<p class="muted" data-edit>PPTX 版本同步生成原生可编辑表格与柱状图，不依赖截图粘贴。</p></div></div>'
        ),
        "pptx_bullets": [
            "Baseline A：6 / 10（60.0%）",
            "Baseline B：8 / 10（80.0%）",
            "Baseline C：9 / 10（90.0%）",
            "总计：23 / 30（76.7%）",
        ],
        "note": "图表页同时支持按绝对次数和按百分比两种视角切换，右侧点阵条直观展示总样本分布。\n\n转场：最后做个简短总结。",
        "en": "The results view toggles cleanly between raw counts and percentages while summarizing all 30 trials in a compact unit strip.",
    },
    {
        "title": "模板核心优势与快速开始",
        "cn": "修改 src/deck_data.py，一行命令重新生成全部交付物。",
        "kind": "",
        "source": "dual-route-deck · Summary",
        "body": (
            '<div class="closing-text">'
            '<p data-edit>纯本地单文件 HTML：零网络依赖，教室电脑双击即放。</p>'
            '<p data-edit>同步产出原生 PPTX 与 Markdown 讲稿：满足提交与二次编辑。</p>'
            '<p data-edit>自动化回归测试护航：杜绝排版溢出与外链泄露。</p></div>'
            '<div class="closing-bottom">'
            '<div class="closing-terms" data-edit>快捷键：← / → 步进 · F 全屏 · N 讲稿 · E 编辑 · Ctrl/Cmd+S 导出</div>'
            '<span class="thanks" data-edit>谢谢 · Thank you</span></div>'
        ),
        "pptx_bullets": [
            "纯本地单文件 HTML：零网络依赖，双击即可放映",
            "原生可编辑 PPTX + Markdown 讲稿：双路线同步维护",
            "Playwright 离线检查 + python-pptx 结构核验，保障交付质量",
        ],
        "note": "以上就是 Dual-Route Academic Deck 的全部核心组件演示。直接编辑 src/deck_data.py 即可快速套用到你自己的学术汇报或课程演讲中。",
        "en": "Edit src/deck_data.py and run the build scripts to regenerate the offline HTML deck, native PowerPoint files, and bilingual notes in one pass.",
    },
]

SHORT_BRIDGES = {
    1: ("下面直接进入精简路线：依次体验原文带读、闭环交互与总结。", "Let us walk through the 4-slide short route: close reading, flow diagram, and summary."),
    3: ("看完了原文分步带读，接着体验交互式系统闭环图。", "With close reading covered, let us step through the interactive closed-loop diagram."),
    5: ("最后用一页回顾本模板的核心能力与快捷键。", "Finally, let us wrap up with the template capabilities and shortcuts."),
    8: ("", ""),
}
