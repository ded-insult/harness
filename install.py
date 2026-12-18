"""Install HARNESS 2.0 for one client. Preview by default. Python 3.9+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SKILLS = ("dev", "research", "spec", "implement", "feedback")
RULES = {"codex": "AGENTS.md", "gigacode": "GIGACODE.md"}


def files(client, home, config, work):
    adapter = ROOT / "adapters" / client
    local = home / ".harness-local"
    skills = (home / ".agents" if client == "codex" else config) / "skills"
    yield adapter / RULES[client], config / RULES[client]
    for name in SKILLS:
        relative = Path(name) / "SKILL.md"
        yield ROOT / "skills" / relative, skills / relative
    for source in sorted((adapter / "agents").glob("harness_*")):
        yield source, config / "agents" / source.name
    for source in sorted((ROOT / "core").glob("*.md")):
        yield source, local / "core" / source.name
    for file in ("task.md", "knowledge.md", "proposal.md"):
        yield ROOT / "templates" / file, local / "templates" / file
    yield ROOT / "templates/profile.md", local / "profile.md"
    if work:
        yield ROOT / "templates/work-profile.example.md", local / "work.md"
    yield ROOT / "runtime/harness.py", local / "harness.py"


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def replace_stock(path, original, data):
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


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Duplicate JSON key. Merge manually.")
        result[k] = v
    return result


def read_object(data):
    obj = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(obj, dict):
        raise ValueError("Expected JSON object")
    return obj


def worker_tools(config):
    path = config / "harness-tools.json"
    if not path.exists():
        return {}
    obj = read_object(path.read_bytes())
    for name, tools in obj.items():
        if (name not in ("harness_reviewer", "harness_researcher") or
                not isinstance(tools, list) or not all(isinstance(t, str) and
                re.fullmatch(r"[a-zA-Z0-9_-]+", t) and t.startswith("mcp__") and
                len(t.split("__", 2)) == 3 and all(t.split("__", 2)) for t in tools)):
            raise ValueError("Expected role -> list of exact mcp__server__tool names in " + str(path))
    return obj


def mcp_settings(path, script):
    if path.is_symlink():
        raise ValueError("Refusing to edit linked settings")
    original = path.read_bytes() if path.exists() else None
    data = read_object(original) if original is not None else {}
    servers = data.setdefault("mcpServers", {})
    server = {"command": sys.executable, "args": ["-I", str(script), "serve"]}
    if not isinstance(servers, dict):
        raise ValueError("mcpServers must be an object")
    if "harness" in servers:
        if servers["harness"] != server:
            raise ValueError("Existing harness server differs. Compare manually with " + json.dumps(server))
        return None
    servers["harness"] = server
    return (path, original, (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode())


def check_stdio(script):
    # Exercise the installed entry point in a disposable home, without reading user records.
    requests = [
        {"id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                    "clientInfo": {"name": "doctor", "version": "2"}}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list"},
        {"id": 3, "method": "tools/call", "params": {"name": "task_get", "arguments": {"key": "TEST-1"}}},
    ]
    data = "".join(json.dumps(dict(r, jsonrpc="2.0")) + "\n" for r in requests)
    with tempfile.TemporaryDirectory() as tmp:
        cp = subprocess.run([sys.executable, "-I", str(script), "serve"], timeout=15, check=True,
                            env=dict(os.environ, HOME=tmp, USERPROFILE=tmp),
                            input=data.encode(), capture_output=True)
    rows = [json.loads(row) for row in cp.stdout.splitlines()]
    if (len(rows) != 3 or len(rows[1].get("result", {}).get("tools", [])) != 6
            or rows[2].get("result", {}).get("isError") is not False):
        raise ValueError("MCP self-test failed")
    print("OK local MCP stdio, six tools, task_get")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=tuple(RULES))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="write changes")
    mode.add_argument("--doctor", action="store_true", help="check installed copies, names and helper")
    parser.add_argument("--update", "--update-v1", action="store_true", help="upgrade untouched v1.x")
    parser.add_argument("--gigacode-dir", type=Path, help="existing absolute GigaCode config directory")
    parser.add_argument("--work", action="store_true", help="add offline work conventions to local work.md")
    parser.add_argument("--mcp", action="store_true", help="register local stdio server in GigaCode JSON")
    args = parser.parse_args()
    if sys.version_info < (3, 9):
        parser.error("Use Python 3.9 or later")
    client = args.client
    home = Path.home().resolve()
    local = home / ".harness-local"
    config = home / ("." + client)
    if client == "codex":
        if args.mcp or args.gigacode_dir:
            parser.error("--gigacode-dir and --mcp apply only to GigaCode")
        config = Path(os.environ.get("CODEX_HOME") or config).expanduser().resolve()
    if args.gigacode_dir:
        config = args.gigacode_dir.expanduser()
        if not config.is_absolute() or not config.is_dir():
            parser.error("--gigacode-dir requires an existing absolute directory")
        config = config.resolve()
    stock = {}
    if args.update:
        for version in ("v1", "v1.1", "v1.2"):
            manifest = ROOT / (version + "-sha256.json")
            for key, sha in json.loads(manifest.read_text(encoding="utf-8")).items():
                stock.setdefault(key, set()).add(sha)
    additions = worker_tools(config) if client == "gigacode" else {}
    print("DOCTOR" if args.doctor else "APPLY" if args.apply else "PREVIEW ONLY", config)
    conflicts, plan = 0, []
    if client == "gigacode":
        for cmd in (config / "commands").glob("*"):
            if cmd.stem.lower() in SKILLS:
                print("SHADOW RISK: move old command outside commands/", cmd)
                conflicts += 1
    for src, dst in files(client, home, config, args.work):
        key = src.relative_to(ROOT).as_posix()
        data = src.read_bytes()
        if any(p.is_symlink() for p in (dst, *dst.parents) if p != home):
            print("SKIP linked path:", dst)
            conflicts += 1
            continue
        if src.name == "GIGACODE.md" and args.gigacode_dir:
            prefix = (config.as_posix() + "/skills/").encode()
            data = data.replace(b"~/.gigacode/skills/", prefix)
        if src.stem in additions:
            extra = "".join("  - " + t + "\n" for t in sorted(set(additions[src.stem])))
            if extra:
                data = data.replace(b"  - glob\n", b"  - glob\n" + extra.encode())
                data += b"\n<!-- harness-tools " + digest(data).encode() + b" -->\n"
        current = None
        if dst.exists():
            if not dst.is_file():
                raise ValueError("Not a file: " + str(dst))
            current = dst.read_bytes()
            if digest(current) == digest(data):
                continue
            if dst in (local / "profile.md", local / "work.md"):
                print("KEEP LOCAL PROFILE", dst)
                continue
            compare = current
            if src.name == "GIGACODE.md" and args.gigacode_dir:
                compare = current.replace(prefix, b"~/.gigacode/skills/")
            # Re-render our previous allowlist only if nothing else changed.
            if client == "gigacode" and src.parent.name == "agents":
                normalized = current.replace(b"\r\n", b"\n")
                marker = re.search(rb"\n<!-- harness-tools ([a-f0-9]{64}) -->\n\Z", normalized)
                if (src.stem in additions and marker and args.update and
                        digest(normalized[:marker.start()]) == marker.group(1).decode()):
                    print("RENDER from local harness-tools.json:", dst)
                    plan.append((dst, current, data))
                    continue
            if digest(compare) not in stock.get(key, set()):
                print("SKIP existing file:", dst, "compare with", key)
                conflicts += 1
                continue
        plan.append((dst, current, data))
    settings = config / "settings.json"
    if args.mcp:
        change = mcp_settings(settings, local / "harness.py")
        if change:
            plan.append(change)
    if args.doctor:
        for path, old, _ in plan:
            print("MISSING" if old is None else "OUTDATED", path)
        if conflicts or plan:
            return 2
        subprocess.run([sys.executable, "-I", str(local / "harness.py"), "doctor"], check=True)
        check_stdio(local / "harness.py")
        print("OK installed files. Confirm live tools separately in the client.")
        return 0
    for path, old, _ in plan:
        print(("" if args.apply and not conflicts else "WOULD ") +
              ("CREATE" if old is None else "UPDATE"), path)
    if conflicts:
        print("Resolve conflicts before installing. No writes:", conflicts)
        return 2
    if args.apply:
        for path, old, data in plan:
            path.parent.mkdir(parents=True, exist_ok=True)
            if old is None:
                with path.open("xb") as stream:
                    stream.write(data)
            else:
                if path == settings:
                    with tempfile.NamedTemporaryFile(prefix=".before-harness-", suffix=".bak",
                                                    dir=config, delete=False) as backup:
                        backup.write(old)
                        print("Private settings backup:", backup.name)
                replace_stock(path, old, data)
            if path.read_bytes() != data:
                raise OSError("Verification failed: " + str(path))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit("Install failed: " + str(exc))
