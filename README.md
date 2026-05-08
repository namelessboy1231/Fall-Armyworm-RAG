# Fall Armyworm RAG Assistant

一个面向草地贪夜蛾知识问答场景的 RAG 智能助手。项目基于草地贪夜蛾防控、识别、危害症状等资料构建知识库，支持用户通过网页端进行自然语言提问，并返回基于知识库检索增强生成的回答。

该项目是“基于 MobileNet 的草地贪夜蛾智能识别微信小程序”的扩展模块：图像识别服务负责“识别是什么害虫”，RAG 问答助手负责解释“这种害虫有什么特征、有什么危害、应该如何处理”。

## Features

- 基于草地贪夜蛾专业资料构建本地知识库
- 使用 Chroma 持久化向量数据库
- 使用通义千问 `text-embedding-v4` 生成文本向量
- 使用 DeepSeek API 生成中文问答结果
- 使用 FastAPI 提供 `/health` 和 `/api/chat` 接口
- 提供网页端 Chat UI，支持示例问题、消息气泡和资料来源链接展示
- 回答严格基于知识库内容，并对防治建议加入参考性提示

## Tech Stack

- Backend: FastAPI, Uvicorn
- RAG: LangChain, Chroma
- LLM: DeepSeek API
- Embedding: DashScope / 通义千问 `text-embedding-v4`
- Frontend: HTML, CSS, JavaScript
- Deployment: Nginx, systemd

## Project Structure

```text
.
├─ backend/
│  ├─ app.py                  # FastAPI application
│  ├─ config.py               # Environment-based configuration
│  ├─ embeddings.py           # DashScope embedding wrapper
│  ├─ rag_chain.py            # Retrieval and generation logic
│  ├─ requirements.txt
│  └─ scripts/
│     └─ build_index.py       # Build Chroma index from chunks
├─ frontend/
│  ├─ index.html
│  ├─ style.css
│  └─ app.js
├─ knowledge_base/
│  └─ chunk_augmented.json    # Prepared RAG chunks
└─ deploy/
   ├─ fall-armyworm-rag.service
   └─ nginx_www_pestvision.conf
```

## API

### `GET /health`

检查服务、知识库和向量库状态。

示例响应：

```json
{
  "status": "ok",
  "llmConfigured": true,
  "embeddingConfigured": true,
  "knowledgeFileExists": true,
  "vectorReady": true,
  "chunkCount": 56
}
```

### `POST /api/chat`

请求：

```json
{
  "question": "草地贪夜蛾幼虫有什么特征？"
}
```

响应：

```json
{
  "answer": "草地贪夜蛾幼虫的典型特征包括……",
  "sources": [
    "https://example.com/source.pdf"
  ]
}
```

前端来源区只展示资料链接，例如：

```text
知识库内容来源：https://example.com/source.pdf
```

## Local Setup

进入项目目录并安装依赖：

```bash
cd Fall-Armyworm-RAG
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

配置环境变量：

```bash
export DEEPSEEK_API_KEY=your_deepseek_api_key
export DEEPSEEK_BASE_URL=https://api.deepseek.com
export DEEPSEEK_MODEL=deepseek-v4-flash

export DASHSCOPE_API_KEY=your_dashscope_api_key
export DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
export DASHSCOPE_EMBEDDING_MODEL=text-embedding-v4
export DASHSCOPE_EMBEDDING_DIMENSIONS=1024
```

构建向量库：

```bash
cd backend
python scripts/build_index.py --reset
```

启动服务：

```bash
uvicorn app:app --host 127.0.0.1 --port 8001
```

访问：

```text
http://127.0.0.1:8001
```

## Deployment Notes

项目提供了 systemd 和 Nginx 模板：

- `deploy/fall-armyworm-rag.service`
- `deploy/nginx_www_pestvision.conf`

生产环境建议：

- 使用独立虚拟环境安装依赖
- 将 API Key 放入服务器环境变量文件，不提交到仓库
- 使用 Nginx 反向代理到 `127.0.0.1:8001`
- 使用 HTTPS 证书保护公网访问
- 通过 systemd 托管 Uvicorn 服务

## Security Notes

本仓库不包含真实 API Key、服务器密码或私有环境变量。运行项目前需要自行配置：

```text
DEEPSEEK_API_KEY
DASHSCOPE_API_KEY
```

## Disclaimer

本项目回答基于知识库自动生成，仅供学习、科研展示和辅助参考。涉及农药使用、防治处置等内容时，应结合当地农技部门指导和实际田间情况。
