"""Did the lead show? Shared by build.py (call confirmation) and recovery.py (call recovery). No network.

Sheila, Dec 14, 2026 (Gino's Dec 6-12 recoveries were overcounted, 6 shows instead of 4):
- Ronnie Patel (Dec 8): only Solomon and his two notetakers joined the Zoom, but the notetakers' names were spelled
  with look-alike Cyrillic letters ("Firеflies.аі Notеtakеr"), so the bot filter missed them and counted a bot as the
  lead. fold() turns look-alike letters back into plain Latin before the bot check, and a name that still mixes Latin
  with another alphabet is treated as a bot.
- Edward McGraugh (Dec 10): nobody joined the Zoom; Solomon phoned him afterwards (6 min) and he didn't remember
  booking. #closer-eod and call-reviewer (eod.calls, held_from "phone") both said Showed. For a call Gino rebooked:
  the lead joined the Zoom = showed; didn't join = no-show, unless a phone call with them ran over 12 minutes
  (rebook_result). call-reviewer's own categorization is left as it is (Kevin James, Dec 9: he tried to join and had
  technical trouble, so call-reviewer keeps him as showed; the tracker counts him as a no-show).
- call-reviewer (Supabase project rcpzrxuhzacakrlglxuv, eod.calls) is the first source: it already weighs the
  recording, the Zoom, the closer's form and the closer's own corrections. #closer-eod and our own Zoom check are the
  fallback when call-reviewer has no row for the call.
"""
import json, os, re, unicodedata
from datetime import datetime

# Look-alike letters from other alphabets that render like Latin ones (Cyrillic, Greek, a few others).
_CONF = {
    # Cyrillic lower
    "а": "a", "в": "b", "е": "e", "ё": "e", "һ": "h", "і": "i", "ї": "i", "ј": "j", "к": "k", "ӏ": "l",
    "м": "m", "н": "h", "о": "o", "р": "p", "ԛ": "q", "с": "c", "т": "t", "у": "y", "х": "x", "ѕ": "s",
    "ԁ": "d", "ԝ": "w", "ү": "y", "ɡ": "g",
    # Cyrillic upper
    "А": "A", "В": "B", "Е": "E", "Ё": "E", "Һ": "H", "І": "I", "Ї": "I", "Ј": "J", "К": "K", "Ӏ": "I",
    "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T", "У": "Y", "Х": "X", "Ѕ": "S", "Ԁ": "D",
    "Ԝ": "W", "Ү": "Y",
    # Greek
    "α": "a", "β": "b", "ε": "e", "η": "n", "ι": "i", "κ": "k", "ν": "v", "ο": "o", "ρ": "p", "τ": "t",
    "υ": "u", "χ": "x", "ω": "w", "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I", "Κ": "K",
    "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Υ": "Y", "Χ": "X",
    # dotless i, small capitals and other common stand-ins
    "ı": "i", "ʟ": "l", "ɪ": "i", "ᴏ": "o", "ᴛ": "t", "ᴇ": "e", "ᴀ": "a", "ʀ": "r", "ɴ": "n",
}
_TR = str.maketrans(_CONF)

BOTS = ("notetaker", "note taker", "read.ai", "readai", "fireflies", "otter", "fathom", "tldv", "fyxer", " bot",
        "'s cal", "recorder", "assistant", "meeting note", "notes by", "ai notes", "avoma",
        "krisp", "circleback", "bluedot", "tactiq", "sembly")


def fold(s):
    """Lower-case Latin text with look-alike letters, accents and full-width forms turned into plain Latin."""
    s = unicodedata.normalize("NFKC", s or "").translate(_TR)
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return " ".join(s.lower().replace("’", "'").split())


def _mixed_script(s):
    """True when a name mixes Latin letters with letters of another alphabet in one word: a spoofed name. A name
    written wholly in another alphabet (a real Cyrillic or Greek name) is not mixed."""
    for w in unicodedata.normalize("NFKC", s or "").split():
        kinds = {"LATIN" in unicodedata.name(c, "") for c in w if c.isalpha()}
        if len(kinds) == 2:
            return True
    return False


def is_bot(name):
    return any(b in fold(name) for b in BOTS) or _mixed_script(name)


def guests(participants, staff, staff_domains=()):
    """Zoom participants who are neither staff nor a notetaker bot."""
    staff_f = {fold(x) for x in staff}
    out = []
    for x in participants or []:
        n = (x.get("name") or "").strip()
        em = (x.get("user_email") or x.get("email") or "").lower()
        if not n or is_bot(n) or fold(n) in staff_f:
            continue
        if em and any(em.endswith("@" + d) for d in staff_domains):
            continue
        out.append(n)
    return out


def zoom(meeting, staff, staff_domains=()):
    """Close meeting -> "Showed (Zoom)" / "No-show (Zoom)" / "Zoom never started" / None (no Zoom data)."""
    z = [i for i in (meeting.get("integrations") or []) if i.get("integration_name") == "zoom"]
    if not z:
        return None
    parts = z[0].get("integration_data", {}).get("participants") or []
    if not parts:
        return "Zoom never started"
    return "Showed (Zoom)" if guests(parts, staff, staff_domains) else "No-show (Zoom)"


# ---------------- call-reviewer (eod.calls) ----------------
def load_cr(d):
    """DIR/cr_calls.json (the read-only query's rows, RUNBOOK step 3) -> {lead_id: [rows]}. Missing file -> {}."""
    p = os.path.join(d, "cr_calls.json")
    if not os.path.exists(p):
        return {}
    rows = json.load(open(p))
    if not isinstance(rows, list):        # an error object: the step failed, fall back to the other sources
        return {}
    out = {}
    for r in rows:
        if r.get("lead_id"):
            out.setdefault(r["lead_id"], []).append(r)
    return out


def _t(s):
    s = str(s).replace(" ", "T")
    if s.endswith("+00"):
        s += ":00"
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def cr_row(cr, lead, starts_at):
    """The call-reviewer row for this lead's call starting at starts_at (same minute), or None."""
    want = _t(starts_at)
    for r in cr.get(lead, []):
        try:
            if abs((_t(r["starts_at"]) - want).total_seconds()) < 60:
                return r
        except (KeyError, ValueError):
            continue
    return None


PHONE_SHOW_SEC = 12 * 60   # Sheila, Dec 14: a phone call with the lead longer than 12 minutes counts as a show


def cr_phone_sec(r):
    """The answered phone call call-reviewer used ("answered phone call of 359s"), in seconds, or 0."""
    m = re.search(r"answered phone call of (\d+)s", (r or {}).get("why") or "")
    return int(m.group(1)) if m else 0


def rebook_result(cr, eod_res=None, zoom_res=None, phone_sec=()):
    """Did the lead show for a call Gino rebooked? (Sheila, Dec 14, 2026.) One clean-cut rule:

    - The lead joined the call: call-reviewer's recording has 2+ speakers or a guest joined the Zoom, or our own Zoom
      check found a guest. -> Showed.
    - They didn't join, and the closer (or anyone) had an answered phone call with them around the call time longer than
      12 minutes (phone_sec: those calls' lengths in seconds, plus the one call-reviewer used). -> Showed.
    - They didn't join and no phone call ran over 12 minutes: chasing them by phone doesn't make it a show. -> No-show,
      whatever call-reviewer or #closer-eod say (Edward McGraugh, Dec 10, 6 min; Kevin James, Dec 9, 8 min).
    - Cancelled or rescheduled before the call: "Cancelled or rescheduled".
    - Only when there's no Zoom data at all (we can't tell whether they joined) do the closer's own words decide
      (call-reviewer's outcome, then #closer-eod).
    Returns None when no source says anything (the caller keeps the earlier run's result).
    """
    o = ((cr or {}).get("outcome") or "").lower()
    if o.startswith("cancel") or o.startswith("resched"):
        return "Cancelled or rescheduled"
    sp, zg = (cr or {}).get("recording_speakers") or 0, (cr or {}).get("zoom_guests") or 0
    why = ((cr or {}).get("why") or "").strip()
    if sp >= 2 or zg >= 1:
        return f"Showed (call-reviewer: {why or 'the lead joined the Zoom'})"
    if zoom_res == "Showed (Zoom)":
        return "Showed (Zoom: the lead joined)"
    best = max([int(x or 0) for x in phone_sec] + [cr_phone_sec(cr)])
    mins = f"{best / 60:.0f} min" if best >= 60 else "under 1 min"
    if best > PHONE_SHOW_SEC:
        return f"Showed (didn't join the Zoom; phone call with the closer, {mins})"
    zoom_known = (cr is not None and (cr.get("zoom_minutes") is not None or cr.get("recording_speakers") is not None)) \
        or zoom_res in ("No-show (Zoom)", "Zoom never started")
    if zoom_known:
        return "No-show (didn't join the Zoom" + (f"; phone call only {mins}, under 12" if best else "") + ")"
    # No Zoom data: go by the closer, but a short phone call alone is still not a show.
    if o == "showed" and (cr or {}).get("held_from") != "phone":
        return f"Showed (call-reviewer: {(cr or {}).get('held_from') or 'closer'}{': ' + why if why else ''}; no Zoom data)"
    if o in ("showed", "no_show"):
        return "No-show (call-reviewer" + (f": {why}" if why and o == "no_show" else ": phone call only, under 12 min") + ")"
    if eod_res:
        if eod_res.startswith("Showed"):
            return "Showed (#closer-eod; no Zoom data)"
        return eod_res
    return None
