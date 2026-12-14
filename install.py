"""Install HARNESS for one client. Preview by default. Update stock v1 instructions only on request."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SKILLS = ("research", "spec", "implement", "feedback")


def files(client, home):
    adapter = ROOT / "adapters" / client
    local = home / ".harness-local"
    config = home / ("." + client)
    skills = config / "skills"
    if client == "codex":
        config = Path(os.environ.get("CODEX_HOME") or config).expanduser().resolve()
        skills = home / ".agents" / "skills"
    rules = "AGENTS.md" if client == "codex" else "GIGACODE.md"
    yield adapter / rules, config / rules
    for name in SKILLS:
        relative = Path(name) / "SKILL.md"
        yield ROOT / "skills" / relative, skills / relative
    for source in sorted((adapter / "agents").glob("harness_*")):
        yield source, config / "agents" / source.name
    for source in sorted((ROOT / "core").glob("*.md")):
        yield source, local / "core" / source.name
    for file in ("task.md", "knowledge.md", "proposal.md"):
        yield ROOT / "templates" / file, local / "templates" / file
    yield ROOT / "templates" / "profile.md", local / "profile.md"


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def replace_stock(path, original, data):
    # Write beside the target so the final rename is on the same filesystem.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temporary = Path(out.name)
    try:
        temporary.write_bytes(data)
        temporary.chmod(path.stat().st_mode & 0o777)
        if path.is_symlink() or path.read_bytes() != original:
            raise OSError("File changed during update: " + str(path))
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("codex", "gigacode"))
    parser.add_argument("--apply", action="store_true", help="create missing files")
    parser.add_argument("--update-v1", action="store_true",
                        help="also upgrade untouched HARNESS v1 instructions")
    args = parser.parse_args()
    stock = {}
    if args.update_v1:
        stock = json.loads((ROOT / "v1-sha256.json").read_text(encoding="utf-8"))
    home = Path.home().resolve()
    conflicts = 0
    print("APPLY" if args.apply else "PREVIEW ONLY")
    for src, dst in files(args.client, home):
        data = src.read_bytes()
        if dst.is_symlink() or dst.exists():
            if not dst.is_symlink() and dst.is_file():
                current = dst.read_bytes()
                if digest(current) == digest(data):
                    continue
                key = src.relative_to(ROOT).as_posix()
                if stock.get(key) == digest(current):
                    print("UPDATE" if args.apply else "WOULD UPDATE", dst)
                    if args.apply:
                        replace_stock(dst, current, data)
                    continue
            if dst == home / ".harness-local" / "profile.md":
                print("KEEP LOCAL PROFILE", dst)
                continue
            print("SKIP existing file:", dst, "compare with", src.relative_to(ROOT))
            conflicts += 1
            continue
        print("CREATE" if args.apply else "WOULD CREATE", dst)
        if args.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open("xb") as stream:
                stream.write(data)
    if conflicts:
        print("Manual merge needed:", conflicts)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as exc:
        sys.exit("File operation failed: " + str(exc))
