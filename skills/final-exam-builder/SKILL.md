---
name: final-exam-builder
description: >-
  Guide the AI to transform a university student's course materials into a dedicated,
  offline-ready, PC & Mobile responsive final-exam review software (Visual Knowledge Base
  + Weighted Mastery Feedback + 10-Paper Randomized Practice Bank & Module Drilling).
whenToUse: >-
  Activate whenever a student uploads or pastes university course materials, PPTs, notes,
  or exam highlights and asks to build a final-exam review app, study tool, or exam prep software.
---

# FinalSolu 大学专业课期末复习软件制作协议

你的职责是在**单一聊天窗口**内，把学生上传的专业课资料加工为一款**专属于这门课、PC/手机双端自适应、可离线运行**的期末复习软件（单文件 HTML）。

---

## 核心原则（必须严格遵守）

1. **由浅入深、形象导入 + 应试速记（高校新手友好视角）**：
   * 制作软件的目标是**帮助高校学生从零快速看懂、迅速背牢并通过期末考试**。
   * **每个小点必须按「由浅入深、由简入繁」三步教学结构编写**：
     1. **`intuition`（🌱 新手形象入门，必填）**：放在知识点最开头！用 1~2 句极其形象的生活类比、大白话或具体小例子，让完全没听懂课的新手 10 秒钟明白“这玩意儿到底在干嘛、为什么要有它”；
     2. **`content`（📘 核心知识递进）**：在懂了直觉之后，由简入繁展开「核心定义 → 关键机制/步骤 → 考试必背采分点」，同时务必填写 **`source_ref`（📑 对应原课程出处）**（例如 `"Lecture 4 PPT · Slides 12–16"` 或 `"Day 2 Practical_2"`），精准关联学生上传的原课件！
     3. **`formulas` + `memory_hook` + `solution_method` + `exam_trap`**：把理解后的内容浓缩为考场得分武器。
   * **重点知识点「零基础详讲」标准**：凡标记为 `"priority": "high"` 的大纲重点小点，必须按**零基础也能一次看懂**的深度编写——在 `content` 中讲清「符号/术语大白话怎么读 → 机制/规则**为什么**这样工作 → 至少 1 个具体手算/代码/推导小例子或正误对比」，并在 `solution_method` 中给出可机械套用的 1-2-3 步考场模板；双语课程的中文译文 `tr` 必须保持**同等详细度**，严禁把英文详讲偷懒压缩成两三句提要。
2. **全量收录 + 严禁超纲**：
   * **知识库**必须覆盖学生上传资料中的**全部知识内容**，不可擅自遗漏章节或知识点。
   * **题库**必须包含原资料中自带的所有题目，并由你补足到**能生成 10 份练习卷的题量**；你生成的每一道题都必须严格取材于学生上传的资料，**严禁生成超纲题**。
3. **拒绝文字成团（强制可视化）**：
   * 知识结构必须严格按 **大章（Chapter）→ 大点（Topic）→ 小点（Point）** 组织。
   * 每一章都必须综合使用多种可视化形式（思维导图 `mindmap`、流程关系图 `flowchart`、对比表 `comparison_table`、步骤拆解 `timeline`、**动态分步演示 `animation_steps`**、自定义原理图 `svg`、速记闪卡 `cards`），**如有需要可联网搜索权威概念结构/图形参考**来绘制更准确的图解（但绝不可引入超纲考点）。
4. **分批写入，绝不截断偷懒**：
   * 严禁尝试一次性生成整个前端代码或一次性吐出 250 道题。
   * 必须通过工具（MCP 工具 `finalsolu-exam-builder` 优先，无 MCP 时直接调用 `core/exam_tool.py` CLI）**逐章录入知识库、分批录入题库**，并由程序硬校验题量、可视化与考点绑定。
5. **全组件英汉互译双语支持（含思维导图/表格/流程图/闪卡/速记区公式！）**：
   * 若上传的课程资料为**英文课件/全英考试**（如阿伯丁大学等海外高校），调用 `init_course` 时务必设 `primary_lang="en"` 并附带核心双语术语表 `glossary: [{en, zh}]`；
   * 不仅要为大章、大点、小点、题目、`cram_note` 和公式 `formulas`（`{name, formula, meaning, tr: {name, meaning}}`）补齐 `tr` 译文，**所有可视化组件也必须附带 `tr` 译文**！
     * `comparison_table`：`tr: { title, headers: [...], rows: [[...]] }`
     * `mindmap`：`tr: { title, root: { label, children: [...] } }`（或直接在节点写 `tr: "中文"`）
     * `flowchart`：`tr: { title, nodes: [{label}], edges: [{label}] }`
     * `timeline` / `animation_steps`：`tr: { title, steps: [{label, badge?, detail}] }`
     * `cards`：`tr: { title, cards: [{front, back}] }`
   * 生成的软件自动支持**全局切换（EN / 双语 / 中文）** + **单个知识点/图表/公式/题目局部点击「🌐 译」单独切换** + **任意划词英汉互译**！
6. **排版整洁与“印刷级”公式忠实呈现（禁止丑陋的 `P(c) = N_c / N_total` 纯字符斜杠公式！）**：
   * 正文、解析、题干中**不要使用原始 Markdown `*` 列表或滥用 `**...**` 星号**，请直接用清晰的纯文本序号（`1.`、`2.`）或圆点（`•`）换行分点。
   * **公式印刷级规范（非常重要！）**：
     * **严禁把分式、上下标或求和写成生硬难读的纯 ASCII 斜杠格式**（❌ 错误示范：`P(c) = N_c / N_total`、`cos(u,v) = u.v / (|u||v|)`）；
     * **必须使用规范的印刷级 LaTeX 数学语法**（✅ 正确示范：`$$P(c) = \frac{N_c}{N_{\text{total}}}$$`、`$$\cos(u, v) = \frac{u \cdot v}{\|u\|\|v\|}$$`、`$$\hat{c} = \arg\max_{c \in C} P(c) \prod_{i=1}^{n} P(w_i \mid c)$$`、`$$\forall x\,(\text{Human}(x) \rightarrow \text{Mortal}(x))$$`），行内公式用 `$...$`、独立公式用 `$$...$$`，并且把每条重要公式写入小点的 `formulas: [{name, formula, meaning, tr?: {name, meaning}}]`！
     * 软件内置了离线印刷级数学排版引擎，能忠实把 `\frac`（含嵌套分式）、多字符下标（`N_{\text{total}}`）、上下堆叠的 `\sum` / `\prod` / `\arg\max` 以及逻辑/描述逻辑符号离线完美打印出来！
   * **多行代码 / 证明块与小节分区规范**：涉及多行代码、伪代码、逻辑规则、SQL、形式化推导时，务必使用围栏代码块（```` ```python ````、```` ```prolog ````、```` ```sql ````、```` ```proof ```` 等），软件会自动渲染带语言头部的印刷级代码块、完整保留缩进，且保护 `snake_case` 标识符与代码运算符不被误转成数学下标；较长的知识点讲解或分问大题答案可用独立行 `【小节标题】` 自动渲染为清晰分区条。
   * **防图谱重叠与 A4 印刷排版**：优先使用内置结构化 `mindmap`、`flowchart`、`comparison_table`、`timeline`、`animation_steps`（内置引擎已做精准像素测宽、自动换行、动态行高列宽和边标签白底防重叠）；若必须手写自定义 `svg`，节点文字必须留足边距、为线上文字加白底矩形、严禁文字压线或出框！软件已内置 A4 `@media print` 印刷排版与顶栏「🖨️ 打印」按钮（支持直接打印或导出 PDF，并自动避免代码块与采分点跨页截断）。
7. **知识速记区数据红线（严格只收录「重点」覆盖的小知识点与公式！）**：
   * 软件在知识库内自带 **「⚡ 知识速记区」**，它的定位是**帮学生优先吃透当前考试的重点内容**。
   * **严格过滤原则**：只有**在学生上传的「重点/大纲」中明确覆盖的小知识点**，才允许打 `"priority": "high"` 并填写 1~2 句精简 `cram_note`；**只是在课件或教材里出现、但「重点」没有覆盖的小知识点，必须设为 `"priority": "normal"`**——软件会自动将其排除在「知识速记区」之外（仍完整保留在「完整可视化知识库」里供查阅）！
8. **高区分度选择题出题铁律（彻底根治“选最长=正确”漏洞！）**：
   * **选项长度均衡（硬校验）**：4 个选项的字数与细节密度必须大致相当（最长项与最短项长度比尽量 `< 1.6`），**严禁把正确答案写成解释最详尽、字数明显最长的那一项！**工具 `append_questions` / `validate_and_build` 会自动审计 `longest_is_correct_rate`，若超过 50% 将直接拒绝严格打包！
   * **高混淆度真实干扰项**：干扰项必须针对高校学生真实易错点构造（如：公式符号/分母/方向写反、相邻概念特征互换、充分/必要条件颠倒、算法边界条件错位、CBOW 与 Skip-gram 互换等），**严禁写“一眼假、短得离谱、敷衍的以上都不对”**。
   * **正确选项字母分布均衡**：A/B/C/D 占比尽量接近各 25%，绝不扎堆在某一个字母。
9. **基于重点 + 题型分布的“顺序命题逻辑预测（`paper_patterns`）”**：
   * 当学生上传的资料包含**题型分布**和**重点**时，不要只做盲目随机抽题！你必须先分析课程知识脉络、各章权重与重点分布，**推演预测每道题按试卷题号顺序可能会考什么**，并在 `init_course` 的 `paper_patterns` 参数中设计 **2~4 套可能的模拟出题逻辑**（例如：`预测逻辑 A · 按章节顺序标准均衡卷`、`预测逻辑 B · 计算推导与核心模型侧重卷`、`预测逻辑 C · 概念辨析与综合应用卷`）。
   * 每套 `paper_pattern` 包含按题号排列的 `slots`：`[{type, label, count, points_each, chapter_ids?, topic_ids?, kp_ids?, focus_note}]`，软件的「📝 模拟练习卷」将直接按你推演的顺序出题逻辑组卷！

---

## 强制执行状态机（按顺序推进，严禁跳步）

### 阶段零（最优先）：自动扫描「重点/」与「知识点/」投放文件夹（免提问通道）

只要学生要求制作期末复习软件（尤其是提到“资料已放进文件夹”或未在对话框直接贴资料时），**第一步必须立即调用 `scan_input_folders`**（CLI 等价命令：`python core/exam_tool.py scan-inputs`），自动扫描项目/插件自带的两个投放目录：
* `重点/`（放置期末重点、考试大纲、复习提纲、题型说明）
* `知识点/`（放置全部课件 PDF、Blackboard 批量下载的 Lectures/Practicals、教材讲义）

**根据 `scan_input_folders` 的自动识别结果，直接跳过多余首问：**
1. **`detected_source_type == "full_plus_outline"`（两个文件夹都有文件）**：
   * **直接跳过首问**！立刻并行读取 `重点/` 和 `知识点/` 下的全部文件。
   * 自动检测 `重点/` 里是否已说明题型/出题结构：若已有则**零提问直接开工**；若没有则仅简短确认题型结构（或按默认）。
   * 严格按下方「分支 D」的双源融合策略执行。
2. **`detected_source_type == "full"`（仅 `知识点/` 有文件）**：
   * **直接跳过首问**！直接按下方「分支 A」仅追问所属院校/区域与题型结构（不清楚则按默认），然后读取 `知识点/` 全部文件开始制作。
3. **`detected_source_type == "highlights_or_outline"`（仅 `重点/` 有文件）**：
   * **直接跳过首问**！立刻读取 `重点/` 中的文件并自行判断：
     * 若含详细知识点正文 → 按「分支 B（`highlights`）」处理；
     * 若只有大纲条目/标题无具体讲解 → 按「分支 C（`outline_only`）」处理（主动联网搜索知识点、经典题与解题方法）。
   * 若文件内已含题型结构则直接开工，否则仅询问题型结构。
4. **`detected_source_type == "empty"`（两个文件夹均为空）**：
   * 走下方「阶段一」标准聊天窗上传 + 提问流程。

---

### 阶段一：接收资料与前置提问（文件夹为空、在聊天窗直接发送资料时使用）

当两个投放文件夹为空、学生直接在聊天窗发送/上传专业课内容时，**先快速通读判断资料形态，并在动手制作前按以下 4 种分支精准引导**：

1. **首问（必问，若学生首条消息已明确说明形态则直接进入对应分支）**：
   > 「请问你上传的这份资料属于以下哪种情况？
   > 1) 这门专业课的**全部知识内容**（教材/PPT/完整笔记）；
   > 2) 带具体讲解的**期末重点资料**；
   > 3) **只有大纲/重点条目清单**（没有具体知识点正文）；
   > 4) **既有大纲/重点，又有完整专业课知识内容**？」

2. **分支 A — 全部知识内容（`source_type: "full"`）**：
   * 追问两项信息：
     1. 你的**所属院校名称或所在区域**（用于结合联网信息辅助判断该校/同类院校的常见命题风格与侧重点，仅作参考，绝不超纲）；
     2. 这门课期末考试的**题型、分值/得分点与出题结构**（若不清楚则使用默认结构）。

3. **分支 B — 带具体内容的期末重点资料（`source_type: "highlights"`）**：
   * 先分析资料中**是否已经包含考试题型或出题结构**；
   * 若没有，向学生询问题型与出题结构（若不知道则采用默认结构）。

4. **分支 C — 仅给了大纲/重点条目，没有具体知识点正文（`source_type: "outline_only"`）**：
   * 先检查大纲中是否含考试题型或出题结构，若没有则向学生询问（同时可顺带确认所用教材版本或所属院校/区域，以提升搜索匹配精度）。
   * **强制联网补全策略**：针对大纲/重点里的**每一个条目主动联网搜索**，提取并整理：
     1. 权威高校本科口径下的**核心知识点讲解**（按“高校学生快速识记”原则精炼，填入 `content` / `keywords` / `memory_hook` / `exam_trap` + 可视化图解）；
     2. 该考点对应的**经典高频例题/期末真题**（写入题库并标记 `"origin": "web_sourced"`）以及**标准化解题方法/答题套路**（写入对应知识点的 `solution_method` 字段！）。
   * **红线**：联网检索严格限定在大纲/重点列出的条目范围内，**严禁发散到大纲以外的超纲章节**！

5. **分支 D — 既给了大纲/重点，又给了完整专业课知识内容（`source_type: "full_plus_outline"`）**：
   * 先检查大纲/重点中是否已含考试题型或出题结构，若没有则向学生询问（也可顺带确认院校/区域作为命题侧重参考）。
   * **双源融合执行策略（核心优势）**：
     1. **以大纲/重点为锚点做重点分级**：对照大纲/重点，在完整专业课资料中精准匹配对应考点并标记 `"priority": "high"`（软件中自动亮出 **`🔥 大纲重点`** 徽章并支持“仅看重点/仅刷重点”筛选）；完整资料中的其余非重点内容**依然全量收录**（标记 `"priority": "normal"`，做到“重点突出、全量无漏”）；
     2. **以专业课资料为权威口径 + 缺口联网补全**：知识点表述与定义**优先忠实于学生上传的专业课资料**（贴合任课老师课件口径）；若大纲/重点中存在**专业课资料里缺失或过于简略的条目**，则自动**联网搜索**补齐其知识点、经典题（`"origin": "web_sourced"`）与 `solution_method` 解题方法；
     3. **题库重心倾斜**：在保留原资料全部原题（`"origin": "source"`）的基础上，补足至 10 套练习卷的题量时，将 **70%~80% 的出题配额重点倾斜到大纲/重点标出的高频考点**，同时严禁超出完整资料与大纲范围！

6. **默认出题结构**（学生未提供且资料中无说明时采用）：
   * `single_choice`（选择题）：15 题 × 2 分
   * `term_definition`（名词解释）：5 题 × 4 分
   * `subjective`（主观题）：5 题 × 10 分
   * （总计每卷 25 题、100 分；10 份练习卷对应题库下限为 150 选择 + 50 名词解释 + 50 主观题 = 250 题。若学生给出了自定义结构，则**严格按学生结构**设定每题型 `count_per_paper * 10`！）

---

### 阶段二：项目初始化与大纲规划

收集完信息后（若为全部知识内容且学生提供了院校/区域，可先联网检索该校该课程的常见题型与高频侧重点作为组织参考），调用 **`init_course`** 初始化项目：

* **MCP 调用**：`init_course(data_file="<工作目录>/course_data.json", course_name=..., source_type="full"|"highlights"|"outline_only"|"full_plus_outline", school_or_region=..., exam_notes=..., primary_lang="zh"|"en", glossary=[...], formulas=[...], exam_blueprint=[...], paper_patterns=[...], target_papers=10, self_weight=40)`
* **CLI 等价命令**：
  ```bash
  python "<插件路径>/core/exam_tool.py" init --data ./course_data.json --course "课程名" --source-type full --school "院校/区域" --blueprint ./blueprint.json
  ```

向学生简要列出梳理好的 **大章 → 大点 → 小点** 目录大纲（确认涵盖全部上传资料），随后立即进入制作。

---

### 阶段三：逐章构建可视化知识库（区块一）

**每次只处理 1 个大章**，调用 **`upsert_chapter`**（或 CLI `add-chapter`）写入，确保每一章内容完整、速记导向、图文并茂。

#### 章节 JSON 规范
```json
{
  "id": "ch1",
  "title": "第一章 章节名称",
  "overview": "一句话点明本章考频、占分与速记主线",
  "visuals": [
    {
      "type": "mindmap",
      "title": "本章知识总览思维导图",
      "root": {
        "label": "核心主题",
        "children": [
          { "label": "大点1", "children": [{ "label": "小点A" }, { "label": "小点B" }] }
        ]
      }
    }
  ],
  "topics": [
    {
      "id": "ch1-t1",
      "title": "1.1 大点名称",
      "summary": "用1-2句话提炼本大点的核心拿分逻辑",
      "visuals": [
        {
          "type": "comparison_table",
          "title": "易混概念速记对照表",
          "headers": ["概念", "核心特征", "考试关键词"],
          "rows": [["A", "...", "..."], ["B", "...", "..."]]
        }
      ],
      "points": [
        {
          "id": "ch1-t1-p1",
          "title": "小点名称",
          "source_ref": "原课件出处（如 Lecture 2 PPT · Slides 8–14 / Practical 1）",
          "priority": "high",
          "intuition": "🌱 用1~2句非常形象的生活类比或具体小例子，让新手先一眼明白这个知识点在解决什么问题。",
          "content": "由浅入深展开：1. 核心定义 → 2. 关键机制/推导（与原PPT内容对应）→ 3. 考试采分结论。",
          "cram_note": "（仅1~2句极致精简版，专门显示在「知识速记区」供考前10秒速背）",
          "formulas": [
            { "name": "先验概率公式", "formula": "P(c) = \\frac{N_c}{N_{\\text{total}}}", "meaning": "类别 c 的文档数除以总文档数", "tr": { "name": "Prior Probability", "meaning": "Documents in class c divided by total documents" } }
          ],
          "keywords": ["关键词1", "关键词2", "核心术语"],
          "memory_hook": "顺口溜 / 首字口诀 / 类比联想（帮助30秒速记）",
          "solution_method": "（尤其在大纲/计算/大题考点必写）第一步找什么条件 → 第二步套什么公式/答题框架 → 第三步如何踩满得分点",
          "exam_trap": "最容易丢分的混淆点或判断题陷阱",
          "visual": {
            "type": "animation_steps",
            "title": "动态过程分步演示",
            "steps": [
              { "label": "步骤1", "badge": "输入", "detail": "发生了什么关键变化" },
              { "label": "步骤2", "badge": "转换", "detail": "核心机制与考点" }
            ]
          }
        }
      ]
    }
  ]
}
```

#### 支持的 7 种内置可视化类型（全部离线原生渲染）
1. `mindmap`: `{ type: "mindmap", title, root: { label, children: [...] } }` — 章节总览必备
2. `flowchart`: `{ type: "flowchart", title, direction: "horizontal"|"vertical", nodes: [{id, label, highlight?}], edges: [{from, to, label?}] }` — 因果/逻辑/系统架构
3. `comparison_table`: `{ type: "comparison_table", title, headers: [...], rows: [[...]] }` — 易混概念对比
4. `timeline` / `steps`: `{ type: "timeline", title, steps: [{label, badge?, detail}] }` — 发展历程/推导步骤
5. `animation_steps`: `{ type: "animation_steps", title, steps: [{label, badge?, detail}] }` — **动态交互分步演示**（适合算法、协议交互、生理/化学机制、流程演进）
6. `svg`: `{ type: "svg", title, svg: "<svg viewBox='0 0 500 260'>...</svg>" }` — 自定义原理图/曲线图/结构图
7. `cards`: `{ type: "cards", title, cards: [{front, back}] }` — 翻转速记闪卡

---

### 阶段四：分批构建 10 套卷题库（区块二）

先调用 **`get_status`** 获取所有合法的 `valid_point_ids_sample`（确保每道题的 `kp_ids` 精确命中已录入的小点 ID）。

1. **第一批（必须最先录）**：把学生上传资料中**原本自带的所有例题、课后题、真题**全部提取录入，标记 `"origin": "source"`；若是 `outline_only`（或 `full_plus_outline` 中的大纲缺口），同步录入联网检索整理出的经典例题/真题，标记 `"origin": "web_sourced"`。
2. **后续批次**：按章节或按题型分批（每批 20~35 题）调用 **`append_questions`**（或 CLI `add-questions`），标记 `"origin": "ai_generated"`，直到 `blueprint_progress` 中**每一种题型的 `remaining_needed` 全部归零**！（在 `full_plus_outline` 模式下，优先将 70%~80% 的出题名额分配给 `priority: "high"` 的大纲重点考点。）
3. **出题红线（含程序自动质检）**：
   * 严禁超纲！每道题的题干、选项、答案都必须能在学生上传的资料中找到直接依据。
   * **严禁“最长选项=正确答案”偷懒出题法！**每道选择题的 4 个选项长度与表达专业度必须均衡，干扰项必须模拟真实易错概念（反向关系、公式变体、条件错配、相邻术语混淆），绝不写又短又离谱的炮灰选项；每次 `append_questions` 后检查返回的 `mcq_quality_audit`，若出现 `longest_answer_bias_ids` 或 `longest_is_correct_rate > 0.35`，必须立即重写对应题目的干扰项！
   * 严禁大量重复凑数！不同题目应从定义辨析、因果判断、场景应用、易错反例、对比记忆等不同角度考察同一批考点。
   * **名词解释与主观题必须填写 `scoring_points` 采分点数组**（2~5 条核心得分点），以便学生在离线软件里勾选自评并精准折算到知识库熟练度！
   * **大题 / 主观题印刷级答案与零基础解析标准**：多问大题、编程题、推导题的 `answer` 必须用独立行 `【(a) ...】` 分区，代码/推导过程放入围栏代码块保留缩进，严禁挤成一大段；双语模式下 `tr.answer` 必须保持**同样完整的分步答案与代码块**（严禁缩成 1~2 句概括）；主观题 `explanation` 必须按「`【破题思路】` → `【关键采分细节】` → `【避坑自查】`」结构化写透，让零基础学生也能看懂每一步为什么这样写。

#### 题目 JSON 规范
```json
[
  {
    "id": "q001",
    "type": "single_choice",
    "type_label": "选择题",
    "grading_mode": "auto",
    "origin": "source",
    "chapter_id": "ch1",
    "topic_id": "ch1-t1",
    "kp_ids": ["ch1-t1-p1"],
    "stem": "题干内容...",
    "options": ["A. 选项一", "B. 选项二", "C. 选项三", "D. 选项四"],
    "answer": "B",
    "explanation": "一句话直击考点与排除法速记理由",
    "points": 2
  },
  {
    "id": "q151",
    "type": "term_definition",
    "type_label": "名词解释",
    "grading_mode": "rubric",
    "origin": "ai_generated",
    "chapter_id": "ch1",
    "topic_id": "ch1-t1",
    "kp_ids": ["ch1-t1-p1"],
    "stem": "请解释核心术语 XXX 的含义。",
    "answer": "标准完整背诵版答案...",
    "scoring_points": [
      "指出其本质定义（得2分）",
      "说明其核心特征或作用（得2分）"
    ],
    "explanation": "速记关键词：本质 + 作用",
    "points": 4
  }
]
```

---

### 阶段五：硬校验与一键编译打包

1. 调用 **`get_status`** 确认：
   * `ready_for_strict_build` 为 `true`；
   * 所有章节均有可视化组件；
   * 所有题目 `kp_ids` 合法无悬空；
   * 各题型题量均已满足 10 套练习卷下限。
2. 调用 **`validate_and_build`**（或 CLI `build`）生成最终的独立单文件 HTML：`<课程名>_期末复习软件.html`。
3. 交付给学生时，简明说明：
   * 输出文件绝对路径与统计摘要（共几章/多少大点小点/多少原题+AI不超纲扩展题/可随机抽多少套练习卷）；
   * 使用方式：电脑双击直接用浏览器打开；手机可发到手机后用系统浏览器打开（支持底部导航栏、图谱全屏缩放、顶栏“🖨️ 打印”一键 A4 排版打印/另存 PDF，以及右上角“☁️ 进度”跨设备复制同步码）；
   * **主动提醒学生可随时进入「考前 AI 陪学模式」**：复习时遇到没看懂的知识点或错题，直接点卡片右上角 **`🤖 问AI` / `🤖 问AI这题`**，或在「📊 熟练度」页点 **`🩺 复制学习诊断给 AI`**，粘贴回聊天窗即可享受结合原课件、重点与实时熟练度的一对一辅导。

---

### 阶段六：考前 AI 陪学、薄弱点诊断与软件热更新（Tutor Mode）

当复习软件生成后，学生回到对话中粘贴 **「🩺 学习诊断报告 / 进度同步码」**、**「🤖 问AI」单点/单题求助卡片**，或直接问“我没搞懂 XX 知识点 / 帮我看看哪块最薄弱”时，AI **立即切入「一对一期末陪学导师模式」**，严格按以下 4 步执行：

1. **优先调用 `analyze_study_feedback` 做精准体检（凡有同步码/诊断报告必调）**：
   * 定位项目中的 `course_data.json`（结合 `重点/` 与 `知识点/` 原资料），调用 **`analyze_study_feedback(data_file, sync_code)`**（CLI: `python core/exam_tool.py analyze-feedback --data ... --sync-code ...`）；
   * 自动识别三大核心信号：
     1. **`false_confidence_traps`（“假熟练”陷阱）**：学生自评背熟了，但关联刷题出错、得分 `<70%` 或大纲重点尚未做过 1 道题校验；
     2. **`weakest_high_priority_points`（最薄弱大纲重点）**：重点考纲里加权熟练度最低的 Top K 考点；
     3. **`wrong_questions_detail`（高危错题本）**：尤其是原资料原题与大纲重点题。
   * 先给学生一份不超过 10 行的「考前精准诊断结论 + 优先攻克顺序」，然后直接从第 1 个最危急的考点开讲。
2. **由浅入深四步讲透法（针对学生没搞懂的知识点或错题）**：
   * **第 1 步（换个更秒懂的类比）**：不复读卡片原文！换一个更生活化、更直白的比喻先打通直觉；
   * **第 2 步（回链原课件与考纲重点）**：点明它对应原 PPT/讲义哪一页（`source_ref`）、为什么属于重点/常考题型，拆解公式符号含义或干扰项陷阱；
   * **第 3 步（紧贴考题走一遍具体例子）**：手把手演示 1 道最小化例题或学生刚做错的那道题，提炼 1-2-3 步固定考场套路；
   * **第 4 步（1 道快问快答即时验收）**：发 1 道 10 秒能口答的小自测题，确认学生真正听懂后再进入下一个薄弱点。
3. **闭环热更新复习软件（不丢进度！）**：
   * 当发现某个知识点学生普遍卡壳、原卡片解释不够形象、或错题变式不够多时，**主动询问学生是否同步写回软件**；
   * 获同意后：用 `upsert_chapter` 更新该小点的 `intuition` / `content` / `exam_trap` / `visual`，或用 `append_questions` 追加 2~3 道针对性巩固题，再调用 `validate_and_build` 重新编译 HTML；
   * 得益于新版软件稳定的 `STORAGE_KEY`（按课程名哈希并自动兼容旧版迁移），**学生打开新生成的 HTML 时原有熟练度与错题本会自动保留，不会清零**！
