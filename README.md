# ReAct 联网搜索 Agent

这是一个基于 ReAct (Reasoning + Acting) 模式的智能搜索 Agent。它能够理解用户的问题，自动规划解决步骤，调用联网搜索或天气查询等工具，并最终生成准确的回答。

## ✨ 主要特性

*   **ReAct 模式**: 采用 "Thought (思考) -> Action (行动) -> Observation (观察)" 的循环机制，能够处理复杂问题。
*   **实时性**: 自动注入当前系统时间，能够准确处理 "今天"、"现在" 等时间相关的查询。
*   **多轮对话**: 支持上下文记忆，能够进行连续对话，Agent 会记住之前的问答历史。
*   **工具扩展**: 具备标准化的工具接口，易于扩展新的功能（目前已集成联网搜索）。

## 📂 代码结构

项目采用前后端分离的结构：

*   **`backend/`**:  后端 Python 代码。
    *   **`agent.py`**:  Agent 核心逻辑 (ReAct 模式)。
    *   **`server.py`**:  Web 后端服务 (FastAPI)。
    *   **`tools.py`**, **`search_client.py`**:  工具与搜索客户端。
    *   **`llm_client.py`**, **`config.py`**:  基础设施。
*   **`frontend/`**:  前端静态资源 (HTML, CSS, JS)。

## 🚀 功能调用说明

### ReActAgent (`backend/agent.py`)

Agent 是系统的大脑。调用方式如下：

```python
# 确保 backend 在 PYTHONPATH 中，或者在 backend 目录下运行
from agent import ReActAgent

# 1. 实例化 Agent
agent = ReActAgent()
```

## 🛠️ 配置与运行

1.  **环境准备**:
    确保已安装 Python 3.8+。
    进入 `backend` 目录安装依赖：
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

2.  **配置环境变量**:
    在 `backend` 目录下创建 `.env` 文件，填入必要的 API Key：
    ```env
    # LLM 配置
    LLM_API_KEY=your_api_key
    LLM_BASE_URL=https://api.deepseek.com
    LLM_MODEL=deepseek-chat

    # 搜索 API 配置
    PPIO_API_KEY=your_ppio_key
    ```

3.  **运行程序**:
    启动服务器：
    ```bash
    cd backend
    python server.py
    ```
    然后浏览器访问 `http://127.0.0.1:12346` 即可开始对话。

## 📝 开发日志

*   **架构重构**: 实施了前后端分离，创建 `backend` 目录存放 Python 代码，移除 `main.py` CLI 入口，专注于 Web 服务模式。
*   **时间感知**: 移除了外部时间 API 依赖，改为直接注入 Python 系统时间，避免了 API 调用限制，提高了响应速度。
*   **多轮对话**: 优化了 `agent.py`，支持多轮对话上下文记忆。
*   **中文注释**: 所有核心代码文件均已添加详细的中文注释，方便阅读和维护。
*   **代码精简**: 移除了未使用的测试代码和过时的模块。
