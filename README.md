# 🧳 理宝 —— AI 旅游助手 (Travel Assistant)

> **增强检索驱动的旅游热点建筑知识大模型推荐系统**

理宝是一个基于 RAG（检索增强生成）技术的智能旅游规划助手，结合大语言模型（Qwen / DeepSeek）与向量数据库（Milvus），为用户提供个性化的旅游行程规划服务。

## ✨ 核心功能

- 🤖 **AI 对话式行程规划** —— 通过 WebSocket 实时对话，逐步收集用户需求（目的地、出发地、时间、偏好等），智能生成旅行方案
- 🔍 **RAG 检索增强生成** —— 基于 Milvus 向量数据库存储旅游攻略文档，检索最相关的内容辅助生成高质量行程
- 🧠 **长期记忆** —— 集成 Mem0 实现跨会话的用户偏好记忆，提供个性化推荐
- 🌐 **网络搜索** —— 集成 Tavily 搜索引擎，实时获取最新旅游信息
- 🗺️ **周边搜索** —— 集成高德地图 API，搜索周边 POI（酒店、餐厅等）
- 👤 **用户系统** —— 完整的注册/登录/JWT 鉴权体系
- 📋 **行程管理** —— 支持创建、选择、修改多个行程方案

## 🏗️ 技术架构

```
┌──────────────────────────────────────────────────┐
│                   Frontend (React)                │
│          Ant Design · WebSocket · Axios           │
└──────────────────┬───────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────┐
│               Backend (FastAPI)                   │
│         WebSocket API · RESTful API               │
├───────────────────────────────────────────────────┤
│  LangGraph Workflow  │  RAG Module  │  Tools      │
│  ┌─────────────┐     │  ┌────────┐  │  ┌───────┐  │
│  │ State Graph  │     │  │ Milvus │  │  │Tavily │  │
│  │ Node Process │     │  │ OpenAI │  │  │ AMap  │  │
│  └─────────────┘     │  └────────┘  │  └───────┘  │
├───────────────────────────────────────────────────┤
│  Qwen (DashScope)  │  Mem0 Memory  │  MySQL DB    │
└───────────────────────────────────────────────────┘
```

### 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | React 19, Ant Design 5, React Router v5, Axios, WebSocket |
| **后端** | FastAPI, Uvicorn, SQLAlchemy, WebSocket |
| **AI/LLM** | LangChain, LangGraph, Qwen (通义千问), DeepSeek |
| **向量数据库** | Milvus (Docker), OpenAI Embeddings |
| **记忆模块** | Mem0 |
| **搜索工具** | Tavily Search, 高德地图 API |
| **用户数据库** | MySQL + PyMySQL |
| **认证** | JWT (python-jose), bcrypt |

## 📁 项目结构

```
travel_assistant/
├── main.py                    # FastAPI 应用入口
├── config/
│   └── settings.py            # 全局配置 (API Keys 加载)
├── env/
│   ├── .env.example           # 环境变量模板
│   ├── docker-compose.yml     # Milvus 向量数据库 Docker 编排
│   └── requirements.txt       # Python 依赖
├── src/
│   ├── auth.py                # JWT 鉴权中间件
│   ├── database.py            # 数据库 Session 管理
│   ├── models.py              # SQLAlchemy ORM 模型 (User, Itinerary, UserContext)
│   ├── user_services.py       # 用户业务逻辑
│   ├── service/
│   │   ├── api/
│   │   │   ├── chat.py        # WebSocket 聊天 API (核心对话接口)
│   │   │   └── user.py        # 用户注册/登录 API
│   │   ├── workflow/
│   │   │   ├── state.py       # LangGraph State 定义
│   │   │   ├── node_test_1.py # 对话处理节点 (LLM 调用)
│   │   │   └── graph_test_1.py# LangGraph 工作流编排
│   │   ├── rag/
│   │   │   ├── RAGmodule.py   # Milvus RAG 检索模块
│   │   │   ├── splitter.py    # 文本分割器
│   │   │   └── loader_merged.py # 文档加载器
│   │   ├── tools/
│   │   │   ├── search.py      # Tavily 网络搜索工具
│   │   │   ├── nearby.py      # 高德地图周边搜索
│   │   │   └── generator.py   # RAG 行程生成工具
│   │   ├── prompt/
│   │   │   └── main.py        # Agent 提示词模板
│   │   ├── schemas/
│   │   │   ├── user.py        # 用户数据模型 (Pydantic)
│   │   │   └── itinerary.py   # 行程数据模型 (Pydantic)
│   │   └── utils/
│   │       └── security.py    # 密码哈希 & JWT 工具
│   └── my-app/                # React 前端应用
│       ├── package.json
│       └── src/
│           ├── App.js
│           ├── context/
│           │   └── AuthContext.js   # 认证上下文
│           ├── components/
│           │   └── PrivateRoute.js  # 路由守卫
│           └── pages/
│               ├── LoginPage.js     # 登录页
│               ├── RegisterPage.js  # 注册页
│               ├── Dashboard.js     # 仪表盘
│               └── TravelAssistant.js # AI 助手对话页 (核心页面)
├── data/
│   ├── spider.py              # 旅游攻略爬虫
│   └── processed/             # 处理后的数据
└── frp/                       # FRP 内网穿透配置 (可选)
```

## 🚀 快速开始

### 前置条件

- Python 3.11+
- Node.js 16+
- Docker & Docker Compose
- MySQL 8.0+

### 1. 克隆项目

```bash
git clone https://github.com/<your-username>/travel-assistant.git
cd travel-assistant
```

### 2. 配置环境变量

复制环境变量模板并填写你的 API Key：

```bash
cp env/.env.example env/.env
```

编辑 `env/.env` 文件：

```env
app_name=MyTravelAssistant
DEEPSEEK_API_KEY=your-deepseek-api-key
DASHSCOPE_API_KEY=your-dashscope-api-key
LANGCHAIN_API_KEY=your-langchain-api-key
TAVILY_API_KEY=your-tavily-api-key
MEM0_API_KEY=your-mem0-api-key
OPENAI_API_KEY=your-openai-api-key
AMAP_API_KEY=your-amap-api-key
SECRET_KEY=your-jwt-secret-key
```

### 3. 配置数据库

修改 `src/models.py` 中的数据库连接字符串：

```python
DATABASE_URL = "mysql+pymysql://<user>:<password>@<host>/<database>"
```

然后初始化数据库表：

```bash
python -c "from src.models import Base, engine; Base.metadata.create_all(bind=engine)"
```

### 4. 启动 Milvus 向量数据库

> 需要先修改 `env/docker-compose.yml` 中的 volume 路径为你本地的路径

```bash
cd env
docker-compose up -d
cd ..
```

验证 Milvus 是否启动成功：

```bash
curl http://localhost:9091/healthz
```

### 5. 安装 & 启动后端

```bash
# 创建虚拟环境
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r env/requirements.txt

# 启动后端服务
python main.py
```

后端将在 `http://localhost:8000` 启动，API 文档可访问 `http://localhost:8000/docs`。

### 6. 安装 & 启动前端

```bash
cd src/my-app

# 安装依赖
npm install

# 启动开发服务器
npm start
```

前端将在 `http://localhost:3000` 启动。

### 7. (可选) 数据准备 - 构建 RAG 知识库

如果需要导入旅游攻略数据到向量数据库：

```bash
# 运行爬虫获取数据 (需要配置代理)
python data/spider.py

# 将文档导入 Milvus
python -c "
from src.service.rag.RAGmodule import RAGModule
from src.service.rag.loader_merged import load_merged_docs
from config.settings import settings

rag = RAGModule('travel_guides', settings.OPENAI_API_KEY)
docs = load_merged_docs('data/processed/json/your_data.json')
for doc in docs:
    rag.insert(doc.page_content, doc_id='travel_guide')
"
```

## 📡 API 接口

### REST API

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/users/register` | 用户注册 |
| `POST` | `/users/login` | 用户登录（返回 JWT Token） |
| `GET` | `/users/me` | 获取当前用户信息（需 Token） |

### WebSocket API

| 路径 | 说明 |
|------|------|
| `ws://host:8000/chat/ws/itinerary?user_name=xxx` | AI 旅游助手对话 |

**WebSocket 消息格式：**

```json
// 发送 (纯文本)
"我想去北京旅行，从上海出发"

// 接收
{"role": "assistant", "content": "好的！我来帮您规划从上海到北京的旅行..."}
{"role": "System", "content": "请选择行程或创建行程"}
```

## 🔧 配置说明

### 修改 CORS 配置

在 `main.py` 中修改 `ALLOWED_ORIGINS` 以匹配你的前端域名：

```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://your-domain.com"
]
```

### 修改前端 API 地址

在 `src/my-app/src/context/AuthContext.js` 和 `src/my-app/src/pages/TravelAssistant.js` 中修改后端地址：

```javascript
// AuthContext.js
const response = await axios.post('http://your-backend-host:8000/users/login', ...);

// TravelAssistant.js
const socket = new WebSocket(`ws://your-backend-host:8000/chat/ws/itinerary?user_name=${user.username}`);
```

## 🔑 获取 API Keys

| 服务 | 用途 | 获取地址 |
|------|------|----------|
| DashScope (通义千问) | LLM 对话生成 | https://dashscope.console.aliyun.com/ |
| OpenAI | 文本 Embedding | https://platform.openai.com/ |
| Tavily | 网络搜索 | https://tavily.com/ |
| Mem0 | 长期记忆 | https://mem0.ai/ |
| 高德地图 | POI 周边搜索 | https://lbs.amap.com/ |

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
