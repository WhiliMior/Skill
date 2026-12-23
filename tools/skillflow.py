#!/usr/bin/env python3
"""Portable, local evidence ledger for agent handoffs. No model or remote API calls."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path, PurePosixPath

SCHEMA_VERSION = 1
ADAPTER_VERSION = "1"
ADAPTER_SOURCE_SHA = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
IDENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")
ROUTES = {"research", "bugfix", "feature", "visual", "release", "documentation"}
STATES = {"planned", "producing", "ready", "failed", "verified", "stale"}
EVENT_TYPES = {"candidate.changed", "ci.completed", "user.correction"}
MAX_ARTIFACT_BYTES = 256 * 1024 * 1024


class FlowError(ValueError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def identifier(value, name):
    if not isinstance(value, str) or not IDENT.fullmatch(value):
        raise FlowError(f"invalid {name}: expected identifier")
    return value


def exact_keys(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= set(value) or set(value) - set(required) - set(optional):
        raise FlowError(f"expected fields {sorted(required)}; optional {sorted(optional)}")
    return value


def relpath(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value or "\x00" in value:
        raise FlowError("artifact paths must be nonempty relative POSIX paths")
    parts = value.split("/")
    if any(p in ("", ".", "..") for p in parts) or PurePosixPath(value).is_absolute():
        raise FlowError("artifact path may not escape its root")
    return value


def check_version(card):
    return digest({"adapter_version": ADAPTER_VERSION, "source_sha": ADAPTER_SOURCE_SHA, "checks": card["checks"]})


def check_spec(value):
    exact_keys(value, ("id", "adapter", "params"))
    identifier(value["id"], "check id")
    adapter, params = value["adapter"], value["params"]
    if adapter == "exact-text":
        exact_keys(params, ("path", "expected"))
        relpath(params["path"])
        if not isinstance(params["expected"], str):
            raise FlowError("expected text must be string")
    elif adapter == "required-files":
        exact_keys(params, ("paths",))
        paths = params["paths"]
        if not isinstance(paths, list) or not paths:
            raise FlowError("required-files paths must be nonempty list")
        for path in paths:
            relpath(path)
        if len(set(paths)) != len(paths):
            raise FlowError("duplicate required path")
    elif adapter == "replacement":
        exact_keys(params, ("source", "result", "needle", "replacement", "assets"))
        for field in ("source", "result"):
            relpath(params[field])
        if not isinstance(params["needle"], str) or not params["needle"] or not isinstance(params["replacement"], str) or params["needle"] == params["replacement"]:
            raise FlowError("replacement requires distinct nonempty source action")
        if not isinstance(params["assets"], list):
            raise FlowError("assets must be list")
        for path in params["assets"]:
            relpath(path)
    else:
        raise FlowError("unsupported adapter; arbitrary commands are never executed")
    return value


def validate_card(card):
    exact_keys(card, ("schema_version", "task_id", "route", "objective", "scope", "producer", "checks"), ("dependencies",))
    if type(card["schema_version"]) is not int or card["schema_version"] != SCHEMA_VERSION:
        raise FlowError("unsupported task schema")
    identifier(card["task_id"], "task id")
    identifier(card["producer"], "producer")
    if card["route"] not in ROUTES:
        raise FlowError("unsupported route")
    if not isinstance(card["objective"], str) or not card["objective"].strip():
        raise FlowError("objective is required")
    scope = exact_keys(card["scope"], ("environment", "allowed_changes"))
    if not isinstance(scope["environment"], str) or not scope["environment"].strip():
        raise FlowError("environment must be identified")
    if not isinstance(scope["allowed_changes"], list) or not scope["allowed_changes"] or any(not isinstance(x, str) or not x.strip() for x in scope["allowed_changes"]):
        raise FlowError("scope requires explicit allowed_changes")
    deps = card.get("dependencies", [])
    if not isinstance(deps, list) or len(set(deps)) != len(deps):
        raise FlowError("dependencies must be a list of unique task IDs")
    for dep in deps:
        identifier(dep, "dependency")
        if dep == card["task_id"]:
            raise FlowError("self-dependency")
    if not isinstance(card["checks"], list) or not card["checks"]:
        raise FlowError("at least one executable check required")
    ids = [check_spec(c)["id"] for c in card["checks"]]
    if len(set(ids)) != len(ids):
        raise FlowError("duplicate check IDs")
    return card


def artifact_root(path):
    p = Path(path)
    if p.is_symlink() or not p.is_dir():
        raise FlowError("artifact must be a non-symlink directory")
    return p.resolve(strict=True)


def artifact_snapshot(path):
    root = artifact_root(path)
    entries = {}
    size = 0
    for p in sorted(root.rglob("*"), key=lambda x: x.relative_to(root).as_posix()):
        if p.is_symlink():
            raise FlowError("symlinks are not supported in candidate artifacts")
        if p.is_dir():
            continue
        if not p.is_file():
            raise FlowError("non-regular files are not supported")
        size += p.stat().st_size
        if size > MAX_ARTIFACT_BYTES:
            raise FlowError("artifact exceeds 256 MiB; freeze a bounded release candidate")
        h = hashlib.sha256()
        with p.open("rb") as f:
            while chunk := f.read(1024 * 1024):
                h.update(chunk)
        entries[p.relative_to(root).as_posix()] = h.hexdigest()
    if not entries:
        raise FlowError("empty artifact")
    return root, digest(entries), entries


def run_adapter(check, root, entries):
    # Adapters inspect files only. No shell, import-from-artifact, or task-provided executable.
    params = check["params"]
    adapter = check["adapter"]
    def result(ok, **observed):
        return {"passed": bool(ok), "observed": observed, "adapter_version": ADAPTER_VERSION}
    def read(path):
        if path not in entries:
            raise FileNotFoundError(path)
        return (root / path).read_text(encoding="utf-8")
    if adapter == "required-files":
        missing = [p for p in params["paths"] if p not in entries]
        return result(not missing, missing=missing, present=[p for p in params["paths"] if p in entries])
    try:
        if adapter == "exact-text":
            actual = read(params["path"])
            return result(actual == params["expected"], path=params["path"], actual_sha256=hashlib.sha256(actual.encode()).hexdigest(), expected_sha256=hashlib.sha256(params["expected"].encode()).hexdigest())
        before = read(params["source"])
        after = read(params["result"])
        expected = before.replace(params["needle"], params["replacement"])
        missing = [p for p in params["assets"] if p not in entries]
        changed = after != before
        matches = after == expected
        return result(not missing and changed and matches and params["needle"] in before,
                      source_sha256=hashlib.sha256(before.encode()).hexdigest(), result_sha256=hashlib.sha256(after.encode()).hexdigest(),
                      changed=changed, expected_result=matches, missing_assets=missing)
    except (FileNotFoundError, UnicodeError) as e:
        return result(False, reason="required UTF-8 artifact missing or unreadable", detail=str(e))


class Ledger:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.db = sqlite3.connect(str(self.path), timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, card TEXT NOT NULL, card_hash TEXT NOT NULL,
          state TEXT NOT NULL, artifact_sha TEXT, check_version TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS proof (task_id TEXT NOT NULL REFERENCES tasks(id), artifact_sha TEXT NOT NULL,
          check_version TEXT NOT NULL, check_id TEXT NOT NULL, verifier TEXT NOT NULL, result TEXT NOT NULL,
          evidence_sha TEXT NOT NULL, PRIMARY KEY(task_id,artifact_sha,check_version,check_id));
        CREATE TABLE IF NOT EXISTS events (task_id TEXT NOT NULL REFERENCES tasks(id), artifact_sha TEXT NOT NULL,
          check_version TEXT NOT NULL, kind TEXT NOT NULL, event_id TEXT NOT NULL, summary TEXT NOT NULL,
          PRIMARY KEY(task_id,artifact_sha,check_version,kind,event_id));
        CREATE TABLE IF NOT EXISTS feedback (category TEXT NOT NULL, event_id TEXT NOT NULL,
          summary TEXT NOT NULL, explicit INTEGER NOT NULL, PRIMARY KEY(category,event_id));
        CREATE TABLE IF NOT EXISTS lessons (category TEXT PRIMARY KEY, state TEXT NOT NULL, regression TEXT);
        """)
        self.db.commit()

    def task(self, task_id):
        row = self.db.execute("SELECT * FROM tasks WHERE id=?", (identifier(task_id, "task id"),)).fetchone()
        if not row:
            raise FlowError("unknown task")
        return row, json.loads(row["card"])

    def open(self, card):
        card = validate_card(card)
        version = check_version(card)
        old = self.db.execute("SELECT card_hash,check_version FROM tasks WHERE id=?", (card["task_id"],)).fetchone()
        fingerprint = digest(card)
        if old:
            if old["card_hash"] != fingerprint or old["check_version"] != version:
                raise FlowError("task ID already exists with different card; create a new task revision ID")
            return self.status(card["task_id"])
        with self.db:
            for dep in card.get("dependencies", []):
                self.task(dep)
            self.db.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?)", (card["task_id"], canonical(card), fingerprint, "planned", None, version))
        return self.status(card["task_id"])

    def status(self, task_id):
        row, card = self.task(task_id)
        proofs = self.db.execute("SELECT check_id,verifier,result,evidence_sha FROM proof WHERE task_id=? AND artifact_sha=? AND check_version=? ORDER BY check_id",
            (task_id, row["artifact_sha"], row["check_version"])).fetchall()
        return {"task_id": task_id, "state": row["state"], "route": card["route"], "artifact_sha256": row["artifact_sha"],
                "check_version": row["check_version"], "proofs": [dict(p, result=json.loads(p["result"])) for p in proofs]}

    def start(self, task_id, actor):
        row, card = self.task(task_id)
        if identifier(actor, "actor") != card["producer"]:
            raise FlowError("only the designated producer may start production")
        if row["state"] not in ("planned", "producing"):
            raise FlowError("start expects planned or producing")
        for dep in card.get("dependencies", []):
            if self.task(dep)[0]["state"] != "verified":
                raise FlowError(f"dependency {dep} is not recorded as verified; revalidate its artifact at handoff")
        with self.db:
            self.db.execute("UPDATE tasks SET state='producing' WHERE id=?", (task_id,))
        return self.status(task_id)

    def snapshot(self, artifact):
        root, fingerprint, entries = artifact_snapshot(artifact)
        if self.path == root or root in self.path.parents:
            raise FlowError("ledger database must be kept outside candidate artifact")
        return root, fingerprint, entries

    def ready(self, task_id, actor, artifact):
        row, card = self.task(task_id)
        if identifier(actor, "actor") != card["producer"]:
            raise FlowError("only designated producer may submit a candidate")
        if row["state"] == "planned":
            raise FlowError("start task before submitting candidate")
        if row["check_version"] != check_version(card):
            raise FlowError("verification implementation changed; create a new task revision ID and re-run")
        _, fingerprint, _ = self.snapshot(artifact)
        if row["artifact_sha"] != fingerprint or row["state"] == "stale":
            with self.db:
                self.db.execute("UPDATE tasks SET state='ready', artifact_sha=? WHERE id=?", (fingerprint, task_id))
        return self.status(task_id)

    def current(self, task_id, artifact):
        row, card = self.task(task_id)
        if row["check_version"] != check_version(card):
            raise FlowError("verification implementation changed; create a new task revision ID and re-run")
        if row["state"] not in ("ready", "failed", "verified", "stale"):
            raise FlowError("candidate not ready")
        root, fingerprint, entries = self.snapshot(artifact)
        if row["artifact_sha"] != fingerprint:
            with self.db:
                self.db.execute("UPDATE tasks SET state='stale' WHERE id=? AND artifact_sha=? AND check_version=?", (task_id, row["artifact_sha"], row["check_version"]))
            raise FlowError("candidate changed; producer must submit it and independent checks must be rerun")
        if row["state"] == "stale":
            raise FlowError("candidate marked stale; submit it again")
        return row, card, root, fingerprint, entries

    def record(self, task_id, verifier, check_id, artifact):
        row, card, root, fingerprint, entries = self.current(task_id, artifact)
        if identifier(verifier, "verifier") == card["producer"]:
            raise FlowError("producer cannot attest their own work as independent verifier")
        check = next((c for c in card["checks"] if c["id"] == check_id), None)
        if check is None:
            raise FlowError("unknown check")
        observed = run_adapter(check, root, entries)
        if self.snapshot(artifact)[1] != fingerprint:
            raise FlowError("candidate changed during check; rerun on a frozen copy")
        event = {"task_id": task_id, "artifact_sha": fingerprint, "check_version": row["check_version"],
                 "check_id": check_id, "verifier": verifier, "result": observed}
        with self.db:
            locked = self.db.execute("UPDATE tasks SET state=state WHERE id=? AND artifact_sha=? AND check_version=? AND state!='stale'", (task_id, fingerprint, row["check_version"]))
            if not locked.rowcount:
                raise FlowError("candidate changed; evidence was not recorded")
            self.db.execute("INSERT OR IGNORE INTO proof VALUES (?,?,?,?,?,?,?)", (task_id, fingerprint, row["check_version"], check_id, verifier, canonical(observed), digest(event)))
            if not observed["passed"]:
                self.db.execute("UPDATE tasks SET state='failed' WHERE id=?", (task_id,))
        return self.status(task_id)

    def verified_now(self, task_id, artifact):
        row, card, root, fingerprint, entries = self.current(task_id, artifact)
        if card.get("dependencies"):
            # Stored dependency status alone is not evidence of current content; explicit artifact handoff is required.
            for dep in card["dependencies"]:
                if self.task(dep)[0]["state"] != "verified":
                    raise FlowError(f"dependency {dep} is not recorded as verified")
        failure = []
        for check in card["checks"]:
            p = self.db.execute("SELECT * FROM proof WHERE task_id=? AND artifact_sha=? AND check_version=? AND check_id=?",
                (task_id, fingerprint, row["check_version"], check["id"])).fetchone()
            if not p:
                failure.append(f"{check['id']}: missing independent evidence")
                continue
            stored = json.loads(p["result"])
            expected = {"task_id": task_id, "artifact_sha": fingerprint, "check_version": row["check_version"],
                        "check_id": check["id"], "verifier": p["verifier"], "result": stored}
            actual = run_adapter(check, root, entries)
            if p["verifier"] == card["producer"] or digest(expected) != p["evidence_sha"] or actual != stored or not actual["passed"]:
                failure.append(f"{check['id']}: failed, altered, stale or self-attested evidence")
        if self.snapshot(artifact)[1] != fingerprint:
            raise FlowError("candidate changed during verification")
        with self.db:
            updated = self.db.execute("UPDATE tasks SET state=? WHERE id=? AND artifact_sha=? AND check_version=? AND state!='stale'", ("failed" if failure else "verified", task_id, fingerprint, row["check_version"]))
            if not updated.rowcount:
                raise FlowError("candidate changed; verification was not recorded")
        return dict(self.status(task_id), reasons=failure)

    def event(self, task_id, artifact_sha, check_version, kind, event_id, summary):
        row, _ = self.task(task_id)
        if kind not in EVENT_TYPES or artifact_sha != row["artifact_sha"] or check_version != row["check_version"]:
            raise FlowError("event kind or candidate/version mismatch")
        identifier(event_id, "event id")
        if not isinstance(summary, str) or not summary.strip():
            raise FlowError("summary is required")
        with self.db:
            cursor = self.db.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)",
                                     (task_id, artifact_sha, check_version, kind, event_id, summary))
        return {"accepted": bool(cursor.rowcount), "next_action": "review current task; event alone never verifies or publishes"}

    def learn(self, category, event_id, summary, explicit=False):
        identifier(category, "lesson category")
        identifier(event_id, "feedback id")
        if not isinstance(summary, str) or not summary.strip():
            raise FlowError("summary required")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO feedback VALUES (?,?,?,?)", (category, event_id, summary, int(explicit)))
            count, direct = self.db.execute("SELECT COUNT(*),MAX(explicit) FROM feedback WHERE category=?", (category,)).fetchone()
            if count >= 3 or direct:
                self.db.execute("INSERT OR IGNORE INTO lessons VALUES (?,'candidate',NULL)", (category,))
        lesson = self.db.execute("SELECT state FROM lessons WHERE category=?", (category,)).fetchone()
        return {"category": category, "distinct_events": count, "lesson_state": lesson["state"] if lesson else "collecting"}

    def promote(self, category, positive, positive_artifact, negative, negative_artifact, check_id):
        category = identifier(category, "lesson category")
        record = self.db.execute("SELECT state,regression FROM lessons WHERE category=?", (category,)).fetchone()
        if not record:
            raise FlowError("lesson has not reached candidate threshold")
        if positive == negative:
            raise FlowError("positive and negative fixture tasks must differ")
        proofs = []
        versions = []
        for task_id, artifact, expected in [(positive, positive_artifact, True), (negative, negative_artifact, False)]:
            row, card, root, fp, entries = self.current(task_id, artifact)
            check = next((c for c in card["checks"] if c["id"] == check_id), None)
            if check is None:
                raise FlowError("regression check not present")
            versions.append(digest({"adapter_version": ADAPTER_VERSION, "source_sha": ADAPTER_SOURCE_SHA, "check": check}))
            p = self.db.execute("SELECT * FROM proof WHERE task_id=? AND artifact_sha=? AND check_version=? AND check_id=?",
                (task_id, fp, row["check_version"], check_id)).fetchone()
            actual = run_adapter(check, root, entries)
            if not p or p["verifier"] == card["producer"] or json.loads(p["result"]) != actual or actual["passed"] is not expected or self.snapshot(artifact)[1] != fp:
                raise FlowError("regression requires current independent positive and negative evidence")
            event = {"task_id": task_id, "artifact_sha": fp, "check_version": row["check_version"], "check_id": check_id, "verifier": p["verifier"], "result": actual}
            if digest(event) != p["evidence_sha"]:
                raise FlowError("regression evidence was altered")
            proofs.append({"task_id": task_id, "artifact_sha": fp, "evidence_sha": p["evidence_sha"], "expected": expected})
        if versions[0] != versions[1]:
            raise FlowError("regression fixtures must use identical check definition")
        regression = canonical({"check_fingerprint": versions[0], "fixtures": proofs})
        with self.db:
            self.db.execute("UPDATE lessons SET state='promoted-local',regression=? WHERE category=?", (regression, category))
        return {"category": category, "state": "promoted-local", "regression": json.loads(regression), "published": False}


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True, help="local SQLite ledger outside candidate artifacts")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    op = sub.add_parser("open"); op.add_argument("card")
    st = sub.add_parser("status"); st.add_argument("task_id")
    st = sub.add_parser("start"); st.add_argument("task_id"); st.add_argument("--actor", required=True)
    st = sub.add_parser("ready"); st.add_argument("task_id"); st.add_argument("--actor", required=True); st.add_argument("--artifact", required=True)
    st = sub.add_parser("record-proof"); st.add_argument("task_id"); st.add_argument("--verifier", required=True); st.add_argument("--check", required=True); st.add_argument("--artifact", required=True)
    st = sub.add_parser("verify"); st.add_argument("task_id"); st.add_argument("--artifact", required=True)
    st = sub.add_parser("event"); st.add_argument("task_id"); st.add_argument("--artifact-sha", required=True); st.add_argument("--check-version", required=True); st.add_argument("--kind", choices=sorted(EVENT_TYPES), required=True); st.add_argument("--event-id", required=True); st.add_argument("--summary", required=True)
    st = sub.add_parser("learn"); st.add_argument("category"); st.add_argument("--event-id", required=True); st.add_argument("--summary", required=True); st.add_argument("--explicit", action="store_true")
    st = sub.add_parser("promote"); st.add_argument("category"); st.add_argument("--positive", required=True); st.add_argument("--positive-artifact", required=True); st.add_argument("--negative", required=True); st.add_argument("--negative-artifact", required=True); st.add_argument("--check", required=True)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        ledger = Ledger(args.db)
        if args.cmd == "init": result = {"initialized": True, "schema_version": SCHEMA_VERSION}
        elif args.cmd == "open": result = ledger.open(load_json(args.card))
        elif args.cmd == "status": result = ledger.status(args.task_id)
        elif args.cmd == "start": result = ledger.start(args.task_id, args.actor)
        elif args.cmd == "ready": result = ledger.ready(args.task_id, args.actor, args.artifact)
        elif args.cmd == "record-proof": result = ledger.record(args.task_id, args.verifier, args.check, args.artifact)
        elif args.cmd == "verify": result = ledger.verified_now(args.task_id, args.artifact)
        elif args.cmd == "event": result = ledger.event(args.task_id,args.artifact_sha,args.check_version,args.kind,args.event_id,args.summary)
        elif args.cmd == "learn": result = ledger.learn(args.category,args.event_id,args.summary,args.explicit)
        else: result = ledger.promote(args.category,args.positive,args.positive_artifact,args.negative,args.negative_artifact,args.check)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        if args.cmd == "verify" and result["state"] != "verified":
            return 2
        if args.cmd == "record-proof" and any(p["check_id"] == args.check and not p["result"]["passed"] for p in result["proofs"]):
            return 2
        return 0
    except (FlowError, OSError, ValueError, sqlite3.Error, TypeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
