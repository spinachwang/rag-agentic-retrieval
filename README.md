# RAG Agentic Retrieval System - 架构文档

## 1. 系统概述

**项目名称：** RAG Agentic Retrieval
**类型：** 检索增强生成智能系统
**核心功能：** 多数据源融合检索 + ReAct 推理循环
**语言：** Python

### 核心特性

- 多数据源智能路由
- ReAct（推理 + 行动）循环，最多 10 次迭代
- 基于 embedding 的语义向量搜索
- SQLite FTS5 全文关键词搜索
- 业务数据分析（营收、订单、客户）
- 代码和 SDK 文档检索
- 应用日志分析

---

## 2. 高层架构

```
┌─────────────────────────────────────────────────────────┐
│                      入口                               │
│                    (src/main.py)                        │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              ReactController                             │
│         (src/agents/react_controller.py)                │
│                                                      │
│  ┌─────────────────────────────────────────────────┐   │
│  │  ReAct 循环（最多 10 次迭代）                    │   │
│  │                                                 │   │
│  │   ┌───────────────┐    ┌──────────────────┐    │   │
│  │   │ ModelClient   │───▶│   LLM (MiniMax)  │    │   │
│  │   │ (思考)        │    │                  │    │   │
│  │   └───────────────┘    └────────┬─────────┘    │   │
│  │                                 │              │   │
│  │   ┌───────────────┐    ┌────────▼─────────┐    │   │
│  │   │PromptBuilder  │◀───│   解析动作        │    │   │
│  │   │(历史+观察)     │    │                 │    │   │
│  │   └───────────────┘    └────────┬─────────┘    │   │
│  │                                 │              │   │
│  │   ┌───────────────┐    ┌────────▼─────────┐    │   │
│  │   │  观察结果      │◀───│   执行搜索       │    │   │
│  │   │  (历史)        │    │                 │    │   │
│  │   └───────────────┘    └──────────────────┘    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              数据源层                                    │
│         (src/data_sources/)                            │
│                                                      │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐       │
│  │ SQLite  │ │ Vector  │ │ Keyword │ │  Logs   │       │
│  │         │ │         │ │  (FTS5) │ │         │       │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘       │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐                   │
│  │  Code   │ │   SDK   │ │ Revenue │                   │
│  │         │ │         │ │         │                   │
│  └─────────┘ └─────────┘ └─────────┘                   │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              存储层                                      │
│           (src/storage/database.py)                    │
│                                                      │
│  ┌─────────────────────────────────────────────┐      │
│  │              SQLite 数据库                    │      │
│  │  - products, customers, orders              │      │
│  │  - app_logs, audit_logs                     │      │
│  │  - code_snippets, revenue                   │      │
│  │  - vectors, documents_fts (FTS5)            │      │
│  └─────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

---

## 3. 组件详情

### 3.1 入口 - `src/main.py`

交互式 CLI 界面：
- 创建 `ReactController` 实例
- 提示用户输入查询
- 显示回答和调试信息

### 3.2 ReactController - `src/agents/react_controller.py`

**职责：** 编排 ReAct 推理循环

**关键属性：**
| 属性 | 类型 | 说明 |
|-----------|------|-------------|
| `query` | `str` | 当前用户查询 |
| `iteration` | `int` | 当前迭代次数（最多 10 次） |
| `max_iterations` | `int` | 配置限制（来自 `config.py`） |
| `observations` | `List[str]` | 搜索结果历史 |
| `actions_taken` | `List[str]` | 执行动作历史 |
| `data_sources` | `Dict[str, BaseDataSource]` | 7 个数据源实例 |
| `model_client` | `ModelClient` | LLM 通信 |
| `prompt_builder` | `PromptBuilder` | 上下文组装 |

**ReAct 循环流程：**
```
迭代开始
    │
    ▼
┌───────────────────────────┐
│ 构建消息                   │
│ 查询 + 观察结果            │
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ 调用 LLM (MiniMax)       │
│ 获取响应                  │
│ 包含推理 + 动作          │
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ 解析动作                  │
│ ACTION: 类型               │
│ PARAMS: 查询/参数          │
└─────────────┬─────────────┘
              │
              ▼
    ┌─────────┴─────────┐
    │                     │
    ▼                     ▼
┌──────────┐        ┌──────────────┐
│ finish   │        │ search_xxx   │
│ 回答     │        │              │
└──────────┘        └──────┬───────┘
                             │
                             ▼
                    ┌───────────────────┐
                    │ 通过数据源        │
                    │ 执行搜索          │
                    └──────┬───────────┘
                             │
                             ▼
                    ┌───────────────────┐
                    │ 追加结果到         │
                    │ 观察历史          │
                    └──────┬───────────┘
                             │
                             ▼
                    下一迭代
```

### 3.3 ModelClient - `src/agents/model_client.py`

**职责：** 处理 LLM API 通信

**关键方法：**
| 方法 | 说明 |
|--------|-------------|
| `chat(messages)` | 发送消息到 MiniMax API，无 API key 时使用 mock |
| `parse_action(response)` | 从 LLM 响应中提取 `ACTION:`、`QUERY:`、`ANSWER:` |

**API 配置（来自 `config.py`）：**
- URL: `https://api.minimax.chat/v1/text/chatcompletion_v2`
- 模型: `MiniMax-M2.7`
- 最大 Token: 2000
- Temperature: 0.7

### 3.4 PromptBuilder - `src/agents/prompt_builder.py`

**职责：** 构建包含系统上下文和历史的 prompt

**System Prompt 包含：**
- 数据源定义（sqlite, vector, keyword, logs, code, sdk, revenue）
- ReAct 循环说明
- 动作格式规范

**消息构建：**
- 无历史时：仅包含查询
- 有历史时：查询 + 观察结果（格式化为 `观察 1: ...`）

### 3.5 数据源

所有数据源继承自 `BaseDataSource`（策略模式）。

| 数据源 | 文件 | 说明 |
|-------------|------|-------------|
| SQLite | `sqlite_source.py` | 产品、客户、订单表 |
| Vector | `vector_source.py` | 基于 embedding 的语义搜索（余弦相似度） |
| Keyword | `keyword_source.py` | FTS5 全文搜索 |
| Logs | `log_source.py` | 应用日志、审计日志搜索 |
| Code | `code_source.py` | 代码片段，支持语言过滤 |
| SDK | `sdk_source.py` | 内部 API 文档 |
| Revenue | `revenue_source.py` | 财务数据，支持时期/地区/类别过滤 |

**基础接口：**
```python
class BaseDataSource(ABC):
    @abstractmethod
    def search(query: str, params: Dict) -> List[SearchResult]

    @abstractmethod
    def format_results(results: List[SearchResult]) -> str
```

### 3.6 存储层 - `src/storage/database.py`

**模式：** 单例

**关键方法：**
| 方法 | 说明 |
|--------|-------------|
| `get_instance()` | 返回单例实例 |
| `connect()` | 获取 SQLite 连接（线程安全） |
| `fetch_all(query, params)` | 执行查询，返回所有行作为字典 |
| `fetch_one(query, params)` | 执行查询，返回第一行作为字典 |
| `init_schema()` | 如果不存在则创建所有表 |

**数据表：**
| 表名 | 用途 |
|-------|---------|
| `products` | 产品目录 (id, name, category, price, stock) |
| `customers` | 客户信息 (id, name, email, tier) |
| `orders` | 订单记录 (id, customer_id, product_id, quantity, total_price, status) |
| `app_logs` | 应用日志 (id, timestamp, level, source, message, metadata) |
| `audit_logs` | 审计日志 (id, timestamp, user_id, action, resource, details) |
| `code_snippets` | 代码存储 (id, filename, language, content, docstring) |
| `revenue` | 营收记录 (id, period, region, product_category, revenue, units_sold, cost, profit) |
| `sales_targets` | 销售目标 (id, region, quarter, target, actual) |
| `vectors` | 向量 embedding (id, source_type, source_id, content, embedding, metadata) |
| `documents_fts` | FTS5 虚拟表用于关键词搜索 |

---

## 4. 配置 - `src/config.py`

```python
# 路径
DATABASE_PATH = "data/rag_database.db"  # SQLite 数据库位置

# API Keys
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# API 端点
MINIMAX_CHAT_URL = "https://api.minimax.chat/v1/text/chatcompletion_v2"
DASHSCOPE_EMBED_URL = "https://api.minimax.chat/v1/embeddings"

# 模型
CHAT_MODEL = "MiniMax-M2.7"
EMBEDDING_MODEL = "embo01"
EMBEDDING_DIMENSIONS = 1536

# 设置
MAX_TOKENS = 2000
TEMPERATURE = 0.7
MAX_ITERATIONS = 10  # ReAct 循环限制
```

---

## 5. 目录结构

```
d:\project\rag-agentic-retrieval\
├── CLAUDE.md                 # 项目说明 + 警告
├── requirements.txt          # Python 依赖
├── .env.example              # 环境变量模板
├── app.py                    # Web UI 入口
├── data\
│   └── rag_database.db      # SQLite 数据库文件
├── logs\                     # 应用日志
├── scripts\
│   ├── init_database.py     # 数据库初始化
│   ├── generate_data.py     # 生成示例数据
│   └── seed_vectors.py      # 向量 embedding 播种
├── src\
│   ├── __init__.py
│   ├── main.py              # 入口（CLI）
│   ├── config.py            # 配置
│   ├── agents\
│   │   ├── __init__.py
│   │   ├── model_client.py   # LLM API 客户端
│   │   ├── prompt_builder.py # Prompt 构建
│   │   └── react_controller.py # ReAct 编排
│   ├── data_sources\
│   │   ├── __init__.py
│   │   ├── base.py          # 抽象基类
│   │   ├── sqlite_source.py
│   │   ├── vector_source.py
│   │   ├── keyword_source.py
│   │   ├── log_source.py
│   │   ├── code_source.py
│   │   ├── sdk_source.py
│   │   └── revenue_source.py
│   ├── storage\
│   │   ├── __init__.py
│   │   └── database.py      # SQLite 单例
│   ├── utils\
│   │   ├── __init__.py
│   │   ├── embedding.py     # Embedding 工具
│   │   └── logger.py        # 日志工具
│   └── data\
│       └── __init__.py
├── static\
│   └── style.css           # Web UI 样式
├── templates\
│   └── index.html          # Web UI 页面
└── tests\                   # 测试套件
```

---

## 6. 数据流示例

**查询：** "电子产品有哪些？"

```
1. 用户输入 → ReactController.process()
2. 构建消息（暂无历史）
3. 调用 LLM → 获取响应：
   THINH: 我应该搜索SQLite数据库中的产品。
   ACTION: search_sqlite
   QUERY: SELECT name, category, price FROM products WHERE category = 'Electronics' LIMIT 10
4. 解析动作 → action="search_sqlite", params={query: "..."}
5. 执行 _execute_search("search_sqlite", params)
   → SQLiteDataSource.search(query)
   → db.fetch_all("SELECT ...")
6. 格式化结果 → "SQLite 结果:\n1. name=iPhone, category=Electronics, price=999.0\n..."
7. 追加到观察结果
8. 下一迭代：构建消息（包含观察结果）
9. 调用 LLM → "ACTION: finish\nANSWER: 电子产品包括：iPhone (价格: $999)..."
10. 返回回答给用户
```

---

## 7. 依赖

```
# requirements.txt
Flask>=3.0.0        # Web UI 框架
requests>=2.28.0    # HTTP 客户端
python-dotenv>=1.0.0 # .env 文件加载
numpy>=1.24.0       # 向量相似度计算
```

---

## 8. Web UI 架构 - `app.py`

**用途：** 为 RAG 系统提供 Web 界面

**技术栈：**
- Flask（轻量级 Python Web 框架）
- 原生 HTML/CSS/JavaScript（无需构建）
- AJAX 进行 API 通信

**文件：**
| 文件 | 说明 |
|------|-------------|
| `app.py` | Flask 应用，包含 `/` 和 `/api/query` 端点 |
| `templates/index.html` | 主页面，包含查询输入、思考过程、回答展示 |
| `static/style.css` | 现代简洁样式 |

**API 端点：**

**POST /api/query**
```json
请求：
{
  "query": "电子产品有哪些？"
}

响应：
{
  "answer": "电子产品包括：...",
  "thinking": "=== 迭代 1 ===\n模型思考过程:\nTHINH: ...\n...",
  "stats": {
    "iterations": 2,
    "actions": ["search_sqlite", "finish"],
    "total_time": "3.21s"
  }
}
```

**界面布局：**
```
┌──────────────────────────────────────────────────────────┐
│  RAG Agentic Retrieval              [状态: 就绪]         │
├──────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────┐   │
│  │ 问题输入                                    [发送] │   │
│  │ _______________________________________________ │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 思考过程                                          │   │
│  │ [迭代 1] 模型思考: THINH: ...                     │   │
│  │        执行动作: search_sqlite                    │   │
│  │        搜索结果: ...                              │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │ 回答                                              │   │
│  │ 电子产品包括：iPhone, Samsung, ...                 │   │
│  └──────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

**启动 Web UI：**
```bash
python app.py
# 在浏览器中打开 http://localhost:5000
```

---

## 9. 未来展望

- 在 `docs/` 目录添加详细文档
- 实现完整的测试套件
- 添加异步支持实现并行数据源查询
- 考虑添加 Redis 缓存层优化向量搜索
- 为 API 调用添加限流和重试机制