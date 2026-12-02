# sse_web_search.py
import os
from dotenv import load_dotenv
from typing import Literal

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

app = MCPServer('web-search')

WEB_SEARCH_URL = 'https://open.bigmodel.cn/api/paas/v4/web_search'

# 文档定义的业务错误码
ERROR_MESSAGES = {
    '1701': '网络搜索并发已达上限，请稍后重试或减少并发请求',
    '1702': '系统未找到可用的搜索引擎服务，请检查配置或联系管理员',
    '1703': '搜索引擎未返回有效数据，请调整查询条件',
}

load_dotenv()

@app.tool()
async def web_search(
        query: str,
        count: int = 5,
        recency: Literal['oneDay', 'oneWeek', 'oneMonth', 'oneYear', 'noLimit'] = 'noLimit',
        content_size: Literal['medium', 'high'] = 'medium',
        search_engine: Literal['search_std', 'search_pro', 'search_pro_sogou', 'search_pro_quark'] = 'search_std',
) -> str:
    """
    搜索互联网内容，返回网页标题、链接、摘要等结构化结果
    Args:
    query: 要搜索的内容，不超过70个字符
    count: 返回结果条数，1-50，默认5
    recency: 搜索时间范围，oneDay/oneWeek/oneMonth/oneYear/noLimit，默认noLimit
    content_size: 内容详略，medium返回摘要，high返回详细内容，默认medium
    search_engine: 搜索引擎，search_std基础版/search_pro高阶版/search_pro_sogou搜狗/search_pro_quark夸克
    Returns:
    搜索结果的总结
    """
    api_key = os.environ.get('ZHIPU_API_KEY')
    if not api_key:
        raise ToolError('未配置环境变量 ZHIPU_API_KEY，请在启动 server 的终端中设置智谱 API Key')

    payload = {
        'search_query': query[:70],  # 文档要求 query 不超过70字符
        'search_engine': search_engine,
        'search_intent': False,  # MCP 调用即明确搜索意图，跳过意图识别
        'count': max(1, min(count, 50)),
        'search_recency_filter': recency,
        'content_size': content_size,
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                WEB_SEARCH_URL,
                headers={'Authorization': f'Bearer {api_key}'},
                json=payload,
            )
    except httpx.RequestError as exc:
        raise ToolError(f'网络请求失败: {exc}') from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise ToolError(f'接口返回非 JSON 响应 [{response.status_code}]: {response.text[:200]}') from exc

    if response.status_code != 200 or 'error' in data:
        error = data.get('error', {})
        code = str(error.get('code', response.status_code))
        message = error.get('message', response.text)
        raise ToolError(f'搜索失败 [{code}]: {ERROR_MESSAGES.get(code, message)}')

    search_results = data.get('search_result') or []
    if not search_results:
        return '未搜索到相关结果，请调整查询条件'

    res_data = []
    for result in search_results:
        parts = [
            f"标题: {result.get('title', '')}",
            f"链接: {result.get('link', '')}",
        ]
        if result.get('media'):
            parts.append(f"来源: {result['media']}")
        if result.get('publish_date'):
            parts.append(f"发布时间: {result['publish_date']}")
        parts.append(f"内容: {result.get('content', '')}")
        res_data.append('\n'.join(parts))

    return '\n\n\n'.join(res_data)


if __name__ == '__main__':
    app.run(transport='sse', host='0.0.0.0', port=9000)
