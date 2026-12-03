"""Offline: build and render the weekly management card from the files weekly/plan.py told you to fetch.

Usage: python3 -I weekly/build.py DIR SEND      (SEND = the Monday it goes out, US Eastern, YYYY-MM-DD)

Reads DIR/cc_runs.json, cc_week.json and rec_week.json. Writes DIR/cc-weekly-data.json and renders
DIR/cc-weekly-<week start>.png with weekly/render.js (Node + Playwright). Prints one JSON line:
  {"ready": true, "week": ..., "range": ..., "png": ..., "check": {...}}   the numbers to compare with the PNG
  {"ready": false, "reason": ...}   this morning's tracker run hasn't saved last week yet (wait, or DM Sheila)
The card only lays out what the nightly tracker run stored (tracker/pipeline/supa.py counts it). No network.
"""
import json, os, subprocess, sys
from datetime import date, datetime, timedelta

D, send = sys.argv[1], date.fromisoformat(sys.argv[2])
wk0 = send - timedelta(days=8)   # Sunday to Saturday (Sheila, Dec 3, 2026)
sat = wk0 + timedelta(days=6)


def load(f):
    try:
        x = json.load(open(os.path.join(D, f)))
    except (FileNotFoundError, ValueError):
        return None
    return x if isinstance(x, list) else None


def stop(reason):
    print(json.dumps({"ready": False, "week": wk0.isoformat(), "reason": reason}))
    sys.exit(0)


runs, ccw, recw = load("cc_runs.json"), load("cc_week.json"), load("rec_week.json")
if runs is None or ccw is None or recw is None:
    stop("a Supabase read failed or returned an error (cc_runs.json, cc_week.json or rec_week.json is not a JSON list)")
run = runs[0] if runs else {}
through = date.fromisoformat(run["data_through"]) if run.get("data_through") else None
if not through or through < sat:
    stop(f"the tracker has data through {through}, the card needs {sat} (this morning's 5:41am ET tracker run)")
if not ccw or not recw:
    stop(f"no confirm_week_sun or recovery_week_sun record for {wk0} in Supabase")
cc, rec = ccw[0]["payload"], recw[0]["payload"]

short = lambda x: x.strftime("%a %b ") + str(x.day)
rt = datetime.fromisoformat(run["run_id"])
asof = (f"Data through {through.strftime('%a, %b ')}{through.day} · tracker run "
        f"{rt.strftime('%b ')}{rt.day}, {rt.strftime('%I:%M').lstrip('0')}{rt.strftime('%p').lower()} ET")
data = {"range": f"{short(wk0)} – {short(sat)}", "asof": asof, "cc": cc, "rec": rec}
dj = os.path.join(D, "cc-weekly-data.json")
json.dump(data, open(dj, "w"))

png = os.path.abspath(os.path.join(D, f"cc-weekly-{wk0}.png"))
subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.js"), png, dj],
               check=True, stdout=subprocess.DEVNULL)
o = cc["outcomes"]
print(json.dumps({"ready": True, "week": wk0.isoformat(), "range": data["range"], "png": png,
                  "check": {"scheduled": cc["scheduled"], "in_queue": cc["in_queue"], "worked": cc["worked"],
                            "not_worked": cc["not_worked"], "outcomes_add_up": sum(o.values()) == cc["worked"],
                            "lost": rec["new"]["lost"], "bonus": rec["bonus"]}}))
