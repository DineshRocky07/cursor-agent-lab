"""Offline application ledger for Codex. No network access or browser credentials."""
import argparse
import json
import sqlite3
import re
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode

ROOT = Path(__file__).resolve().parent / "private"


def canonical(url):
    p = urlsplit(url.strip())
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.port:
        raise ValueError("Use a public HTTPS job URL without credentials.")
    keep = []
    for k, v in parse_qsl(p.query):
        if re.search("token|session|password|signature|secret|auth|email", k, re.I):
            raise ValueError("Use the public listing, not a personal application link.")
        if not k.lower().startswith("utm_") and k.lower() not in ("source", "gh_src", "ref"):
            keep.append((k, v))
    return p.hostname.removeprefix("www.") + p.path.rstrip("/") + ("?" + urlencode(sorted(keep)) if keep else "")


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY, company TEXT, role TEXT, url TEXT, jobkey TEXT UNIQUE,
        status TEXT, note TEXT, updated TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return db


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.casefold())


def reserve(db, company, role, url):
    if not norm(company) or not norm(role):
        raise ValueError("Company and role required")
    key = norm(company) + "|" + norm(role)
    link = canonical(url)
    with db:
        db.execute("BEGIN IMMEDIATE")
        for row in db.execute("SELECT * FROM jobs"):
            if row["jobkey"] == key or (canonical(row["url"]) == link and
                    not urlsplit(url).path.rstrip("/").lower().endswith(("/career", "/careers"))):
                raise ValueError(f"Duplicate or prior attempt: #{row['id']} {row['status']}")
        return db.execute("INSERT INTO jobs(company,role,url,jobkey,status) VALUES(?,?,?,?,?)",
                          (company, role, url, key, "reserved")).lastrowid


def change(db, number, status, note):
    allowed = {"reserved": {"ready", "blocked", "skipped", "prior"},
               "blocked": {"ready", "skipped"}, "ready": {"sending", "blocked", "skipped"},
               "sending": {"confirmed", "unknown", "failed"},
               "unknown": {"confirmed", "failed"}, "failed": {"ready"}}
    if not note.strip():
        raise ValueError("Add a short reason or confirmation")
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT status FROM jobs WHERE id=?", (number,)).fetchone()
        if not row or status not in allowed.get(row[0], set()):
            raise ValueError("Invalid transition. Check history before proceeding.")
        db.execute("UPDATE jobs SET status=?,note=?,updated=CURRENT_TIMESTAMP WHERE id=?",
                   (status, note, number))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("check")
    r = sub.add_parser("reserve")
    for field in ("company", "role", "url"):
        r.add_argument(field)
    u = sub.add_parser("set")
    u.add_argument("id", type=int)
    u.add_argument("status")
    u.add_argument("note")
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    if args.cmd == "check":
        import hashlib
        profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8-sig"))
        if hashlib.sha256((ROOT / "resume.pdf").read_bytes()).hexdigest() != profile["resume_sha256"]:
            raise ValueError("Resume changed. Review and update its SHA-256 first.")
        print("Local profile and resume fingerprint verified.")
        return
    db = connect(ROOT / "jobs.sqlite")
    if args.cmd == "reserve":
        print("Reserved", reserve(db, args.company, args.role, args.url))
    elif args.cmd == "set":
        change(db, args.id, args.status, args.note)
        print("Saved", args.id, args.status)
    else:
        for row in db.execute("SELECT id,company,role,url,status,note,updated FROM jobs ORDER BY id DESC"):
            print(json.dumps(dict(row)))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, sqlite3.Error) as e:
        raise SystemExit(str(e))
