"""Optional interoperability test using an existing Python MCP SDK."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

base = Path(__file__).resolve().parents[1]


async def main():
    with tempfile.TemporaryDirectory(prefix="HARNESS MCP ") as tmp:
        home = Path(tmp).resolve()
        env = dict(HOME=str(home), USERPROFILE=str(home))
        subprocess.run([sys.executable, str(base/"install.py"), "gigacode", "--apply", "--mcp", "--work"],
                       env=dict(os.environ, **env), check=True, stdout=subprocess.PIPE)
        cfg = json.loads((home/".gigacode/settings.json").read_bytes())["mcpServers"]["harness"]
        params = StdioServerParameters(**cfg, env=env)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                init = await session.initialize()
                print(init.serverInfo.name, init.serverInfo.version, init.protocolVersion)
                tools = await session.list_tools()
                assert len(tools.tools) == 6

                async def call(name, expect_error=False, **args):
                    result = await session.call_tool(name, arguments=args)
                    assert bool(result.isError) == expect_error, result
                    return {} if expect_error else json.loads(result.content[0].text)

                key = "DEMO-17"
                args = dict(key=key, repo="catalog", mode="dev", text="Нужен выбор роли")
                a = await call("task_get", key=key)
                assert a["rev"] == "new"
                b = await call("task_save", **args, rev=a["rev"], stage="approval")
                await call("task_save", **args, rev=b["rev"], stage="working", expect_error=True)
                c = await call("task_save", **args, rev=b["rev"], stage="working", approval="approved")
                d = await call("task_save", **args, rev=c["rev"], stage="handoff", evidence="test OK")
                assert d["read_back"] and home in Path(d["path"]).parents
                assert (await call("task_get", key=key))["rev"] == d["rev"]
                for kind in ("knowledge", "proposal"):
                    r = await call(kind+"_save", key="catalog", rev="new", text="Новое правило", evidence="case")
                    assert r["read_back"]
                    assert "правило" in (await call(kind+"_get", key="catalog"))["text"]
                print("All six MCP tools and denied transition OK")


if __name__ == "__main__":
    asyncio.run(main())
