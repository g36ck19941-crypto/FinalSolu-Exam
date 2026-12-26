# DeepSeek Harness (DSH) 接入指南

DeepSeek Harness 原生支持 **`SKILL.md`（`@deepseek-ai/dsh-skill`）** 与 **MCP（`@deepseek-ai/dsh-mcp-client`）**，因此可以直接挂载本工具的双模核心引擎，无需安装任何第三方依赖。

## 一步完成接入（含自动路径识别）

1. 将本项目放在任意目录后，运行根目录的自动路径脚本：
   ```bash
   python setup.py
   ```
   脚本会自动识别当前目录和 Python 的绝对路径，并自动生成/刷新同目录下的 **`cordis.patch.yml`**。

2. 打开你的 DeepSeek Harness 配置文件（通常在 `$DSH_HOME/profiles/<你的profile>/cordis.patch.yml`，如 `$DSH_HOME/profiles/web/cordis.patch.yml`），将自动生成的 `adapters/dsh/cordis.patch.yml` 中的内容合并进去即可。

3. 重启或重载 DSH 会话，Agent 即可自动发现：
   * **Skill**：`final-exam-builder`
   * **MCP 工具集**（`mcp__finalsolu-exam-builder__*`）：
     * `init_course`
     * `upsert_chapter`
     * `append_questions`
     * `get_status`
     * `validate_and_build`

## 文件夹迁移后怎么办？
把整个 `FinalSolu-Exam` 文件夹拷到任意新目录或新电脑后，重新运行一次 `python setup.py`（Windows 双击 `setup.bat`），重新复制更新后的 `adapters/dsh/cordis.patch.yml` 即可。
