#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deep READ-ONLY idea extraction from the remaining 11 open-source repos, on a disposable cloud runner."""
import json, os, re, shutil, subprocess, time
from pathlib import Path

BASE = Path("/tmp/qqgrp_learn_rest")
BASE.mkdir(parents=True, exist_ok=True)
REPOS = [
    "hlwtl/qqgj", "hlwtl/ubiquitous-couscous", "hlwtl/qqcytq",
    "596008520/QQAutoExec", "caspartse/QQ-Groups-Spider",
    "xZhongjie/astrbot_plugin_group_join_audit",
    "Hxjjxg/qq_group_join", "Hxjjxg/qq_group_join_extension",
    "zjj1280637679-ship-it/astrbot_plugin_auto_join_group_invite",
    "keaikeai1234567/qq-group-join-leave-manager", "LinYiOWO/QQ_group_join",
]
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".rar", ".7z", ".exe", ".dll",
            ".so", ".mp4", ".pdf", ".woff", ".woff2", ".ttf", ".pyc"}
DESIGN = re.compile(r"加群|搜群|入群|答题|问题|风控|封号|限速|间隔|队列|后台|登录|扫码|token|cookie|"
                    r"验证码|打码|审核|同意|邀请|接口|协议|注入|hook|headless|批量|群号|"
                    r"join|group|verify|answer|spider|crawl|MYQQ|qun\.qq\.com", re.I)
URL_RE = re.compile(r"https?://[^\s\"'`<>\]\)]{8,160}")

def run(cmd, cwd=None, timeout=90):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, errors="replace")
        return p.returncode, (p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr else "")
    except Exception as e:
        return -1, f"[ERR {type(e).__name__}: {e}]"

def probe(full):
    name = full.split("/")[-1]
    dest = BASE / (full.replace("/", "__"))
    rec = {"repo": full, "url": "https://github.com/" + full}
    rc, out = run(["curl", "-sSL", "--max-time", "18", "https://api.github.com/repos/" + full])
    try:
        m = json.loads(out)
        rec["github"] = {k: m.get(k) for k in ("description", "stargazers_count", "pushed_at",
                                               "created_at", "language", "archived", "topics")}
    except Exception:
        rec["github"] = {"rc": rc}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    rc, out = run(["git", "clone", "--depth", "3", "--filter=blob:none",
                   "https://github.com/" + full + ".git", str(dest)], timeout=120)
    rec["clone_rc"] = rc
    if rc != 0 or not dest.exists():
        rec["status"] = "clone_failed"
        return rec
    files = []
    for p in dest.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            files.append(str(p.relative_to(dest)))
    rec["file_count"] = len(files)
    rec["tree"] = sorted(files)[:100]
    readmes = [f for f in files if re.match(r"^readme(\.|$|[-_.])", f, re.I) or "/readme" in f.lower()]
    rec["readme_texts"] = {}
    for rf in readmes[:3]:
        try:
            rec["readme_texts"][rf] = (dest / rf).read_text(encoding="utf-8", errors="replace")[:10000]
        except Exception:
            pass
    snippets = []
    for rel in sorted(files):
        if Path(rel).suffix.lower() in SKIP_EXT or rel in readmes:
            continue
        fp = dest / rel
        try:
            if fp.stat().st_size > 100000:
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        design_lines = [ln.strip()[:200] for ln in txt.splitlines() if DESIGN.search(ln)][:14]
        urls = sorted(set(URL_RE.findall(txt)))[:10]
        if design_lines or urls:
            snippets.append({"path": rel, "design_lines": design_lines, "urls": urls})
        if len(snippets) >= 22:
            break
    rec["snippets"] = snippets
    rec["status"] = "deep_extracted"
    return rec

def main():
    out = []
    for r in REPOS:
        print("DEEP", r, flush=True)
        try:
            out.append(probe(r))
        except Exception as e:
            out.append({"repo": r, "status": "error", "error": repr(e)})
    p = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "deep_oss_rest.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DONE", p, p.stat().st_size, flush=True)

if __name__ == "__main__":
    main()
