"""Offline behavior checks for the installer."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
for client in ("gigacode", "codex"):
    with tempfile.TemporaryDirectory(prefix="harness test ") as folder:
        home = Path(folder).resolve()
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   CODEX_HOME=str(home / ".codex"))

        def run(*flags, expected=0):
            p = subprocess.run([sys.executable, str(root / "install.py"), client, *flags],
                               cwd=home, env=env, capture_output=True)
            assert p.returncode == expected, (p.returncode, p.stdout, p.stderr)

        run()
        assert not list(home.iterdir())
        run("--apply")
        config = home / ("." + client)
        skills = (config if client == "gigacode" else home / ".agents") / "skills"
        assert set(p.name for p in skills.iterdir()) == {"dev", "research", "spec", "implement", "feedback"}
        for path in skills.iterdir():
            assert (path / "SKILL.md").read_bytes() == (root / "skills" / path.name / "SKILL.md").read_bytes()
        assert len(list((config / "agents").glob("harness_*"))) == 2
        local = home / ".harness-local"
        assert (local / "core/unslop.md").is_file()
        assert (local / "templates/task.md").is_file()
        assert not (local / "tasks").exists()
        profile = local / "profile.md"
        profile.write_text("custom profile")
        run("--apply")
        assert profile.read_text() == "custom profile"
        rules = config / ("AGENTS.md" if client == "codex" else "GIGACODE.md")
        assert rules.is_file()
        rules.write_text("existing rules")
        run("--apply", expected=2)
        assert rules.read_text() == "existing rules"
        print(client, "OK")
