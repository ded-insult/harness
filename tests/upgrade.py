"""Offline v1 upgrade regression. Pass a path to the original HARNESS-v1.zip."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
baseline = json.loads((root / "v1-sha256.json").read_text())
assert len(baseline) == 14
with zipfile.ZipFile(sys.argv[1]) as archive:
    original = {key: archive.read("harness/" + key) for key in baseline}
for key, data in original.items():
    assert hashlib.sha256(data).hexdigest() == baseline[key]

for client in ("gigacode", "codex"):
    with tempfile.TemporaryDirectory(prefix="HARNESS upgrade ") as name:
        home = Path(name)
        client_dir = home / ("." + client)
        local = home / ".harness-local"
        skills = (client_dir if client == "gigacode" else home / ".agents") / "skills"
        env = dict(os.environ, HOME=name, USERPROFILE=name, CODEX_HOME=str(client_dir))

        def run(*options, expected=0):
            p = subprocess.run([sys.executable, str(root / "install.py"), client, *options],
                               cwd=home, env=env, capture_output=True)
            assert p.returncode == expected, (p.returncode, p.stdout, p.stderr)
            return p.stdout

        def write(path, data):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

        def snapshot():
            return {p: p.read_bytes() for p in home.rglob("*") if p.is_file()}

        managed = {}
        for file, data in original.items():
            path = Path(file)
            if path.parts[0] == "adapters":
                if path.parts[1] != client:
                    continue
                target = client_dir / path.name
            elif path.parts[0] == "skills":
                target = skills / path.relative_to("skills")
            else:
                target = local / path
            write(target, data.replace(b"\n", b"\r\n") if client == "codex" else data)
            managed[target] = (root / file).read_bytes()

        assert len(managed) == 13
        profile = local / "profile.md"
        write(profile, b"private profile")
        write(local / "tasks/demo/DEMO.md", b"keep task")
        write(client_dir / "settings.json", b"{}")
        before = snapshot()
        assert b"SKIP" in run(expected=2)
        assert run("--update-v1").count(b"WOULD UPDATE") == 13
        assert snapshot() == before
        run("--update-v1", "--apply")
        assert all(p.read_bytes() == data for p, data in {**before, **managed}.items())
        done = snapshot()
        run("--update-v1", "--apply")
        assert snapshot() == done

        worker = next((client_dir / "agents").glob("harness_researcher.*"))
        write(worker, worker.read_bytes() + b"\n# local tool selection\n")
        write(skills / "spec/SKILL.md", b"custom spec")
        write(local / "core/verification.md", b"custom checks")
        before = snapshot()
        assert run("--update-v1", "--apply", expected=2).count(b"SKIP") == 3
        assert snapshot() == before
        print(client, "upgrade, preserved edits and repeat install OK")
