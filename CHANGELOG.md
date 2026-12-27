# Changelog / 更新日志

## v1.2.0 (2026-12-27)

### 中文
- **新增考前 AI 陪学与学习诊断闭环 (`analyze_study_feedback`)**：AI 可解析复习网站导出的进度同步码，结合 `course_data.json` 自动识别“假熟练”陷阱（自评背熟但刷题出错/未校验）、排序最薄弱大纲重点并给出攻克顺序。
- **复习网站新增一键问 AI 与诊断导出**：知识卡片、速记区、熟练度目录与每道题均新增 `🤖 问AI` / `🤖 问AI这题` 按钮；熟练度页与进度弹窗新增 `🩺 复制学习诊断给 AI`。
- **支持无损热更新**：稳定化浏览器本地存储 `STORAGE_KEY`（自动兼容迁移旧版进度），后续让 AI 补充讲解或加题重新打包 HTML 时不会清空已有熟练度与错题本。
- **文档与测试更新**：新增阶段六陪学规范（`SKILL.md` & ChatGPT 指令）、更新双语说明及 8/8 自动化测试。

### English
- **Closed-Loop AI Study Tutor & Diagnostics (`analyze_study_feedback`)**: Added MCP + CLI tool to decode browser progress sync codes against `course_data.json`, surfacing false-confidence traps, weakest high-priority topics, and prioritized review plans.
- **In-App `🤖 Ask AI` & Diagnostics Export**: Added 1-click `🤖 Ask AI` buttons on knowledge cards, Quick Cram items, mastery rows, and practice/exam questions, plus 1-click study diagnostic report export.
- **Lossless Hot-Updates**: Stabilized `STORAGE_KEY` (with automatic legacy migration) so rebuilding a course HTML after adding explanations or questions preserves saved browser mastery and wrong-question history.
- **Docs & Tests**: Added Tutor Mode workflow (`SKILL.md` & ChatGPT instructions), updated bilingual docs, and expanded the automated test suite to 8/8 passing checks.

---

## v1.1.0 (2026-12-26)

### 中文
- 初始公开发布：零第三方依赖 Python 3.9+ 双模引擎（CLI + Stdio MCP），适配 Antigravity、DeepSeek Harness 与 ChatGPT。
- 支持 `重点/` 与 `知识点/` 双文件夹自动识别、由浅入深三步教学卡片、7 种防重叠离线可视化组件、教材印刷级公式排版与代码块/A4 打印支持。
- 支持 10 套卷题库、选择题区分度程序质检、顺序预测出题逻辑、严格重点速记区、全局/局部/划词英汉互译、手机端适配与跨区块记忆。
- 附带 Blackboard Learn Ultra PDF 批量下载助手 (`v3.2`)，支持指定卡片下载与 `%PDF-` 真文件头校验。

### English
- Initial public release: zero-dependency Python 3.9+ dual-mode engine (CLI + Stdio MCP) for Antigravity, DeepSeek Harness, and ChatGPT.
- Added `重点/` & `知识点/` auto-detecting drop folders, 3-step progressive teaching cards, 7 zero-overlap offline visualizers, textbook formula typesetting, fenced code blocks, and A4 print CSS.
- Added 10-paper question bank engine, programmatic MCQ longest-answer-bias auditor, ordered exam paper patterns, highlight-only Quick Cram Sheet, 3-level EN↔ZH translation, mobile-first layout, and cross-tab state memory.
- Included Blackboard Learn Ultra PDF batch downloader (`v3.2`) with specific-card picker and `%PDF-` magic-byte verification.
