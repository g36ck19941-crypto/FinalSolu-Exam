<div align="center">
  <img src="./assets/logo.svg" alt="FinalSolu-Exam Logo" width="96" height="96" />
  <h1>FinalSolu-Exam</h1>
  <p><strong>跨平台 AI 大学专业课期末复习软件生成器（零依赖 · 离线单文件 · PC/手机双端自适应）</strong></p>

  <p>
    <a href="./README.md">English</a> | <strong>简体中文</strong> | <a href="./CHANGELOG.md">更新日志</a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/依赖-零第三方依赖%20(Python%203.9%2B%20标准库)-10B981?style=flat-square" alt="Zero Dependencies" />
    <img src="https://img.shields.io/badge/支持平台-Antigravity%20%7C%20DeepSeek%20Harness%20%7C%20ChatGPT-4F46E5?style=flat-square" alt="Platforms" />
    <img src="https://img.shields.io/badge/产物形态-离线单文件%20HTML%20(PC%20%26%20手机)-0EA5E9?style=flat-square" alt="Single-File HTML" />
    <img src="https://img.shields.io/badge/License-MIT-64748B?style=flat-square" alt="MIT License" />
  </p>
</div>

---

## 项目简介

**FinalSolu-Exam** 是一款超轻量（核心仅 ~220 KB、**0 第三方依赖**）的 AI 插件、跨平台 Skill 与 **CLI + 零依赖 Stdio MCP 双模引擎**。它能规范并驱动 AI 在单一聊天窗口内，将学生上传的专业课课件、PDF、笔记或考试大纲，流水线化地加工成一款**专属于这门课、可离线运行、PC 与手机端原生自适应**的期末复习软件（`<课程名>_期末复习软件.html`）。

通过将**确定性的复习软件前端引擎**与**结构化课程 JSON 数据**彻底解耦，并配合程序硬校验机制，有效根治大模型直接手写代码时的截断、漏章、少题、以及“最长选项=正确答案”等常见问题。

> 详细保姆级使用教程另见：[操作手册.md](./操作手册.md)

---

## 核心特性

### 1. 免提问双文件夹自动识别 + 四分支智能流水线
项目内置 **`重点/`** 与 **`知识点/`** 两个专属投放文件夹，学生拖入文件后 AI 调用 `scan_input_folders` 自动识别资料形态（并自动校验 `.pdf` 文件头排查假网页壳）：
* **双源融合模式（`重点/` + `知识点/` 均有文件，`full_plus_outline`）**：以重点为锚点在完整课件中标出 **`🔥 大纲重点`**，完整保留非重点内容供查阅，对大纲缺口自动联网补全，并将 70%~80% 的题库配额倾斜至重点考点。
* **全量知识模式（仅 `知识点/` 有文件，`full`）**：全量梳理全部章节，结合院校/区域风格参考与自定义题型结构出题，严禁超纲。
* **带正文重点模式（仅 `重点/` 有详细重点，`highlights`）**：全量整理重点并补足 10 套卷不超纲题库。
* **纯大纲联网补全模式（仅 `重点/` 有大纲条目，`outline_only`）**：自动联网检索大纲条目对应的权威高校知识点、经典期末真题（`🌐 联网经典题`）与标准化解题套路，严格不超纲。

### 2. 区块一 · 可视化知识库 & 考前知识速记区
* **由浅入深三步教学卡片**：每个小点均按 **`🌱 新手形象入门（白话类比秒懂）`** → **`📘 核心知识递进`**（附 **`📑 对应原课程 PPT/讲义出处`**）→ **`📐 印刷级公式`** → **`⚡ 速记口诀`** → **`🧭 解题套路`** → **`⚠️ 高频易错坑`** 呈现。
* **7 种零重叠离线可视化组件**：思维导图（`mindmap`）、流程图（`flowchart`）、对比表（`comparison_table`）、步骤拆解（`timeline`）、**动态分步演示（`animation_steps`）**、速记闪卡（`cards`）与自定义 `svg`——内置中英文像素级测宽、自动折行、动态间距与非穿透布线引擎（边标签带白底保护，杜绝文字与图线重叠），支持全屏缩放。
* **离线“教材印刷级”公式引擎**：零外网依赖，支持嵌套 `\frac` 上下真分式、完整多字符下标（`N_total`）、堆叠上下限大运算符（`\sum`、`\prod`、`\arg\max`）及逻辑/描述逻辑符号（`∀, ∃, ⊑, ⊓, ⊨, 𝒜ℒ𝒞`），甚至能将裸写的 `P(c) = N_c / N_total` 和 `ĉ = argmax_c [ P(c) · ∏_i P(w_i | c) ]` 自动升级为规范印刷排版。
* **⚡ 考前知识速记区（`知识速记区`）**：**严格只收录「重点」覆盖的小知识点与重点公式**（仅课件里出现而重点未覆盖的内容自动排除），搭配背诵遮罩实现考前一屏冲刺。
* **双因子加权熟练度看板（默认 40% 自评 + 60% 刷题正确率）**：支持对大章 / 大点 / 小点弹窗确认“已熟练”，**仅当加权分满 100% 时才点亮「✓ 完全熟练」**。

### 3. 区块二 · 10 套卷题库 & 选择题区分度程序质检
* **程序级防盲猜质检**：`exam_tool.py` 自动审计所有选择题的「最长选项=正确答案」比例与 A/B/C/D 分布，超标直接拦截严格打包，强制 AI 写出长度均衡、具有真实混淆度的干扰项。
* **顺序预测模拟出题逻辑（`paper_patterns`）**：基于题型分布与重点推演 2~4 套按题号顺序的真实命题逻辑，模拟试卷大厅支持任选预测逻辑、随机套用逻辑或经典全题库纯随机组卷。
* **分模块刷题与采分点自评**：客观题自动判分；名词解释与主观题拆解为**采分点勾选框**，答题结果实时联动更新知识库熟练度与错题本。

### 4. 全局 + 局部英汉互译 & 手机端深度适配
* **三层英汉互译**：顶部栏全局切换 **`EN / 双语 / 中文`**（全面覆盖正文、题目、**对比表、思维导图、流程图、时间线、闪卡及速记区公式**）；每张卡片/图表/公式/题目自带独立 **`🌐 译`** 局部按钮；支持任意划词翻译（离线课程术语库 + 在线兜底）。
* **手机端原生体验 & 跨区块记忆**：两行清爽移动端顶栏、下拉框防撑爆锁宽、底部 4 Tab 固定导航栏；跨区块自动记忆各页滚动高度、按筛选条件独立记忆某小点刷题进度、未交卷模拟卷断点续做；兼容安卓本地文件 `window.name` 存储兜底，并提供**一键复制/粘贴「进度同步码」**实现电脑与手机进度互通。

### 5. 闭环考前 AI 陪学与学习诊断（`analyze_study_feedback`）
* **卡片/题目一键「🤖 问AI」**：知识库卡片、知识速记区、熟练度目录、模拟卷与刷题区的每一条都内置 **`🤖 问AI` / `🤖 问AI这题`** 按钮，点击自动复制附带课程名、考点/题号 ID、原课件出处、当前加权熟练度及作答对比的精准提问单，直接粘贴回聊天窗让 AI 换更通俗的类比讲透。
* **一键「🩺 复制学习诊断给 AI」**：在「📊 熟练度」页或「☁️ 进度」弹窗一键导出学习诊断报告与 `SYNC_CODE` 同步码，粘贴给 AI 后自动调用 **`analyze_study_feedback`** 结合 `course_data.json` 精准揪出**“假熟练”陷阱**（自评背熟但刷题出错/未校验）、排序最薄弱大纲重点，并支持将新讲解/变式题**无损热更新**回 HTML（稳定 `STORAGE_KEY` 自动兼容旧进度，绝不丢失已有熟练度）。

### 6. 附加福利：Blackboard Learn Ultra 课程 PDF 批量下载助手（`v3.2`）
* 位于 [tools/blackboard_helper.html](./tools/blackboard_helper.html) 与 [tools/bb_pdf_downloader.js](./tools/bb_pdf_downloader.js)。
* 专为已登录的 Blackboard Learn Ultra 课程页（如阿伯丁大学 MyAberdeen）打造：支持大页面直接选课、**🎯 点选指定展开卡片只下该卡片 PDF**、自动展开与递归穿透、默认屏蔽冗余 WebDAV 直链，以及保存前强制校验 **`%PDF-` 文件头**彻底杜绝 97KB 假网页壳。

---

## 目录结构

```text
FinalSolu-Exam/
├── README.md                        # 英文主文档（默认）
├── README.zh-CN.md                  # 简体中文文档（本文件）
├── 操作手册.md                       # 保姆级中文操作手册
├── plugin.json                      # Antigravity 插件清单
├── mcp_config.example.json          # MCP 配置示例（本地配置由 setup.py 自动生成）
├── setup.py / setup.bat / setup.sh  # 一键自识别绝对路径、配置三端与安装插件
├── 重点/                             # 投放期末重点、考试大纲、题型结构
├── 知识点/                           # 投放全部课件 PDF、讲义、Blackboard 下载资料
├── assets/logo.svg                  # 插件图标
├── core/
│   ├── exam_tool.py                 # 核心双模引擎（CLI + 零依赖 Stdio MCP + 质检 + 编译器）
│   └── app_template.html            # PC/手机双端自适应单文件复习软件运行时
├── skills/
│   ├── final-exam-builder/SKILL.md  # 跨平台期末复习软件制作协议
│   └── blackboard-pdf-fetcher/SKILL.md # Blackboard PDF 批量获取联动技能
├── tools/
│   ├── bb_pdf_downloader.js         # Blackboard Ultra 课程 PDF 批量下载器（v3.2）
│   └── blackboard_helper.html       # 浏览器书签一键安装页与 F12 脚本复制页
├── adapters/
│   ├── dsh/README_DSH.md            # DeepSeek Harness 接入指南
│   └── chatgpt/                     # ChatGPT Custom GPT / Project 指令与说明
└── tests/
    └── test_pipeline.py             # 8 项全流程自动化测试（CLI / MCP / 质检 / 公式图谱 / AI 学习诊断）
```

---

## 快速安装与三端配置

> **运行前提**：仅需系统自带 Python 3.9+（**无需 `pip install` 或 `npm install`**）。

### 1. Antigravity（推荐，一键自动识别路径安装）
下载或克隆本项目后，在项目根目录执行：
```bash
python setup.py --install-antigravity
```
脚本会自动识别当前目录与 Python 绝对路径，将插件同步到 `~/.gemini/config/plugins/finalsolu-exam`，并自动把 `FINALSOLU_WORKSPACE_ROOT` 指向你本地的 `重点/` 和 `知识点/` 目录。刷新或重启一次 Antigravity 即可生效。

### 2. DeepSeek Harness (DSH)
```bash
python setup.py
```
然后参考 [adapters/dsh/README_DSH.md](./adapters/dsh/README_DSH.md)，将自动生成的 `adapters/dsh/cordis.patch.yml` 合并到你的 DSH Profile 配置中即可。

### 3. ChatGPT（Custom GPT / Projects + 代码解释器）
运行 `python setup.py` 自动打包生成 `dist/chatgpt-pack/`（与 `dist/chatgpt-pack.zip`），按 [adapters/chatgpt/README_CHATGPT.md](./adapters/chatgpt/README_CHATGPT.md) 操作：
1. 复制粘贴 `CHATGPT_INSTRUCTIONS.md` 中的指令；
2. 开启 **Code Interpreter（代码解释器）** 与 **Web Search（联网搜索）**；
3. 上传 `exam_tool.py` 和 `app_template.html` 到 Knowledge 即可使用。

### 迁移到新目录或新电脑
直接把整个 `FinalSolu-Exam` 文件夹拷到任意新路径，运行一次 `python setup.py --install-antigravity`（Windows 可双击 `setup.bat`，macOS/Linux 运行 `bash setup.sh`），1 秒内自动重绑全部绝对路径。

---

## 使用流程

1. **（可选）用书签批量下载 Blackboard 课程 PDF**：双击打开 `tools/blackboard_helper.html`，将书签按钮拖到浏览器书签栏，在已登录的 Blackboard 课程页点击即可校验并批量下载真实 PDF（支持「🎯 指定卡片」精准下载）。
2. **投放资料**：将完整课件放入 `知识点/`，将期末重点/大纲放入 `重点/`。
3. **新开一个 AI 聊天窗发送一句话**：
   > 「请使用 **final-exam-builder**，资料我已经放进「重点」和「知识点」文件夹了，直接扫描识别并帮我制作期末复习软件。」
4. **打开开刷**：电脑双击生成的 `<课程名>_期末复习软件.html` 即可离线使用；发到手机用系统浏览器打开自动切换底部 4 Tab 手机端布局，右上角「☁️ 进度」可一键复制同步码实现双端互通。
5. **随时唤起 AI 一对一陪学**：遇到没听懂的知识点或错题，直接点卡片右上角 **「🤖 问AI」**，或在熟练度页点 **「🩺 复制学习诊断给 AI」** 粘贴发给 AI，它会结合你的实时熟练度与大纲重点做薄弱点体检、由浅入深重讲，并可无损热更新你的复习软件。

---

## 运行自动化测试

```bash
python tests/test_pipeline.py
```

---

## 开源协议

[MIT License](./LICENSE)
