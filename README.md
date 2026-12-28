# Dual-Route Academic Deck · 双路线学术演示构建模板

[![Latest Release](https://img.shields.io/badge/Latest-Release-236b50)](https://github.com/R-0xy/dual-route-deck/releases/latest) ![Python + JavaScript](https://img.shields.io/badge/Language-Python%20%2B%20JavaScript-28629a) [![MIT License](https://img.shields.io/badge/License-MIT-555555)](LICENSE)

## Quick Start · 快速开始

[Source archives · 下载源码](https://github.com/R-0xy/dual-route-deck/releases/latest)

After extracting the source ZIP, open [dist/demo-deck.html](dist/demo-deck.html) in a browser. Use → to advance and N to view the speaker notes. Edit [src/deck_data.py](src/deck_data.py) to change the content for both routes.

解压源码后双击 `dist/demo-deck.html`，按 → 推进、N 查看讲稿。也可以直接打开 [8 页完整版](dist/demo-deck-full.pptx) 或 [4 页精简版](dist/demo-deck-short.pptx)。

---

一套面向学术汇报、技术分享与双语课堂的**单一数据源（Single Source of Truth）演示构建模板**：只需在 `src/deck_data.py` 维护一次内容，即可同步产出：

- **单文件零外网依赖 HTML 交互演示**（双击即放，支持键盘步进、双路线切换、原文高亮带读、交互图表与在线编辑导出）
- **原生可编辑 16:9 PowerPoint（`.pptx`）**（含完整版内置 PowerPoint「自定义放映」+ 独立精简版 + 双语演讲者备注）
- **同步 Markdown 逐页讲稿**与 **Windows 友好型离线 ZIP 打包**（UTF-8 BOM + SHA-256 校验）
- **自动化离线回归校验**（Playwright 离线检查 + `python-pptx` 结构核验）

> 附带工具：[tools/docx_academic.py](tools/docx_academic.py) —— 解决 `python-docx` 中文学术报告中英文字体分离与 OOXML 严格节点顺序问题的轻量辅助模块。

## 核心特性

| 能力 | 说明 |
| --- | --- |
| **双演讲路线（Dual Route）** | 一套源码配置 `SHORT_ROUTE`，HTML 底部「⋯ → 演讲路线」一键切换；PPTX 同时生成完整版（内含原生自定义放映）与独立精简版 |
| **完全离线单文件** | HTML 内联全部 CSS、JS、SVG 与 MIT/ISC 可视化库（Anime.js、D3），无任何 CDN 或网络请求 |
| **课堂友好交互** | 固定 16:9 舞台自适应缩放；`←`/`→`/`Space` 先推进页内步骤再翻页；内置原文分步高亮、四层术语词卡、闭环流程动效、D3 参数滑块与计数/比例双视图柱状图 |
| **现场救急能力** | 按 `E` 直接修改页面文字并自动写入 `localStorage`，按 `Ctrl/Cmd + S` 导出修改后的独立离线 HTML |
| **自动化验证** | 校验零控制台报错、零外部 HTTP 请求、零页面溢出、PPTX 16:9 比例、双语备注与自定义放映 XML 完整 |

## 目录结构

```text
dual-route-deck/
├── src/
│   ├── deck_data.py          # 唯一内容数据源（8 页示例 + 4 页精简路线）
│   ├── build_html.py         # 生成单文件离线 HTML、讲稿 Markdown 与 notes.json
│   ├── build_pptx.py         # 从零构建原生可编辑 PPTX（含自定义放映 XML）
│   └── pack_offline.py       # 打包带 SHA-256 清单的离线教室 ZIP
├── assets/                   # 样式、轻量动效层、通用双路线运行时与 vendored 库
├── tests/
│   ├── verify_html.cjs       # Playwright 离线端到端回归测试
│   └── verify_pptx.py        # python-pptx 结构与自定义放映校验
├── tools/
│   └── docx_academic.py      # 中文学术 Word (.docx) OOXML 排版辅助模块
└── docs/
    └── AGENT_WORKFLOW.md     # AI Agent 协作与视觉回归验收最佳实践
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
# 如需运行离线浏览器回归测试（可选）
npm install
npx playwright install chromium
```

### 2. 构建全部产物

```bash
python3 src/build_html.py
python3 src/build_pptx.py
python3 src/pack_offline.py
```

构建完成后，在 `dist/` 中得到：
- `dist/demo-deck.html` — 浏览器双击即可离线放映
- `dist/demo-deck-full.pptx` — 完整 8 页可编辑 PPTX（含原生「自定义放映」）
- `dist/demo-deck-short.pptx` — 独立 4 页精简版 PPTX
- `dist/speaker-notes.md` — 同步逐页双语讲稿
- `dist/classroom-pack.zip` — 带 SHA-256 清单的一键外发离线包

### 3. 运行自动化校验

```bash
python3 tests/verify_pptx.py
node tests/verify_html.cjs
```

## HTML 放映快捷键

| 按键 | 功能 |
| --- | --- |
| `←` `→` / `空格` / `PageUp` `PageDown` | 推进/回退页内步骤并自动跨页衔接 |
| `F` | 进出全屏（全屏时控制条自动隐藏，鼠标移至底部唤出） |
| `N` | 打开 / 关闭当前页中英双语讲稿弹窗 |
| `M` | 开启 / 关闭页面动效 |
| `E` / `Esc` | 进入 / 退出文字编辑模式 |
| `Ctrl/Cmd + S` | 导出含本地修改的新单文件离线 HTML |

## 二次定制

只需编辑 `src/deck_data.py` 中的 `META`、`CHAPTERS`、`SHORT_ROUTE`、`SLIDES` 与各交互数据字典，然后重新运行构建命令即可。

## 许可协议

- 本项目原创代码采用 [MIT License](LICENSE)（Copyright (c) 2026 R-0xy）。
- 第三方内嵌库许可声明见 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)（Anime.js MIT、D3 ISC）。
