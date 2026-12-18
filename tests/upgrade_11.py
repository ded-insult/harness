"""Simulate v1.1 installs using archived file bytes. Never run archived code."""
from pathlib import Path
import sys, tempfile, subprocess, zipfile, os, hashlib, json

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "v1.1-sha256.json").read_text())
with zipfile.ZipFile(sys.argv[1]) as archive:
    original = {key: archive.read("harness/" + key) for key in manifest}
for key, data in original.items():
    assert hashlib.sha256(data).hexdigest() == manifest[key]

for client, acp in (("gigacode",False), ("gigacode",True), ("codex",False)):
    with tempfile.TemporaryDirectory(prefix="HARNESS profile ") as tmp:
        home = Path(tmp).resolve()
        config = home / ("ACP client" if acp else "." + client)
        local = home / ".harness-local"
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   CODEX_HOME=str(home / ".codex"))
        flags = ["--gigacode-dir",str(config)] if acp else []
        def run(*opts, expected=0):
            p = subprocess.run([sys.executable,str(root/"install.py"),client,*flags,*opts],
                               cwd=home,env=env,capture_output=True)
            assert p.returncode == expected, (p.returncode,p.stdout,p.stderr)
            return p.stdout

        def write(path,data):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)

        def snapshot():
            return {p:p.read_bytes() for p in home.rglob("*") if p.is_file()}

        targets = {}
        for file,data in original.items():
            path = Path(file)
            if path.parts[0] == "adapters":
                if path.parts[1] != client:
                    continue
                target = config / path.name
            elif path.parts[0] == "skills":
                target = (config if client == "gigacode" else home/".agents") / path
            else:
                target = local / path
            write(target,data)
            new = (root/path).read_bytes()
            if acp and path.name=="GIGACODE.md":
                new = new.replace(b"~/.gigacode/skills/",(config.as_posix()+"/skills/").encode())
            targets[target] = new

        write(local/"profile.md",b"custom profile")
        write(local/"tasks/local/R-2.md",b"existing task")
        write(local/"knowledge/local/repo.md",b"existing knowledge")
        write(config/"settings.json",b"{}")
        before = snapshot()
        assert b"WOULD UPDATE" in run("--update")
        assert snapshot()==before
        run("--update","--apply")
        assert all(path.read_bytes()==content for path,content in {**before,**targets}.items())
        if acp:
            assert not (home/".gigacode").exists()
        agent = next((config/"agents").glob("harness_reviewer.*"))
        write(agent,agent.read_bytes()+b"\n# private MCP configuration")
        unchanged=snapshot()
        assert b"SKIP" in run("--update","--apply",expected=2)
        assert snapshot()==unchanged
        print(client, "ACP" if acp else "default", "upgrade from 1.1 OK")
