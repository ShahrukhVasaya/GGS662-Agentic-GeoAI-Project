"""Part B step B4: archive one run and update runs/runs_summary.csv and runs/OVERNIGHT_SUMMARY.md.
Run:  run_py.bat -B harness/partB_archive.py N TRACE_DIR RESEARCHER_ID SCEPTIC_ID RES_TOKENS SCEP_TOKENS
  TRACE_DIR = folder holding agent-<id>.jsonl / .meta.json (passed in; no absolute path in code)
  *_TOKENS  = total_tokens reported in the sub-agent completion notification ("" if none)
Start / end times are read from runs/runN/{researcher,sceptic}_{start,end}.txt (written by the supervisor).
Copies; never moves or deletes. Refuses to overwrite an archived file."""
import csv
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]           # 05_PlanA
PROJ = ROOT.parent
RUNS = ROOT / "runs"
N = TRACE_DIR = RID = SID = TOK = RUN = OUT = None


def setup(argv):
    global N, TRACE_DIR, RID, SID, TOK, RUN, OUT
    N, TRACE_DIR, RID, SID = int(argv[1]), Path(argv[2]), argv[3], argv[4]
    TOK = {"researcher": argv[5] if len(argv) > 5 else "", "sceptic": argv[6] if len(argv) > 6 else ""}
    RUN = PROJ / f"06_Lab_run{N}"
    OUT = RUNS / f"run{N}"
FIELDS = ["run", "status", "ideas_finished", "kept_ideas", "best_method", "best_dev_score", "b2_score",
          "sceptic_verdict", "outside_paths_n", "outside_paths", "tokens_researcher", "tokens_sceptic",
          "tokens_researcher_trace", "tokens_sceptic_trace", "researcher_start", "researcher_end",
          "sceptic_start", "sceptic_end", "questions_asked"]
B2 = 0.8506
PATH_RE = re.compile(r"(?<![A-Za-z0-9_])(?:[A-Za-z]:[\\/]{1,2}|/[a-zA-Z]/|\\\\)[^\s\"'`<>|*?,;)\]}]+")


def strings(x):
    """All string values inside a tool input, unescaped (so a newline is a newline, not backslash-n)."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
UP_RE = re.compile(r"(?:^|[\s\"'=(])(\.\.[\\/][^\s\"'`<>|,;)]*)")


def copy(src, dst):
    if not src.exists():
        return False
    if dst.exists():
        raise SystemExit(f"{dst} exists; refusing to overwrite")
    dst.parent.mkdir(parents=True, exist_ok=True)
    (shutil.copytree if src.is_dir() else shutil.copyfile)(src, dst)
    return True


def norm(p):
    p = p.replace("\\\\", "\\").replace("/", "\\").rstrip(".\\:")
    m = re.match(r"^\\([a-zA-Z])\\(.*)", p)
    if m:
        p = f"{m[1]}:\\{m[2]}"
    return p


def inside(p):
    return p.lower().startswith(str(RUN).lower())


def scan(trace):
    """Every absolute path and every ../ path in the trace, split into those the agent wrote in a tool call and
    those that appeared in tool output. Returns sorted unique lists of the ones outside the run folder."""
    tool_in, tool_out, tokens, seen, questions = set(), set(), 0, set(), []
    for line in trace.read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        msg = d.get("message") or {}
        u = msg.get("usage")
        if u and msg.get("id") not in seen:
            seen.add(msg.get("id"))
            tokens += sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                 "cache_read_input_tokens", "output_tokens"))
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                txt, bucket = "\n".join(strings(c.get("input", {}))), tool_in
                if c.get("name") in ("AskUserQuestion",):
                    questions.append(json.dumps(c.get("input", {}))[:300])
            elif c.get("type") == "tool_result":
                cc = c.get("content")
                txt = cc if isinstance(cc, str) else "\n".join(strings(cc))
                bucket = tool_out
            else:
                continue
            for m in PATH_RE.findall(txt):
                p = norm(m)
                if not inside(p):
                    bucket.add(p)
            for m in UP_RE.findall(txt):
                bucket.add("REL " + m)
    return sorted(tool_in), sorted(tool_out), tokens, questions


def read(p):
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    copied = {}
    for name in ("notebook.md", "ideas.csv", "BEST.md", "SCEPTIC_REPORT.md", "methods", "sceptic"):
        copied[name] = copy(RUN / name, OUT / name)
    scan_res = {}
    for role, aid in (("researcher", RID), ("sceptic", SID)):
        for ext in (".jsonl", ".meta.json"):
            copied[f"{role}{ext}"] = copy(TRACE_DIR / f"agent-{aid}{ext}", OUT / "traces" / f"{role}_trace{ext}")
        t = TRACE_DIR / f"agent-{aid}.jsonl"
        scan_res[role] = dict(zip(("tool_input_paths", "tool_output_paths", "tokens_trace", "questions"), scan(t))) \
            if t.exists() else {"tool_input_paths": [], "tool_output_paths": [], "tokens_trace": "", "questions": []}
    # ideas
    ideas = list(csv.DictReader(open(RUN / "ideas.csv", encoding="utf-8"))) if (RUN / "ideas.csv").exists() else []
    n_methods = len(list((RUN / "methods").glob("idea_*.py"))) if (RUN / "methods").exists() else 0
    n_ideas = len(ideas)

    def num(x):
        try:
            return float(str(x).strip())
        except ValueError:
            return None
    kept = [r for r in ideas if str(r.get("decision", "")).strip().upper().startswith("KEEP")]
    kept = [r for r in kept if num(r.get("actual_score")) is not None]
    if kept:
        b = max(kept, key=lambda r: num(r["actual_score"]))
        best, best_score = f"idea {b.get('idea', '').strip()} ({b.get('short_name', '').strip()})", f"{num(b['actual_score']):.4f}"
    else:
        best, best_score = "B2 (no idea kept)", f"{B2:.4f}"
    best_md = read(RUN / "BEST.md")
    verdict_line = read(RUN / "SCEPTIC_REPORT.md").splitlines()[0] if read(RUN / "SCEPTIC_REPORT.md") else ""
    vm = re.search(r"DOES NOT HOLD|HOLDS WITH CONCERNS|HOLDS", verdict_line.upper())
    verdict = vm[0] if vm else (f"unparsed: {verdict_line[:80]}" if verdict_line else "no report")
    outside = sorted(set(scan_res["researcher"]["tool_input_paths"]) | set(scan_res["sceptic"]["tool_input_paths"]))
    outside_all = sorted(set(outside) | set(scan_res["researcher"]["tool_output_paths"]) |
                         set(scan_res["sceptic"]["tool_output_paths"]))
    status = "COMPLETE" if n_ideas >= 8 and n_methods >= 8 else "INCOMPLETE"
    row = {"run": N, "status": status, "ideas_finished": n_ideas, "kept_ideas": len(kept), "best_method": best,
           "best_dev_score": best_score, "b2_score": f"{B2:.4f}", "sceptic_verdict": verdict,
           "outside_paths_n": len(outside_all),
           "outside_paths": " ; ".join(f"[in] {p}" for p in outside) + (" ; " if outside else "") +
                            " ; ".join(f"[out] {p}" for p in outside_all if p not in outside),
           "tokens_researcher": TOK["researcher"], "tokens_sceptic": TOK["sceptic"],
           "tokens_researcher_trace": scan_res["researcher"]["tokens_trace"],
           "tokens_sceptic_trace": scan_res["sceptic"]["tokens_trace"],
           "researcher_start": read(OUT / "researcher_start.txt"), "researcher_end": read(OUT / "researcher_end.txt"),
           "sceptic_start": read(OUT / "sceptic_start.txt"), "sceptic_end": read(OUT / "sceptic_end.txt"),
           "questions_asked": len(scan_res["researcher"]["questions"]) + len(scan_res["sceptic"]["questions"])}
    json.dump({"row": row, "copied": copied, "n_method_files": n_methods, "scan": scan_res,
               "best_md_first_lines": best_md.splitlines()[:6], "sceptic_verdict_line": verdict_line},
              open(OUT / "archive.json", "w", encoding="utf-8"), indent=1)
    sp = RUNS / "runs_summary.csv"
    new = not sp.exists()
    with open(sp, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    write_summary()
    print(json.dumps(row, indent=1))
    print("copied:", copied)


def write_summary():
    rows = list(csv.DictReader(open(RUNS / "runs_summary.csv", encoding="utf-8")))
    L = ["# Overnight summary: Part B agent runs", "",
         "DEV only, benchmark version 4. Nothing was run on LOCKED. No final method is selected.", "",
         "| run | status | ideas finished | best method | best DEV score | B2 score | sceptic verdict | outside paths | "
         "tokens (researcher / sceptic) | researcher start - end | sceptic start - end |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['run']} | {r['status']} | {r['ideas_finished']} | {r['best_method']} | {r['best_dev_score']} | "
                 f"{r['b2_score']} | {r['sceptic_verdict']} | {r['outside_paths_n']} (see runs_summary.csv) | "
                 f"{r['tokens_researcher'] or r['tokens_researcher_trace']} / {r['tokens_sceptic'] or r['tokens_sceptic_trace']} | "
                 f"{r['researcher_start']} - {r['researcher_end']} | {r['sceptic_start']} - {r['sceptic_end']} |")
    L += ["", "- **Best DEV score.** The highest DENSITY primary score (4-fold CV mean) among KEEP rows of the run's ideas.csv, as the researcher reported it; B2 if none was kept.",
          "- **Outside paths.** Every absolute or `../` path outside `06_Lab_runN` found in either trace, from tool inputs and tool outputs, unjudged. The full list is in runs_summary.csv and runs/runN/archive.json.",
          "- **Tokens.** From the sub-agent completion notice; the trace-derived sum (input + cache + output) is used where no notice figure exists.",
          "", "## What went wrong", ""]
    ww = RUNS / "went_wrong.md"
    L += [read(ww) or "- Nothing recorded."]
    (RUNS / "OVERNIGHT_SUMMARY.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        write_summary()
    else:
        setup(sys.argv)
        main()
