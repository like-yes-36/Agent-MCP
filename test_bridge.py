import asyncio,unittest,uuid
from unittest.mock import patch
import bridge as b
import worker as w

class BridgeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp=b.DATA/"checks"/uuid.uuid4().hex
        self.tmp.mkdir(parents=True)
        change=patch.object(b,"DATA",self.tmp)
        change.start()
        self.addCleanup(change.stop)
        with b.db() as c:
            c.executescript("create table messages(task,agent,body); create table tasks(id,status,step,project,mode,created); insert into tasks values('case','running',0,'p','workflow','');")
        self.root=self.tmp/"src"
        self.root.mkdir()
        self.task=dict(path=str(self.root),id="case",mode="workflow",goal="add")
        self.calls=[]
        self.pass_at=2

    async def fake(self,tid,agent,cwd,prompt):
        self.calls.append(agent)
        if agent=="codex":
            if len(self.calls)>1:
                self.assertIn("check zero",prompt)
            (cwd/"add.py").write_text("x=2")
            return "tests run"
        self.assertIn("tests run",prompt)
        self.assertTrue((cwd/"add.py").exists())
        (cwd/"add.py").write_text("review must not publish")
        if self.calls.count(agent)>=self.pass_at:
            return '{"verdict":"pass","summary":"ok"}'
        return '{"verdict":"fix","summary":"check zero"}'

    async def test_repair(self):
        await w.execute(self.task,self.fake)
        self.assertEqual(self.calls,["codex","deepseek"]*2)
        self.assertEqual((self.root/"add.py").read_text(),"x=2")

    async def test_limit(self):
        self.pass_at=5
        with self.assertRaises(w.Pause):
            await w.execute(self.task,self.fake)
        self.assertEqual(len(self.calls),8)
        self.assertFalse((self.root/"add.py").exists())

    async def test_stop(self):
        b.stop_task("case")
        with self.assertRaises(asyncio.CancelledError):
            await w.execute(self.task,self.fake)
        self.assertFalse(self.calls)

    def test_conflict_and_delete(self):
        src=self.root/"main.py"
        src.write_text("old")
        first=w.snapshot(self.root)
        with self.assertRaises(w.Pause):
            w.publish(self.root,first,{})
        src.write_text("new")
        with self.assertRaises(w.Pause):
            w.publish(self.root,first,first)
        self.assertEqual(src.read_text(),"new")

    def test_sensitive(self):
        (self.root/".env").write_text("password=not-real")
        self.assertEqual(w.snapshot(self.root),{})
        (self.root/"bad.py").write_text("api_key='test'")
        with self.assertRaises(w.Pause):
            w.snapshot(self.root)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            b.start_workflow("case")
