# RAG Agentic Retrieval System - Architecture Document

## 1. System Overview

**Project Name:** RAG Agentic Retrieval
**Type:** Retrieval-Augmented Generation Intelligence System
**Core Functionality:** Multi-data source fusion retrieval with ReAct-style reasoning loop
**Language:** Python

### Key Features

- Multi-data source intelligent routing
- ReAct (Reasoning + Action) loop with max 10 iterations
- Semantic vector search with embedding support
- Full-text keyword search via SQLite FTS5
- Business data analytics (revenue, orders, customers)
- Code and SDK documentation retrieval
- Application log analysis

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Main Entry                         │
│                    (src/main.py)                        │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              ReactController                            │
│         (src/agents/react_controller.py)                │
│                                                      │
│  ┌─────────────────────────────────────────────────┐   │
│  │  ReAct Loop (max 10 iterations)                 │   │
│  │                                                 │   │
│  │   ┌───────────────┐    ┌──────────────────┐    │   │
│  │   │ ModelClient   │───▶│   LLM (MiniMax)  │    │   │
│  │   │ (thinking)    │    │                  │    │   │
│  │   └───────────────┘    └────────┬─────────┘    │   │
│  │                                 │              │   │
│  │   ┌───────────────┐    ┌────────▼─────────┐    │   │
│  │   │PromptBuilder  │◀───│   Parse Action   │    │   │
│  │   │(history+obs)  │    │                 │    │   │
│  │   └───────────────┘    └────────┬─────────┘    │   │
│  │                                 │              │   │
│  │   ┌───────────────┐    ┌────────▼─────────┐    │   │
│  │   │  Observations │◀───│  Execute Search  │    │   │
│  │   │  (history)    │    │                 │    │   │
│  │   └───────────────┘    └──────────────────┘    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              Data Source Layer                          │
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
│              Storage Layer                              │
│           (src/storage/database.py)                    │
│                                                      │
│  ┌─────────────────────────────────────────────┐      │
│  │              SQLite Database                 │      │
│  │  - products, customers, orders              │      │
│  │  - app_logs, audit_logs                     │      │
│  │  - code_snippets, revenue                   │      │
│  │  - vectors, documents_fts (FTS5)            │      │
│  └─────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Component Details

### 3.1 Entry Point - `src/main.py`

Interactive CLI interface that:
- Creates `ReactController` instance
- Prompts user for queries
- Displays answers and debug info

### 3.2 ReactController - `src/agents/react_controller.py`

**Purpose:** Orchestrates the ReAct reasoning loop

**Key Attributes:**
| Attribute | Type | Description |
|-----------|------|-------------|
| `query` | `str` | Current user query |
| `iteration` | `int` | Current iteration count (max 10) |
| `max_iterations` | `int` | Config limit (from `config.py`) |
| `observations` | `List[str]` | History of search results |
| `actions_taken` | `List[str]` | History of actions performed |
| `data_sources` | `Dict[str, BaseDataSource]` | 7 data source instances |
| `model_client` | `ModelClient` | LLM communication |
| `prompt_builder` | `PromptBuilder` | Context assembly |

**ReAct Loop Flow:**
```
Iteration Start
    │
    ▼
┌───────────────────────────┐
│ Build messages with       │
│ query + observations      │
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ Call LLM (MiniMax)        │
│ Get response with         │
│ reasoning + action        │
└─────────────┬─────────────┘
              │
              ▼
┌───────────────────────────┐
│ Parse action              │
│ ACTION: type              │
│ PARAMS: query/args        │
└─────────────┬─────────────┘
              │
              ▼
    ┌─────────┴─────────┐
    │                     │
    ▼                     ▼
┌──────────┐        ┌──────────────┐
│ finish   │        │ search_xxx   │
│ answer   │        │              │
└──────────┘        └──────┬───────┘
                             │
                             ▼
                    ┌───────────────────┐
                    │ Execute search    │
                    │ via data source   │
                    └──────┬───────────┘
                             │
                             ▼
                    ┌───────────────────┐
                    │ Append result to  │
                    │ observations      │
                    └──────┬───────────┘
                             │
                             ▼
                    Next Iteration
```

### 3.3 ModelClient - `src/agents/model_client.py`

**Purpose:** Handles LLM API communication

**Key Methods:**
| Method | Description |
|--------|-------------|
| `chat(messages)` | Send messages to MiniMax API, fallback to mock if no API key |
| `parse_action(response)` | Extract `ACTION:`, `QUERY:`, `ANSWER:` from LLM response |

**API Configuration (from `config.py`):**
- URL: `https://api.minimax.chat/v1/text/chatcompletion_v2`
- Model: `MiniMax-M2.7`
- Max Tokens: 2000
- Temperature: 0.7

### 3.4 PromptBuilder - `src/agents/prompt_builder.py`

**Purpose:** Constructs prompts with system context and history

**System Prompt includes:**
- Data source definitions (sqlite, vector, keyword, logs, code, sdk, revenue)
- ReAct loop explanation
- Action format specifications

**Message Building:**
- Without history: Query only
- With history: Query + observations (formatted as `观察 1: ...`)

### 3.5 Data Sources

All data sources inherit from `BaseDataSource` (strategy pattern).

| Data Source | File | Description |
|-------------|------|-------------|
| SQLite | `sqlite_source.py` | Products, customers, orders tables |
| Vector | `vector_source.py` | Semantic search via embeddings (cosine similarity) |
| Keyword | `keyword_source.py` | FTS5 full-text search |
| Logs | `log_source.py` | app_logs, audit_logs search |
| Code | `code_source.py` | code_snippets with language filter |
| SDK | `sdk_source.py` | Internal API documentation |
| Revenue | `revenue_source.py` | Financial data with period/region/category filters |

**Base Interface:**
```python
class BaseDataSource(ABC):
    @abstractmethod
    def search(query: str, params: Dict) -> List[SearchResult]

    @abstractmethod
    def format_results(results: List[SearchResult]) -> str
```

### 3.6 Storage Layer - `src/storage/database.py`

**Pattern:** Singleton

**Key Methods:**
| Method | Description |
|--------|-------------|
| `get_instance()` | Returns singleton instance |
| `connect()` | Get SQLite connection (thread-safe) |
| `fetch_all(query, params)` | Execute query, return all rows as dicts |
| `fetch_one(query, params)` | Execute query, return first row as dict |
| `init_schema()` | Create all tables if not exist |

**Tables:**
| Table | Purpose |
|-------|---------|
| `products` | Product catalog (id, name, category, price, stock) |
| `customers` | Customer info (id, name, email, tier) |
| `orders` | Order records (id, customer_id, product_id, quantity, total_price, status) |
| `app_logs` | Application logs (id, timestamp, level, source, message, metadata) |
| `audit_logs` | Audit trail (id, timestamp, user_id, action, resource, details) |
| `code_snippets` | Code storage (id, filename, language, content, docstring) |
| `revenue` | Revenue records (id, period, region, product_category, revenue, units_sold, cost, profit) |
| `sales_targets` | Sales targets (id, region, quarter, target, actual) |
| `vectors` | Vector embeddings (id, source_type, source_id, content, embedding, metadata) |
| `documents_fts` | FTS5 virtual table for keyword search |

---

## 4. Configuration - `src/config.py`

```python
# Paths
DATABASE_PATH = "data/rag_database.db"  # SQLite database location

# API Keys
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# API Endpoints
MINIMAX_CHAT_URL = "https://api.minimax.chat/v1/text/chatcompletion_v2"
DASHSCOPE_EMBED_URL = "https://api.minimax.chat/v1/embeddings"

# Models
CHAT_MODEL = "MiniMax-M2.7"
EMBEDDING_MODEL = "embo01"
EMBEDDING_DIMENSIONS = 1536

# Settings
MAX_TOKENS = 2000
TEMPERATURE = 0.7
MAX_ITERATIONS = 10  # ReAct loop limit
```

---

## 5. Directory Structure

```
d:\project\rag-agentic-retrieval\
├── CLAUDE.md                 # Project instructions + warnings
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── data\
│   └── rag_database.db      # SQLite database file
├── logs\                     # Application logs
├── scripts\
│   ├── init_database.py     # Database initialization
│   ├── generate_data.py     # Sample data generation
│   └── seed_vectors.py      # Vector embedding seeding
├── src\
│   ├── __init__.py
│   ├── main.py              # Entry point (CLI)
│   ├── config.py            # Configuration
│   ├── agents\
│   │   ├── __init__.py
│   │   ├── model_client.py   # LLM API client
│   │   ├── prompt_builder.py # Prompt construction
│   │   └── react_controller.py # ReAct orchestration
│   ├── data_sources\
│   │   ├── __init__.py
│   │   ├── base.py          # Abstract base class
│   │   ├── sqlite_source.py
│   │   ├── vector_source.py
│   │   ├── keyword_source.py
│   │   ├── log_source.py
│   │   ├── code_source.py
│   │   ├── sdk_source.py
│   │   └── revenue_source.py
│   ├── storage\
│   │   ├── __init__.py
│   │   └── database.py      # SQLite singleton
│   ├── utils\
│   │   ├── __init__.py
│   │   ├── embedding.py     # Embedding utilities
│   │   └── logger.py        # Logging utilities
│   └── data\
│       └── __init__.py
├── tests\                    # Test suite (empty)
└── docs\                    # Documentation (empty)
```

---

## 6. Data Flow Example

**Query:** "电子产品有哪些？"

```
1. User input → ReactController.process()
2. Build messages with query (no history yet)
3. Call LLM → Get response:
   THINH: 我应该搜索SQLite数据库中的产品。
   ACTION: search_sqlite
   QUERY: SELECT name, category, price FROM products WHERE category = 'Electronics' LIMIT 10
4. Parse action → action="search_sqlite", params={query: "..."}
5. Execute _execute_search("search_sqlite", params)
   → SQLiteDataSource.search(query)
   → db.fetch_all("SELECT ...")
6. Format results → "SQLite Results:\n1. name=iPhone, category=Electronics, price=999.0\n..."
7. Append to observations
8. Next iteration: Build messages with observations
9. Call LLM → "ACTION: finish\nANSWER: 电子产品包括：iPhone (价格: $999)..."
10. Return answer to user
```

---

## 7. Dependencies

```
# requirements.txt
requests         # HTTP client for API calls
python-dotenv    # .env file loading
numpy            # Vector similarity calculations
```

---

## 9. Web UI Architecture - `app.py`

**Purpose:** Provide a web interface for the RAG system

**Tech Stack:**
- Flask (lightweight Python web framework)
- Vanilla HTML/CSS/JavaScript (no build step)
- AJAX for API communication

**Files:**
| File | Description |
|------|-------------|
| `app.py` | Flask application with `/` and `/api/query` endpoints |
| `templates/index.html` | Main UI page with query input, thinking display, answer display |
| `static/style.css` | Modern, clean styling |

**API Endpoint:**

**POST /api/query**
```json
Request:
{
  "query": "电子产品有哪些？"
}

Response:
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

**UI Layout:**
```
┌──────────────────────────────────────────────────────────┐
│  RAG Agentic Retrieval              [Status: Ready]     │
├──────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────┐   │
│  │ 问题输入                                    [发送] │ │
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

**Run the Web UI:**
```bash
python app.py
# Open http://localhost:5000 in browser
```

---

## 10. Future Considerations

- Add `docs/` directory for detailed documentation
- Implement comprehensive test suite under `tests/`
- Add async support for parallel data source queries
- Consider Redis caching layer for vector search optimization
- Add rate limiting and retry logic for API calls