"""Offline: build and render the weekly management card from the files weekly/plan.py told you to fetch.

Usage: python3 -I weekly/build.py DIR SEND      (SEND = the Monday it goes out, US Eastern, YYYY-MM-DD)
       python3 -I weekly/build.py DIR SEND --month   (Sheila, Dec 4: the month before SEND, from the reads
       plan.py --month printed; renders DIR/cc-monthly-<YYYY-MM>.png, "week" in the JSON line is the month's first day)

Reads DIR/cc_runs.json, cc_week.json and rec_week.json. Writes DIR/cc-weekly-data.json and renders
DIR/cc-weekly-<week start>.png with weekly/render.js (Node + Playwright). Prints one JSON line:
  {"ready": true, "week": ..., "range": ..., "png": ..., "check": {...}}   the numbers to compare with the PNG
  {"ready": false, "reason": ...}   this morning's tracker run hasn't saved last week yet (wait, or DM Sheila)
The card only lays out what the nightly tracker run stored (tracker/pipeline/supa.py counts it). No network.
"""
import glob, json, os, subprocess, sys
from datetime import date, datetime, timedelta

D, send = sys.argv[1], date.fromisoformat(sys.argv[2])
MONTH = "--month" in sys.argv[3:]
wk0 = send - timedelta(days=8)   # Sunday to Saturday (Sheila, Dec 3, 2026)
sat = wk0 + timedelta(days=6)
if MONTH:   # Sheila, Dec 4, 2026: the month before SEND, rebuilt from the per-call rows in Supabase (see plan.py)
    sat = send.replace(day=1) - timedelta(days=1)
    wk0 = sat.replace(day=1)


def load(f):
    try:
        x = json.load(open(os.path.join(D, f)))
    except (FileNotFoundError, ValueError):
        return None
    return x if isinstance(x, list) else None


def stop(reason):
    print(json.dumps({"ready": False, "week": wk0.isoformat(), "reason": reason}))
    sys.exit(0)


def pages(prefix, size):
    """Paged reads (Supabase returns at most 1,000 rows per read). Stops if a read failed or the last page is full."""
    fs = sorted(glob.glob(os.path.join(D, f"{prefix}_*.json")), key=lambda f: int(f.rsplit("_", 1)[1][:-5]))
    out = []
    for f in fs:
        x = load(os.path.basename(f))
        if x is None:
            stop(f"a Supabase read failed or returned an error ({os.path.basename(f)} is not a JSON list)")
        out += x
    if not fs or len(x) == size:
        stop(f"{prefix}: the last page was full, so there may be more rows; add a page to weekly/plan.py --month")
    return out


runs = load("cc_runs.json")
if runs is None:
    stop("a Supabase read failed or returned an error (cc_runs.json is not a JSON list)")
run = runs[0] if runs else {}
through = date.fromisoformat(run["data_through"]) if run.get("data_through") else None
if not through or through < sat:
    stop(f"the tracker has data through {through}, the card needs {sat} (this morning's 5:41am ET tracker run)")
if MONTH:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tracker", "pipeline"))
    from summaries import cc_summary, rec_funnels   # the same rules the nightly run uses for the weeks
    # Only rows the latest run saved: each run rewrites every call and lost call since tracking began, so an older
    # last_run_id is a row the tracker no longer has (e.g. a lost call whose start was corrected).
    calls = [x for x in pages("calls", 500) if x.get("last_run_id") == run["run_id"]]
    if not calls:
        stop(f"no calls scheduled {wk0} to {sat} saved by the latest run ({run['run_id']})")
    dec = {x["review_key"]: (x.get("decision") or "").strip() for x in pages("reviews", 1000)}
    rows = [x["payload"] for x in pages("rec_rows", 1000) if x.get("last_run_id") == run["run_id"]]
    cc = dict(month=wk0.isoformat()[:7], **cc_summary([x["row"] for x in calls], dec))
    # Sheila, Dec 29: lost calls from call-reviewer, saved by the latest run in the weeks that touch the month. Every week
    # has to be there, else fall back to Close statuses (the card says so). Weeks before tracking began (Nov 24) don't exist.
    lw = load("rec_lost_weeks.json")
    if lw is None:
        stop("a Supabase read failed or returned an error (rec_lost_weeks.json is not a JSON list)")
    got = {x["record_id"]: x["payload"] for x in lw if x.get("last_run_id") == run["run_id"] and "lost_calls" in x["payload"]}
    s = max(wk0, date(2026, 11, 22))
    s -= timedelta(days=(s.weekday() + 1) % 7)
    need = [(s + timedelta(days=7 * i)).isoformat() for i in range((sat - s).days // 7 + 1)]
    lost = [c for w in need for c in got[w]["lost_calls"]] if need and all(w in got for w in need) else None
    rec = dict(month=wk0.isoformat()[:7], **rec_funnels(rows, wk0, sat, lost))
else:
    ccw, recw = load("cc_week.json"), load("rec_week.json")
    if ccw is None or recw is None:
        stop("a Supabase read failed or returned an error (cc_week.json or rec_week.json is not a JSON list)")
    if not ccw or not recw:
        stop(f"no confirm_week_sun or recovery_week_sun record for {wk0} in Supabase")
    cc, rec = ccw[0]["payload"], recw[0]["payload"]

short = lambda x: x.strftime("%a %b ") + str(x.day)
rt = datetime.fromisoformat(run["run_id"])
asof = (f"Data through {through.strftime('%a, %b ')}{through.day} · tracker run "
        f"{rt.strftime('%b ')}{rt.day}, {rt.strftime('%I:%M').lstrip('0')}{rt.strftime('%p').lower()} ET")
rec = {k: v for k, v in rec.items() if k != "lost_calls"}   # names stay out of the card's data
data = {"range": wk0.strftime("%B %Y") if MONTH else f"{short(wk0)} – {short(sat)}", "asof": asof, "cc": cc, "rec": rec,
        "period": "month" if MONTH else "week"}
tag = f"monthly-{wk0.isoformat()[:7]}" if MONTH else f"weekly-{wk0}"
dj = os.path.join(D, f"cc-{tag}-data.json")
json.dump(data, open(dj, "w"))

png = os.path.abspath(os.path.join(D, f"cc-{tag}.png"))
subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.js"), png, dj],
               check=True, stdout=subprocess.DEVNULL)
o = cc["outcomes"]
print(json.dumps({"ready": True, "week": wk0.isoformat(), "range": data["range"], "png": png,
                  "check": {"scheduled": cc["scheduled"], "in_queue": cc["in_queue"], "worked": cc["worked"],
                            "not_worked": cc["not_worked"], "outcomes_add_up": sum(o.values()) == cc["worked"],
                            "lost": rec["new"]["lost"], "lost_from": rec["new"].get("source", "close"), "bonus": rec["bonus"]}}))
