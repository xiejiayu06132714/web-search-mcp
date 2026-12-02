import asyncio
from mcp.client.sse import sse_client
from mcp import ClientSession


async def main():
    async with sse_client('http://localhost:9000/sse') as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            res = await session.call_tool('web_search', {'query': '查询重庆两江新区2026.12.2天气'})
            for item in res.content:
                if item.type == 'text':
                    print(item.text)


if __name__ == '__main__':
    asyncio.run(main())
