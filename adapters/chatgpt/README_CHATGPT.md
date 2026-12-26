# ChatGPT 端部署与使用指南

由于 ChatGPT 网页/客户端运行在云端沙盒，无法直连本地 stdio MCP，本工具通过 **ChatGPT 内置的 Python Code Interpreter（代码解释器）** 复用同一套零依赖核心引擎 `exam_tool.py` 与前端模板 `app_template.html`，生成的复习软件与 Antigravity / DeepSeek Harness **100% 完全一致**！

## 部署步骤（2 分钟完成）

1. 先在本项目根目录运行 `python setup.py`（或双击 `setup.bat`），自动生成 `dist/chatgpt-pack/` 目录。
2. 打开 ChatGPT，创建一个 **Custom GPT**（或创建一个 **Project**）：
   * **Name**：`FinalSolu 期末复习软件生成器`
   * **Instructions**：打开 `CHATGPT_INSTRUCTIONS.md`，将分隔线下的系统指令完整复制粘贴进去。
   * **Capabilities（能力开关）**：务必勾选 **Web Search（联网搜索）** 和 **Code Interpreter & Data Analysis（代码解释器）**。
   * **Knowledge（知识文件）**：上传 `dist/chatgpt-pack/` 里的两个核心文件：
     1. `exam_tool.py`
     2. `app_template.html`
3. 保存即可使用！

## 使用效果
学生只需在对话框上传专业课 PPT/PDF/笔记，ChatGPT 会按协议自动先询问“全部内容 vs 重点”、院校/题型结构，然后分批调用 Python 脚本构建知识库与 10 套卷题库，最后直接给出一个 **`课程名_期末复习软件.html` 下载链接**。
