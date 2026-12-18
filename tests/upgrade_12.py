"""Reproduce the 1.2 installer layout with archived bytes and optional ACP rewriting."""
from pathlib import Path
import tempfile, hashlib, subprocess, sys, json, zipfile, os

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "v1.2-sha256.json").read_text())
with zipfile.ZipFile(sys.argv[1]) as archive:
    original = {key: archive.read("harness/" + key) for key in manifest}
for key, data in original.items():
    assert hashlib.sha256(data).hexdigest() == manifest[key], key

for client, acp in (("gigacode",False), ("gigacode",True), ("codex",False)):
    with tempfile.TemporaryDirectory(prefix="HARNESS profile ") as tmp:
        home = Path(tmp).resolve()
        config = home / ("ACP client" if acp else "." + client)
        local = home / ".harness-local"
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"))
        flags = ["--gigacode-dir",str(config)] if acp else []

        def run(*opts):
            subprocess.run([sys.executable,str(root/"install.py"),client,*flags,*opts],
                           cwd=home,env=env,check=True,stdout=subprocess.PIPE)

        for file,data in original.items():
            path = Path(file)
            if path.parts[0] == "adapters":
                if path.parts[1] != client:
                    continue
                target = config / Path(*path.parts[2:])
            elif path.parts[0] == "skills":
                target = (config if client == "gigacode" else home/".agents") / path
            else:
                target = local / path
            if acp and path.name=="GIGACODE.md":
                data = data.replace(b"~/.gigacode/skills/",(config.as_posix()+"/skills/").encode())
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
        task = local/"tasks/local/TEST-1.md"
        task.parent.mkdir(parents=True)
        task.write_bytes(b"old note")
        run("--update","--apply")
        run("--doctor")
        assert task.read_bytes()==b"old note"
        assert not acp or not (home/".gigacode").exists()
        print(client, "ACP" if acp else "default", "1.2 upgrade OK")
