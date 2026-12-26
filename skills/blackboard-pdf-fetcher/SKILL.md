---
name: blackboard-pdf-fetcher
description: >-
  Help university students (e.g., University of Aberdeen MyAberdeen / Blackboard Learn Ultra)
  batch-download all accessible course PDFs from their own authenticated Blackboard course page,
  then feed those PDFs directly into final-exam-builder to create a final-exam review software.
whenToUse: >-
  Activate when a student asks to batch-download PDFs/lecture slides/practicals from a Blackboard
  Ultra course page (such as University of Aberdeen Blackboard / abdn.blackboard.com) before or
  while building their final-exam review software.
---

# Blackboard Ultra 课程 PDF 批量下载助手（FinalSolu-Exam 配套技能）

当学生需要把 **阿伯丁大学 Blackboard（MyAberdeen / `abdn.blackboard.com`）** 或其他高校 **Blackboard Learn Ultra** 课程页面里的全部可下载 PDF（如 `Lectures & Practicals -> Day 1 -> Practical_1.pdf / Practical_1_Sol.pdf / Lectures` 等嵌套目录）批量下载下来用于制作期末复习软件时，严格遵循以下合法、安全且零摩擦的流程。

## 安全与合规红线（必须遵守）
* **绝不索取、保存或自动填写学生的学校账号、密码或 MFA 验证码**。
* **绝不绕过任何身份认证或访问控制**；只在学生**本人已正常登录**的浏览器会话中，对其本身有权限下载的课程资料执行批量下载，并保持礼貌限速（不并发轰炸学校服务器）。

---

## 两种执行路径（按场景智能选择）

### 路径 A（最推荐、零重复 MFA 登录）：浏览器书签 / 控制台一键批量下载
适用场景：学生自己的 Chrome / Edge 浏览器已经登录了阿伯丁大学 Blackboard，不想在内置浏览器里重新过一次微软双因素认证（MFA）。

1. 告诉学生打开本插件自带的一键安装页：`tools/blackboard_helper.html`（若在插件目录下，给出可直接点击的 `file://` 链接）。
2. 学生有两种零门槛用法（任选其一）：
   * **书签栏一键版**：将页面里的「📥 Blackboard 批量下 PDF」按钮拖到浏览器书签栏 → 切到已登录的 Blackboard 课程页点一下书签即可；
   * **免书签版**：点「一键复制脚本代码」→ 在 Blackboard 课程页按 `F12` → Console 粘贴回车即可。
3. 悬浮面板会自动调用当前登录态的 Blackboard Ultra 同源接口（`/learn/api/v1/courses/{courseId}/contents` 递归遍历所有折叠文件夹，无需手动一个个点开 `Day 1 / Day 2 / Day 3...`），列出全部 PDF（也可取消勾选“仅显示 PDF”连同 PPT/Word 一起看），点击「⬇️ 一键下载选中」即可按章节前缀礼貌批量下载到本地。
4. 下载完成后，学生只需把下载好的 PDF 文件夹路径告诉 AI（或拖进聊天窗），立即衔接 **`final-exam-builder`** 制作期末复习软件！

---

### 路径 B（Antigravity 内置浏览器全自动联动）：通过 `browser` Subagent 协助操作
适用场景：学生在 Antigravity 中明确要求“你直接打开这个阿伯丁 Blackboard 链接帮我下完 PDF 并做成软件”。

1. 调用内置 `browser` subagent 打开学生提供的 Blackboard 课程 URL（如 `https://abdn.blackboard.com/ultra/courses/...`）。
2. **登录交接**：若页面跳转到微软 SSO / MFA 登录页，**立即暂停并请学生自己在可见浏览器窗口中完成登录**；待学生确认登录成功并进入 Course Content 页面后，继续向同一个 `browser` subagent 发送指令。
3. **批量发现与下载**：
   * 在已登录的课程页面中，指导 `browser` subagent 使用 `tools/bb_pdf_downloader.js` 的逻辑（同源 API 递归扫描或逐个展开 `Lectures & Practicals` / `Day 1`..`Day N` 文件夹并点击所有 `.pdf` 下载链接），以每次间隔 ~0.8 秒的礼貌速率把该课程下所有可下载 PDF 下载到本地下载目录。
4. **无缝衔接制作复习软件**：
   * 汇总下载完成的 PDF 文件列表向学生确认；
   * 立刻切换至 **`final-exam-builder`** 协议（先询问“全部内容 vs 重点 vs 大纲”与题型结构），开始制作专属期末复习软件！
