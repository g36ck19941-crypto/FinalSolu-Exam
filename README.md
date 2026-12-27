<div align="center">
  <img src="./assets/logo.svg" alt="FinalSolu-Exam Logo" width="96" height="96" />
  <h1>FinalSolu-Exam</h1>
  <p><strong>Cross-Platform AI Meta-Tool for Building Offline, Visual, PC & Mobile Final-Exam Review Software</strong></p>

  <p>
    <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a> | <a href="./CHANGELOG.md">Changelog</a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Dependencies-Zero%20(Python%203.9%2B%20Stdlib)-10B981?style=flat-square" alt="Zero Dependencies" />
    <img src="https://img.shields.io/badge/Platforms-Antigravity%20%7C%20DeepSeek%20Harness%20%7C%20ChatGPT-4F46E5?style=flat-square" alt="Platforms" />
    <img src="https://img.shields.io/badge/Output-Single--File%20Offline%20HTML%20(PC%20%26%20Mobile)-0EA5E9?style=flat-square" alt="Single-File HTML" />
    <img src="https://img.shields.io/badge/License-MIT-64748B?style=flat-square" alt="MIT License" />
  </p>
</div>

---

## What is FinalSolu-Exam?

**FinalSolu-Exam** is an ultra-lightweight (~220 KB, zero third-party dependencies) AI plugin, Skill, and dual-mode **CLI + Stdio MCP** toolkit. It guides an AI agent inside a single chat window to transform any university course's messy slides, PDFs, notes, or exam syllabus into a **dedicated, self-contained, offline-ready final-exam review web app** (`<Course>_期末复习软件.html`) that runs natively on both **desktop and mobile browsers**.

Instead of letting an LLM write fragile monolithic code from scratch (which truncates or drops questions), FinalSolu-Exam strictly **decouples the deterministic review-app runtime from structured course JSON data**, enforcing programmatic validation on syllabus coverage, 10-paper question bank volume, knowledge-point bindings, and multiple-choice distractor quality.

---

## Key Features

### 1. Zero-Friction Drop Folders & 4-Branch Smart Intake
Simply drop your files into the built-in folders and tell the AI to start — `scan_input_folders` auto-detects the mode (and checks `.pdf` magic bytes to flag corrupted HTML shells):
* **`知识点/` + `重点/` (`full_plus_outline`)**: Anchors highlights (`🔥 High Priority`) onto full course slides, keeps all non-highlight content for reference, fills any syllabus gaps via web search, and allocates 70–80% of practice questions to high-priority exam topics.
* **`知识点/` only (`full`)**: Full-course extraction with optional university/region style reference and custom exam blueprint.
* **`重点/` only — detailed notes (`highlights`)**: Structured organization & 10-paper in-syllabus question bank.
* **`重点/` only — syllabus outline without details (`outline_only`)**: Automatically web-searches authoritative university explanations, classic exam questions (`🌐 Web Classic`), and step-by-step `solution_method` templates strictly scoped to the outline.

### 2. Zone 1 — Visual Knowledge Base & Quick Cram Sheet
* **Progressive 3-Step Pedagogy (Beginner → Exam-Ready)**: Every leaf point follows `🌱 Beginner Intuition (analogy)` → `📘 Structured Core Content` (with `📑 Original Slide/PPT Source Ref`) → `📐 Textbook Formulas` → `⚡ Memory Hooks` → `🧭 Solution Methods` → `⚠️ Exam Traps`.
* **7 Zero-Overlap Offline Visualizers**: `mindmap`, `flowchart`, `comparison_table`, `timeline` / `steps`, interactive `animation_steps`, `cards` (flashcards), and custom `svg` — powered by accurate CJK/ASCII width measurement, auto line-wrapping, dynamic spacing, and non-overlapping edge routing with full-screen zoom.
* **Offline Textbook Formula Typesetter**: Automatically formats LaTeX (`\frac`, nested braces, `\sum` / `\prod` / `\arg\max` stacked limits, logic & Description Logic symbols like `∀, ∃, ⊑, ⊓, ⊨, 𝒜ℒ𝒞`) and even upgrades raw ASCII expressions like `P(c) = N_c / N_total` or `ĉ = argmax_c [ P(c) · ∏_i P(w_i | c) ]` into crisp printed vertical fractions and subscripts.
* **⚡ Quick Cram Sheet (`知识速记区`)**: Strictly scoped to **highlight-covered points & formulas only** (excluding non-highlight courseware filler), built for rapid pre-exam revision with Blur-to-Recite mask.
* **Weighted Mastery Feedback System (Default 40% Self-Check + 60% Quiz Accuracy)**: Students can confirm mastery at Chapter, Topic, or Sub-point level; **only hitting 100% combined weighted score** unlocks the emerald **"Fully Mastered"** badge.

### 3. Zone 2 — 10-Paper Practice Engine & Quality Auditor
* **Programmatic MCQ Quality Audit**: Built-in `mcq_quality_audit` detects and rejects **"longest option = correct answer"** bias and A/B/C/D skew, forcing balanced, high-plausibility distractors.
* **Ordered Exam Paper Patterns (`paper_patterns`)**: Predicts 2–4 realistic exam blueprints in actual question-number order based on highlights & question-type structure, plus classic random assembly and weak/wrong-question prioritization.
* **Module Drilling & Rubric Self-Grading**: Auto-grades objective questions (`single_choice`, `multiple_choice`, `true_false`, `fill_blank`); provides **interactive Scoring-Point Checklists** for term definitions and subjective/analytical questions — every attempt updates Zone 1 weighted mastery in real time.

### 4. Global + Partial EN ↔ ZH Translation & Seamless Mobile Experience
* **3-Level Bilingual Support**: Global switcher (`EN` / `Bilingual` / `中文`) across all text, **tables, mindmaps, flowcharts, timelines, flashcards, and Quick Cram Sheet formulas**; per-card & per-question `🌐 译` local toggle; and drag-select popover translation (offline course glossary + online fallback).
* **Mobile-First Responsive UI & Persistent Memory**: Clean 2-row mobile header, zero horizontal overflow, fixed 4-tab bottom bar, per-tab/per-chapter scroll memory, per-filter drill position memory, in-progress mock exam recovery, `localStorage` + `window.name` fallback (for Android `content://` viewers), and **1-click Progress Sync Code** between PC and phone.

### 5. Closed-Loop AI Study Tutor & Feedback Diagnostics (`analyze_study_feedback`)
* **1-Click `🤖 Ask AI` Context Cards**: Every knowledge point card, Quick Cram item, mastery row, mock-exam question, and drill question includes a **`🤖 问AI` / `🤖 问AI这题`** button that copies a structured prompt carrying the course name, `kp_id`/`qid`, `source_ref`, your live weighted mastery score, and your answer vs. rubric.
* **1-Click `🩺 Export Study Diagnostics for AI`**: Inside the Mastery Dashboard and Sync Modal, export a compact diagnostic summary + `SYNC_CODE`. Paste it back into Antigravity, ChatGPT, or DeepSeek — the AI calls **`analyze_study_feedback`** to cross-reference your live progress against `course_data.json`, pinpoint **False-Confidence Traps** (self-confirmed yet failing quizzes or unverified high-priority topics), rank your weakest exam highlights, tutor you 1-on-1 with fresh analogies & quick-check questions, and even **hot-update your HTML review app without wiping saved progress** (thanks to a stable `STORAGE_KEY` with automatic legacy migration).

### 6. Bonus Tool: Blackboard Learn Ultra PDF Batch Downloader (`v3.2`)
* Located in [tools/blackboard_helper.html](./tools/blackboard_helper.html) & [tools/bb_pdf_downloader.js](./tools/bb_pdf_downloader.js).
* Designed for authenticated Blackboard Learn Ultra course pages (e.g., University of Aberdeen MyAberdeen). Features multi-course dropdown, **🎯 Pick Specific Expanded Card**, recursive folder/document traversal, default redundant WebDAV filtering, and **strict `%PDF-` binary magic-byte verification** so it never saves broken HTML preview shells.

---

## Project Structure

```text
FinalSolu-Exam/
├── README.md                        # English documentation (default)
├── README.zh-CN.md                  # 简体中文文档
├── 操作手册.md                       # Step-by-step Chinese user manual
├── plugin.json                      # Antigravity plugin manifest
├── mcp_config.example.json          # Example MCP config (auto-generated locally by setup.py)
├── setup.py / setup.bat / setup.sh  # Auto-detects absolute paths & configures all 3 platforms
├── 重点/                             # Drop exam highlights / syllabus outlines here
├── 知识点/                           # Drop full lecture PDFs / slides / notes here
├── assets/logo.svg                  # Plugin icon
├── core/
│   ├── exam_tool.py                 # Dual-mode engine: CLI + Zero-Dependency Stdio MCP + Validator
│   └── app_template.html            # Offline single-file PC & Mobile responsive review app runtime
├── skills/
│   ├── final-exam-builder/SKILL.md  # Cross-platform exam-builder workflow protocol
│   └── blackboard-pdf-fetcher/SKILL.md # Blackboard Ultra PDF fetching companion skill
├── tools/
│   ├── bb_pdf_downloader.js         # Blackboard Ultra PDF batch downloader (v3.2)
│   └── blackboard_helper.html       # 1-click Bookmarklet & Console installer page
├── adapters/
│   ├── dsh/README_DSH.md            # DeepSeek Harness setup guide
│   └── chatgpt/                     # ChatGPT Custom GPT / Project instructions & guide
└── tests/
    └── test_pipeline.py             # 8-part automated test suite (CLI, MCP, Bias Audit, Formula/SVG, Tutor Feedback)
```

---

## Quick Start & Setup

> **Prerequisite**: Python 3.9+ (standard library only — **no `pip install` or `npm install` needed**).

### 1. Antigravity (Recommended — Native Plugin + Auto-Relocating MCP)
Clone or download this repository, then run once from the project folder:
```bash
python setup.py --install-antigravity
```
This automatically detects your absolute path and Python executable, installs the plugin into `~/.gemini/config/plugins/finalsolu-exam`, and binds `FINALSOLU_WORKSPACE_ROOT` to your local `重点/` and `知识点/` drop folders. Restart or refresh Antigravity to activate.

### 2. DeepSeek Harness (DSH)
```bash
python setup.py
```
Then follow [adapters/dsh/README_DSH.md](./adapters/dsh/README_DSH.md) to merge the auto-generated `adapters/dsh/cordis.patch.yml` into your DSH profile.

### 3. ChatGPT (Custom GPT / Projects with Code Interpreter)
Run `python setup.py` to generate `dist/chatgpt-pack/` (and `dist/chatgpt-pack.zip`), then follow [adapters/chatgpt/README_CHATGPT.md](./adapters/chatgpt/README_CHATGPT.md):
1. Paste instructions from `CHATGPT_INSTRUCTIONS.md`;
2. Enable **Code Interpreter** and **Web Search**;
3. Upload `exam_tool.py` and `app_template.html` to Knowledge.

### Moving / Migrating to Another Folder or PC
Move the entire `FinalSolu-Exam` folder anywhere and run `python setup.py --install-antigravity` (or double-click `setup.bat` on Windows / `bash setup.sh` on macOS/Linux). All absolute paths automatically re-bind in under 1 second.

---

## How to Use

1. **(Optional) Batch-Download Course PDFs from Blackboard Ultra**:
   Open `tools/blackboard_helper.html`, drag the **Blackboard PDF Downloader** button to your browser's bookmarks bar, open your logged-in Blackboard course page, click the bookmark, and download verified PDFs (or use **🎯 Pick Card** for a single expanded folder).
2. **Drop Course Materials into Folders**:
   * Put full slides/PDFs/notes into `知识点/`;
   * Put exam highlights/syllabus/blueprint into `重点/`.
3. **Start a Fresh AI Chat**:
   > *"Please use `final-exam-builder` — I've placed my materials into the `重点` and `知识点` folders. Scan them and build my final-exam review software."*
4. **Open & Study Anywhere**:
   Double-click the generated `<Course>_期末复习软件.html` on PC, or send it to your phone and open it in your system browser (Safari / Chrome / Edge) for the native mobile bottom-tab layout. Use the **☁️ Progress** button to copy/paste your sync code across devices.
5. **1-on-1 AI Tutoring & Hot-Updating**:
   Stuck on a concept or wrong question? Click **`🤖 问AI`** on that card/question, or click **`🩺 复制学习诊断给 AI`** in the Mastery tab and paste it back into your AI chat. The AI analyzes your live mastery against your course syllabus, explains weak spots intuitively from scratch, and can hot-update your review HTML while preserving all saved progress.

---

## Running Automated Tests

```bash
python tests/test_pipeline.py
```
Verifies auto-path setup, full CLI 10-paper compilation, zero-dependency Stdio MCP server (NDJSON & Content-Length framing), drop-folder auto-detection, MCQ longest-answer-bias rejection, and Node.js runtime verification of textbook formula typesetting and zero-overlap SVG layouts.

---

## License

[MIT License](./LICENSE)
