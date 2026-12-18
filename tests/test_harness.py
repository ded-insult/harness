"""Offline regression suite. No user home or corporate service needed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]


class Harness(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="HARNESS клиент ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.local = self.home / ".harness-local"
        self.cfg = self.home / ".gigacode"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.home / ".codex"), COREPACK_ENABLE_NETWORK="0",
                        npm_config_offline="true", CI="true")
        self.script = BASE / "runtime/harness.py"

    def runpy(self, *args, status=0, cwd=None, data=None):
        cp = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=cwd or self.home,
                            env=self.env, input=data, capture_output=True, timeout=60)
        self.assertEqual(cp.returncode, status, (cp.stdout[-800:], cp.stderr[-1200:]))
        return cp

    def cli(self, *args, **opts):
        p = self.runpy(self.script, *args, **opts)
        return json.loads(p.stdout or p.stderr)

    def install(self, *args, **opts):
        return self.runpy(BASE / "install.py", "gigacode", *args, **opts)

    def save(self, stage, rev="new", *extra, repo="producer", mode="dev", status=0):
        return self.cli("task_save", "TEST-1", "--text", "Проверка " + stage, "--repo", repo,
                        "--mode", mode, "--rev", rev, "--stage", stage, *extra, status=status)

    def test_spec_requires_plan_and_consent(self):
        a = self.save("questions", mode="spec")["rev"]
        self.save("working", a, "--approval", "premature", mode="implement", status=1)
        b = self.save("approval", a, mode="spec")["rev"]
        self.save("working", b, mode="spec", status=1)
        self.save("working", b, mode="implement", status=1)
        c = self.save("working", b, "--approval", "agreed", mode="implement")
        self.assertTrue(c["read_back"])
        self.assertFalse(c["state"]["pending"])

    def test_dev_plain_reply(self):
        a = self.save("questions")
        b = self.save("working", a["rev"])
        self.save("verified", b["rev"], status=1)
        self.save("verified", b["rev"], "--evidence", "tests passed")
        self.assertIn("Проверка questions", self.cli("task_get", "TEST-1")["text"])

    def test_handoff(self):
        self.install("--apply", "--work")
        self.script = self.local / "harness.py"
        a = self.save("approval")
        self.save("working", a["rev"], status=1)
        b = self.save("working", a["rev"], "--approval", "approved both repositories")
        self.save("verified", b["rev"], "--evidence", "not here", repo="consumer", status=1)
        c = self.save("handoff", b["rev"], "--evidence", "Widget local only")
        consumer = self.home / "other checkout"
        consumer.mkdir()
        d = self.cli("task_get", "TEST-1", cwd=consumer)
        self.assertIn("Widget local only", d["text"])
        self.assertEqual(c["rev"], d["rev"])
        self.save("blocked", d["rev"], repo="consumer")
        self.assertIn("producer", self.cli("task_get", "TEST-1")["text"])

    def test_parallel_writers(self):
        rev = self.save("working")["rev"]
        args = [sys.executable, "-I", str(self.script), "task_save", "TEST-1",
                "--repo", "producer", "--mode", "dev", "--stage", "working", "--rev", rev, "--text"]
        ps = [subprocess.Popen([*args, str(i)], cwd=self.home, env=self.env,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(4)]
        for proc in ps:
            proc.communicate(timeout=15)
        self.assertEqual(sorted(p.returncode for p in ps), [0, 1, 1, 1])
        self.assertEqual(self.cli("task_get", "TEST-1")["text"].count("<!-- HARNESS "), 2)

    def test_live_doctor(self):
        self.install("--update", "--work", "--mcp", "--apply")
        result = self.install("--work", "--mcp", "--doctor")
        self.assertIn(b"OK local MCP stdio", result.stdout)
        self.assertFalse((self.local/"tasks").exists())
        (self.local/"core/grilling.md").write_bytes(b"edited")
        self.install("--work", "--mcp", "--doctor", status=2)

    def test_isolation(self):
        self.assertEqual("new", self.cli("task_get", "TEST-1")["rev"])
        self.assertFalse(self.local.exists())
        self.save("working")
        self.assertEqual("new", self.cli("task_get", "TEST-1", "--group", "other")["rev"])
        self.assertEqual("new", self.cli("knowledge_get", "TEST-1")["rev"])
        for bad in ("..", "../outside", "bad/key", "NUL", "a\\b", " ", "x" * 101):
            self.cli("task_get", bad, status=1)

    @unittest.skipIf(os.name=="nt", "symlink permissions depend on workstation")
    def test_links(self):
        self.local.mkdir()
        (self.local/"tasks").symlink_to(self.home, target_is_directory=True)
        self.save("working", status=1)
        self.assertFalse((self.home/"local").exists())

    def test_legacy_and_conflict(self):
        task = self.local / "tasks/local/TEST-1.md"
        task.parent.mkdir(parents=True)
        task.write_bytes(b"old note\r\n")
        rev = self.cli("task_get", "TEST-1")["rev"]
        marker = task.with_suffix(".lock")
        marker.mkdir()
        self.save("working", rev, status=1)
        marker.rmdir()
        self.save("working", rev)
        self.save("working", rev, status=1)
        self.assertTrue(task.read_bytes().startswith(b"old note\r\n"))
        self.assertEqual(1, task.read_bytes().count(b"<!-- HARNESS "))

    def test_knowledge_and_proposals(self):
        for kind in ("knowledge", "proposal"):
            self.cli(kind+"_save", "catalog", "--rev", "new", "--text", "rule", "--evidence", "rev 123")
            self.assertIn("rev 123", self.cli(kind+"_get", "catalog")["text"])
        self.assertFalse((self.local/"tasks").exists())

    def test_settings_and_acp(self):
        self.cfg.mkdir()
        s = self.cfg / "settings.json"
        s.write_bytes(b'{"mcpServers":{"local":{"command":"abc"}},"other":true}')
        original = s.read_bytes()
        self.install("--mcp", "--work")
        self.assertEqual(original, s.read_bytes())
        self.install("--mcp", "--work", "--apply")
        self.assertEqual(original, next(self.cfg.glob(".before-harness-*.bak")).read_bytes())
        obj = json.loads(s.read_bytes())
        self.assertTrue(obj["other"])
        self.assertEqual("abc", obj["mcpServers"]["local"]["command"])
        self.assertTrue((self.local/"work.md").is_file())
        acp = self.home / "ACP config"
        acp.mkdir()
        self.install("--apply", "--mcp", "--gigacode-dir", acp)
        self.assertIn(acp.as_posix(), (acp/"GIGACODE.md").read_text(encoding="utf-8"))
        self.install("--doctor", "--mcp", "--gigacode-dir", acp)
        self.install("--mcp", "--work", "--apply")
        self.assertEqual(1, len(list(self.cfg.glob(".before-harness-*.bak"))))
        self.assertEqual(obj["mcpServers"]["harness"],
                         json.loads((acp/"settings.json").read_bytes())["mcpServers"]["harness"])

    def test_bad_settings(self):
        self.cfg.mkdir()
        for value in (b'{',b'{"mcpServers":{"harness":{}}}',b'{"a":1,"a":2}'):
            s = self.cfg/"settings.json"
            s.write_bytes(value)
            self.install("--mcp", "--apply", status=1)
            self.assertEqual(value, s.read_bytes())
            self.assertFalse(self.local.exists())

    def test_tools(self):
        self.cfg.mkdir()
        file = self.cfg/"harness-tools.json"
        file.write_text('{"harness_researcher":["mcp__demo__inspect"]}')
        self.install("--apply")
        worker = self.cfg/"agents/harness_researcher.md"
        self.assertIn(b"mcp__demo__inspect", worker.read_bytes())
        self.assertNotIn(b"mcp__", (self.cfg/"agents/harness_reviewer.md").read_bytes())
        file.write_text('{"harness_researcher":[]}')
        self.install("--update", "--apply")
        self.assertNotIn(b"mcp__", worker.read_bytes())
        worker.write_bytes(worker.read_bytes()+b"\nprivate")
        self.install("--update", "--apply", status=2)
        file.write_text('{"harness_reviewer":["*"]}')
        self.install("--update", "--apply", status=1)

    def test_shadow(self):
        cmd = self.cfg / "commands/spec.toml"
        cmd.parent.mkdir(parents=True)
        cmd.write_bytes(b"old")
        self.install("--apply", status=2)
        self.assertFalse(self.local.exists())
        self.assertEqual(b"old", cmd.read_bytes())

    def test_mcp(self):
        requests = [("initialize", {"protocolVersion":"2025-06-18"}), ("notifications/initialized",{}),
                    ("tools/list",{}), ("tools/call", {"name":"task_get","arguments":{"key":"TEST-1"}}),
                    ("tools/call", {"name":"task_save","arguments":{"key":"../bad"}}),
                    ("tools/call", {"name":"verify","arguments":{}}), ("ping",{})]
        data = b"bad json\n"
        for i, (name, args) in enumerate(requests):
            req = dict(method=name, jsonrpc="2.0", params=args)
            if i != 1:
                req["id"] = i
            data += json.dumps(req).encode() + b"\n"
        out = self.runpy(self.script, "serve", data=data)
        rows = [json.loads(row) for row in out.stdout.splitlines()]
        self.assertEqual(rows[0]["error"]["code"], -32700)
        self.assertEqual(len(rows[2]["result"]["tools"]), 6)
        self.assertFalse(rows[3]["result"]["isError"])
        self.assertTrue(rows[4]["result"]["isError"])
        self.assertIn("error", rows[5])
        self.assertIn("result", rows[6])
        self.assertFalse(self.local.exists())

    def test_verify(self):
        self.assertEqual(self.cli("verify", "python-test")[0]["status"], "planned")
        (self.home/"test_case.py").write_text("import unittest\nclass Test(unittest.TestCase):\n def test_x(self): self.assertEqual(1,1)\n")
        results = self.cli("verify", "--run", "gradle-test", "python-test", status=1)
        self.assertEqual([x["status"] for x in results], ["blocked", "passed"])

    @unittest.skipUnless(shutil.which("node"), "requires node")
    def test_route_regression(self):
        fn = self.home / "url.cjs"
        fn.write_text("module.exports = p => '/api/'+Number(p.missing)+'/items'")
        (self.home/"route.test.cjs").write_text(
            "const url=require('./url.cjs'), assert=require('node:assert/strict');\n"
            "for (const id of ['42','43']) assert.equal(url({id}), '/api/'+id+'/items');\n"
            "assert.equal(url({}), null);\n")
        self.assertEqual("failed",self.cli("verify","--run","node-test",status=1)[0]["status"])
        fn.write_text("module.exports = p => /^\\d+$/.test(p.id) ? '/api/'+p.id+'/items' : null")
        self.assertEqual("passed",self.cli("verify","--run","node-test")[0]["status"])

    @unittest.skipUnless(shutil.which("pnpm") and shutil.which("node"), "requires pnpm and node")
    def test_ui(self):
        ui = self.home/"ui"
        ui.mkdir()
        (ui/"package.json").write_text(json.dumps({"name":"example","scripts":{
            "assemble":"node --check main.cjs","lint":"node --check main.cjs"}}))
        (ui/"main.cjs").write_text("const x=1;")
        results = self.cli("verify","--run","--dir","ui","assemble","lint","typecheck",status=1)
        self.assertEqual([row["status"] for row in results],["passed","passed","blocked"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
