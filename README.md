# web-search-mcp

基于智谱（GLM）Web Search API 的 MCP（Model Context Protocol）联网搜索服务。通过 SSE 传输协议对外提供 `web_search` 工具，供任意 MCP 客户端（如 Claude Desktop、Cherry Studio、IDE 助手等）调用，实现互联网实时搜索。

## 功能特性

- **联网搜索**：调用智谱 `web_search` 接口，返回网页标题、链接、来源、发布时间、正文摘要等结构化结果
- **多搜索引擎**：支持基础版（`search_std`）、高阶版（`search_pro`）、搜狗（`search_pro_sogou`）、夸克（`search_pro_quark`）
- **时间范围过滤**：可限定一天内 / 一周内 / 一月内 / 一年内 / 不限时间的搜索结果
- **内容详略控制**：`medium` 返回摘要，`high` 返回更详细的网页内容
- **SSE 传输**：服务以 SSE 方式运行在 `http://0.0.0.0:9000`，支持远程 / 局域网接入
- **完善的错误处理**：网络异常、非 JSON 响应、业务错误码（1701 并发上限 / 1702 无可用引擎 / 1703 无有效数据）均转换为友好的工具错误提示

## 项目结构

```
web-search-mcp/
├── server.py        # MCP 服务端，注册 web_search 工具并以 SSE 方式启动
├── client.py        # 测试客户端，演示通过 SSE 连接并调用 web_search
├── .env             # 环境变量（ZHIPU_API_KEY）
├── pyproject.toml   # 项目依赖定义
└── README.md
```

## 环境要求

- Python >= 3.10
- 依赖：`mcp>=2.3.0`、`httpx>=0.29.0`、`python-dotenv>=1.2.4`
- 智谱开放平台 API Key（在 [open.bigmodel.cn](https://open.bigmodel.cn) 申请）

## 快速开始

### 1. 安装依赖

```bash
# 使用 uv（推荐）
uv sync

# 或使用 pip
pip install "mcp>=2.3.0" "httpx>=0.29.0" "python-dotenv>=1.2.4"
```

### 2. 配置 API Key

在项目根目录的 `.env` 文件中配置：

```env
ZHIPU_API_KEY=你的智谱APIKey
```

### 3. 启动服务

```bash
uv run server.py
```

服务启动后监听 `0.0.0.0:9000`，SSE 端点为 `http://localhost:9000/sse`。

### 4. 测试调用

另开一个终端运行测试客户端：

```bash
uv run client.py
```

客户端会连接 SSE 端点，调用 `web_search` 工具并打印搜索结果。

## 工具说明

### `web_search`

搜索互联网内容，返回网页标题、链接、摘要等结构化结果。

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `query` | str | 必填 | 搜索内容，超过 70 字符会被自动截断 |
| `count` | int | `5` | 返回结果条数，自动限制在 1-50 之间 |
| `recency` | str | `noLimit` | 时间范围：`oneDay` / `oneWeek` / `oneMonth` / `oneYear` / `noLimit` |
| `content_size` | str | `medium` | 内容详略：`medium` 摘要 / `high` 详细内容 |
| `search_engine` | str | `search_std` | 搜索引擎：`search_std` / `search_pro` / `search_pro_sogou` / `search_pro_quark` |

返回值为文本格式的搜索结果列表，每条包含标题、链接、来源、发布时间（如有）和内容，条目之间以空行分隔。

## 在 MCP 客户端中接入

支持 SSE 的 MCP 客户端可按如下方式配置（以通用 JSON 配置为例）：

```json
{
  "mcpServers": {
    "web-search": {
      "type": "sse",
      "url": "http://localhost:9000/sse"
    }
  }
}
```

配置完成后，客户端即可自动发现并调用 `web_search` 工具。

## 错误码说明

| 错误码 | 含义 |
| --- | --- |
| 1701 | 网络搜索并发已达上限，请稍后重试或减少并发请求 |
| 1702 | 系统未找到可用的搜索引擎服务，请检查配置或联系管理员 |
| 1703 | 搜索引擎未返回有效数据，请调整查询条件 |

未配置 `ZHIPU_API_KEY`、网络请求失败或接口返回非 JSON 响应时，也会返回对应的错误提示。