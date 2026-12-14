import asyncio,sys,json
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
import bridge as b

async def main():
    params=StdioServerParameters(command=sys.executable,args=[str(b.ROOT/"bridge.py")])
    async with stdio_client(params) as (r,w), ClientSession(r,w) as s:
        await s.initialize()
        print([t.name for t in (await s.list_tools()).tools],flush=True)
        async def call(tool, **kwargs):
            res=await s.call_tool(tool,kwargs)
            if res.isError:
                raise RuntimeError(res.content[0].text)
            return res.content[0].text
        print(await call("list_agents"),flush=True)
        if len(sys.argv)==1:
            return
        path=b.authorize(b.ROOT/"demo")
        await call("create_project",name="demo",path=str(path))
        tid=await call("create_task",project="demo",goal="在当前目录创建 add.py，实现 add(a,b) 返回两数之和，创建 test_add.py 以 unittest 测试正数和负数，执行测试。已存在则检查并测试。")
        print(await call(sys.argv[1],task_id=tid),flush=True)
        for _ in range(90):
            info=json.loads(await call("get_result",task_id=tid))
            if info["status"] not in ("queued","running"):
                print(info,flush=True)
                return
            await asyncio.sleep(2)

if __name__=="__main__":
    asyncio.run(main())
