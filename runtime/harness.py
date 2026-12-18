"""HARNESS 2.0. Local Markdown records, stdio MCP and explicit project checks."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

VERSION = "2.0"
ROOT = Path.home().resolve() / ".harness-local"
STATES = ("questions", "approval", "working", "partial", "blocked", "verified", "handoff")
FOLDERS = {"task": "tasks", "knowledge": "knowledge", "proposal": "proposals"}
LIMIT = 1024 * 1024
TOOLS = {}


def register():
    fields = {
        "group": "Project group. Defaults to local.",
        "key": "Stable ticket key or slug for task, stable repository name otherwise.",
        "rev": "Exact revision returned by get. Use new only for a missing record.",
        "text": "Short Markdown update. No credentials, personal data or raw payloads.",
        "repo": "Stable name of the current repository.",
        "stage": "Status of this task. Save working before editing.",
        "mode": "Entry command. Keep spec while answering planning questions.",
        "approval": "Only after the developer explicitly agreed to this scope. Brief decision.",
        "evidence": "Actual source, revision or test observations, including limits.",
    }
    for kind, purpose in (("task", "one shared task across repositories"),
                          ("knowledge", "confirmed repository facts"),
                          ("proposal", "local suggestions pending human review")):
        for action in ("get", "save"):
            req = ["key"]
            optional = ["group"]
            if action == "save":
                req += ["rev", "text"]
                if kind == "task":
                    req += ["repo", "mode", "stage"]
                    optional += ["approval", "evidence"]
                else:
                    req.append("evidence")
            props = {k: {"type": "string", "description": fields[k]} for k in req + optional}
            if "stage" in props:
                props["stage"]["enum"] = list(STATES)
                props["mode"]["enum"] = ["dev", "spec", "implement"]
            name = kind + "_" + action
            desc = "Read " if action == "get" else "Append a verified local entry to "
            TOOLS[name] = dict(name=name, description=desc + purpose + ".",
                               inputSchema=dict(type="object", properties=props,
                                                additionalProperties=False, required=req),
                               annotations=dict(readOnlyHint=action == "get", openWorldHint=False))


register()


def safe_id(s):
    if (not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", s) or
            re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", s, re.I)):
        raise ValueError("Invalid group, repository or key")
    return s


def guard(path):
    p = ROOT
    for component in ("", *path.relative_to(ROOT).parts):
        p = p / component
        if p.is_symlink() or p.resolve() != p.absolute():
            raise ValueError("Linked paths are not supported: " + str(p))
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("Expected a regular private file")


def read(path):
    guard(path)
    if not path.exists():
        return b"", "new"
    if path.stat().st_size > LIMIT:
        raise ValueError("Record exceeds 1 MiB. Review and archive locally.")
    data = path.read_bytes()
    return data, hashlib.sha256(data).hexdigest()


@contextmanager
def lock(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    guard(path)
    marker = path.with_suffix(".lock")
    try:
        marker.mkdir()
    except FileExistsError:
        raise ValueError("Record busy. Retry get. Check for interrupted writer: " + str(marker))
    try:
        yield
    finally:
        marker.rmdir()


def write(path, data, rev):
    if len(data) > LIMIT:
        raise ValueError("Record too large. Archive manually before retrying.")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
    try:
        with tmp.open("wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if read(path)[1] != rev:
            raise ValueError("Concurrent change. Read again.")
        os.replace(tmp, path)
        confirmed, digest = read(path)
        if confirmed != data:
            raise ValueError("Write could not be verified")
        return digest
    finally:
        tmp.unlink(missing_ok=True)


def validate(name, args):
    if name not in TOOLS or not isinstance(args, dict):
        raise ValueError("Unknown tool or invalid arguments")
    schema = TOOLS[name]["inputSchema"]
    if set(args) - schema["properties"].keys() or set(schema["required"]) - args.keys():
        raise ValueError("Expected fields: " + ", ".join(schema["required"]))
    for key, value in args.items():
        if not isinstance(value, str) or not value.strip() or len(value) > 16000:
            raise ValueError("Invalid or empty field: " + key)
        if value not in schema["properties"][key].get("enum", [value]):
            raise ValueError("Invalid choice for " + key)
        if re.search(r"(?m)^<!-- HARNESS", value) or "\x00" in value or "\r" in value:
            raise ValueError("Invalid record text")
    if "repo" in args:
        safe_id(args["repo"])


def transition(prev, a):
    stage, mode = a["stage"], a["mode"]
    if mode == "spec" and stage not in ("questions", "approval", "blocked"):
        raise ValueError("SPEC cannot implement")
    pending = prev.get("pending", False)
    if mode == "spec" or stage == "approval":
        pending = True
    needs_plan = prev.get("needs_plan", False)
    if mode == "spec":
        needs_plan = True
    if stage == "approval":
        needs_plan = False
    if stage == "working":
        if needs_plan:
            raise ValueError("Finish the SPEC plan and record stage approval first")
        if pending and not a.get("approval"):
            raise ValueError("Explicit plan approval required")
        if prev.get("stage") == "questions" and mode == "implement" and not a.get("approval"):
            raise ValueError("Resolve unanswered questions first")
        pending = False
    if stage in ("verified", "handoff", "partial"):
        if prev.get("stage") != "working" or prev.get("repo") != a["repo"]:
            raise ValueError("Save working in this repository first")
        if not a.get("evidence"):
            raise ValueError("Provide actual checks or limitations")
    return dict(mode=mode, stage=stage, repo=a["repo"], pending=pending, needs_plan=needs_plan)


def call(name, args):
    validate(name, args)
    kind, action = name.split("_")
    group = safe_id(args.get("group", "local"))
    key = safe_id(args["key"])
    path = ROOT / FOLDERS[kind] / group / (key + ".md")
    data, rev = read(path)
    content = data.decode("utf-8")
    marks = re.findall(r"^<!-- HARNESS (.+) -->$", content, re.M)
    prev = json.loads(marks[-1]) if marks else {}
    if not isinstance(prev, dict):
        raise ValueError("Invalid task metadata. Inspect the record manually.")
    receipt = dict(path=str(path), rev=rev, state=prev)
    if action == "get":
        return dict(receipt, text=content)
    if args["rev"] != rev:
        raise ValueError("Stale revision. Get the record again and reconcile changes.")
    state = transition(prev, args) if kind == "task" else {}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    heading = " / ".join([now] + [state[k] for k in ("repo", "mode", "stage") if k in state])
    parts = ["## " + heading, args["text"]]
    if kind == "proposal":
        parts.append("Pending human review")
    for k in ("approval", "evidence"):
        if k in args:
            parts.append("**" + k.capitalize() + "**\n" + args[k])
    parts.append("<!-- HARNESS " + json.dumps(state, sort_keys=True) + " -->")
    prefix = "\n\n" if content else "# " + group + " / " + key + "\n\n"
    with lock(path):
        digest = write(path, data + (prefix + "\n\n".join(parts) + "\n").encode(), rev)
    return dict(path=str(path), state=state, rev=digest, saved=True, read_back=True)


ERRORS = (OSError, ValueError, UnicodeError, RuntimeError)


def rpc(req, session):
    def fail(code, message):
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}
    rid = req.get("id") if isinstance(req, dict) else None
    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
        return fail(-32600, "Invalid Request")
    method, params = req["method"], req.get("params", {})
    if "id" not in req:
        if method == "notifications/initialized" and session.get("init"):
            session["ready"] = True
        return None
    if not isinstance(params, dict):
        return fail(-32602, "Invalid params")
    if method == "initialize":
        supported = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
        ver = params.get("protocolVersion")
        result = dict(protocolVersion=ver if ver in supported else supported[0],
                      capabilities={"tools": {}}, serverInfo=dict(name="harness", version=VERSION))
        session.update(init=True, ready=False)
    elif method == "ping":
        result = {}
    elif not session.get("ready"):
        return fail(-32002, "Not initialized")
    elif method == "tools/list":
        result = {"tools": list(TOOLS.values())}
    elif method == "tools/call":
        name = params.get("name")
        if not isinstance(name, str) or name not in TOOLS:
            return fail(-32602, "Unknown tool")
        try:
            value = call(name, params.get("arguments", {}))
            result = dict(content=[dict(type="text", text=json.dumps(value, ensure_ascii=False))], isError=False)
        except ERRORS as exc:
            result = dict(content=[dict(type="text", text=str(exc))], isError=True)
    else:
        return fail(-32601, "Method not found")
    return dict(jsonrpc="2.0", id=rid, result=result)


def serve():
    session = {}
    for line in sys.stdin.buffer:
        try:
            response = rpc(json.loads(line), session)
        except (ValueError, RecursionError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response), flush=True)

# These are local CLI operations only. Never expose a shell or project execution over MCP.
CHECKS = ("assemble", "vitest", "lint", "typecheck", "test", "build",
          "gradle-test", "gradle-build", "go-test", "python-test", "node-test")


def command(folder, check, manager):
    if check.startswith("gradle-"):
        wrapper = folder / ("gradlew.bat" if os.name == "nt" else "gradlew")
        if not wrapper.is_file():
            raise ValueError("Missing Gradle wrapper in selected directory")
        return [str(wrapper), check[7:]]
    if check in ("go-test", "python-test", "node-test"):
        return {"go-test": ["go", "test", "./..."], "node-test": ["node", "--test"],
                "python-test": [sys.executable, "-m", "unittest", "discover"]}[check]
    pkg = json.loads((folder / "package.json").read_text(encoding="utf-8-sig"))
    if not isinstance(pkg, dict):
        raise ValueError("Invalid package.json")
    if check == "vitest":
        if manager == "npm":
            return ["npm", "exec", "--offline", "--yes=false", "--", "vitest", "run"]
        return ["pnpm", "exec", "vitest", "run"]
    scripts = pkg.get("scripts")
    if not isinstance(scripts, dict) or not scripts.get(check):
        raise ValueError("Missing script " + check)
    return [manager, "run", check]


def verify(opts):
    folder = opts.directory.resolve(strict=True)
    results = []
    for check in dict.fromkeys(opts.checks):
        row = dict(check=check, directory=str(folder))
        results.append(row)
        try:
            cmd = command(folder, check, opts.manager)
            row["command"] = cmd
            if not opts.run:
                row["status"] = "planned"
                continue
            exe = shutil.which(cmd[0])
            if not exe:
                raise ValueError("Executable unavailable: " + cmd[0])
            print("RUN", cmd, file=sys.stderr, flush=True)
            cp = subprocess.run([exe, *cmd[1:]], cwd=folder, stdin=subprocess.DEVNULL,
                                stdout=sys.stderr, timeout=opts.timeout)
            row.update(status="passed" if cp.returncode == 0 else "failed", exit=cp.returncode)
        except subprocess.TimeoutExpired:
            row.update(status="failed", reason="Timeout")
        except ERRORS as exc:
            row.update(status="blocked", reason=str(exc))
    print(json.dumps(results, ensure_ascii=False))
    return int(any(r["status"] in ("failed", "blocked") for r in results))


def doctor():
    global ROOT
    original = ROOT
    try:
        with tempfile.TemporaryDirectory(prefix="harness test ") as d:
            ROOT = Path(d).resolve() / ".harness-local"
            args = dict(key="TEST-1", group="smoke")
            init = call("task_get", args)
            saved = call("task_save", dict(args, repo="test", mode="dev", stage="working",
                                           text="Проверка", rev=init["rev"]))
            if saved["rev"] != call("task_get", args)["rev"]:
                raise ValueError("Read-back mismatch")
    finally:
        ROOT = original
    print(json.dumps(dict(version=VERSION, temporary_record="OK", root=str(ROOT),
                          tools=list(TOOLS), python=sys.version.split()[0])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("serve")
    commands.add_parser("doctor")
    commands.add_parser("schema")
    checks = commands.add_parser("verify")
    checks.add_argument("--dir", dest="directory", type=Path, default=Path.cwd())
    checks.add_argument("--run", action="store_true")
    checks.add_argument("--manager", choices=("pnpm", "npm"), default="pnpm")
    checks.add_argument("--timeout", type=int, default=1200)
    checks.add_argument("checks", nargs="+", choices=CHECKS)
    for name in TOOLS:
        sub = commands.add_parser(name)
        schema = TOOLS[name]["inputSchema"]
        for k, prop in schema["properties"].items():
            if k == "key":
                sub.add_argument(k)
            else:
                sub.add_argument("--" + k, required=k in schema["required"],
                                 default=argparse.SUPPRESS, choices=prop.get("enum"), help=prop["description"])
    opts = parser.parse_args()
    if opts.action == "serve":
        return serve()
    if opts.action == "doctor":
        return doctor()
    if opts.action == "verify":
        if opts.timeout <= 0:
            parser.error("timeout must be positive")
        return verify(opts)
    args = vars(opts)
    name = args.pop("action")
    print(json.dumps(TOOLS if name == "schema" else call(name, args), ensure_ascii=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except ERRORS as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(1)
