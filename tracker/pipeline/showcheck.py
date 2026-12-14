"""Did the lead show? Shared by build.py (call confirmation) and recovery.py (call recovery). No network.

Sheila, Dec 14, 2026 (Gino's Dec 6-12 recoveries were overcounted, 6 shows instead of 4):
- Ronnie Patel (Dec 8): only Solomon and his two notetakers joined the Zoom, but the notetakers' names were spelled
  with look-alike Cyrillic letters ("Firеflies.аі Notеtakеr"), so the bot filter missed them and counted a bot as the
  lead. fold() turns look-alike letters back into plain Latin before the bot check, and a name that still mixes Latin
  with another alphabet is treated as a bot.
- Edward McGraugh (Dec 10): nobody joined the Zoom; Solomon phoned him afterwards and he didn't remember booking.
  #closer-eod and call-reviewer (eod.calls, held_from "phone") both said Showed. For a call Gino rebooked, a lead
  counts as showed only if they were on the call: the recording has 2+ speakers or a guest joined the Zoom. A phone
  call alone, after nobody joined the Zoom, is a no-show.
- call-reviewer (Supabase project rcpzrxuhzacakrlglxuv, eod.calls) is the first source: it already weighs the
  recording, the Zoom, the closer's form and the closer's own corrections. #closer-eod and our own Zoom check are the
  fallback when call-reviewer has no row for the call.
"""
import json, os, unicodedata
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


def cr_result(r):
    """call-reviewer row -> a result string for a call Gino rebooked (Sheila, Dec 14), or None if it doesn't say.

    Showed only if the lead was on the call: the recording has 2+ speakers, or a guest joined the Zoom. A phone call
    alone after nobody joined the Zoom is a no-show. Other "showed" rows (the closer's form, no recording or Zoom data)
    are kept, with where they came from, so Sheila and Jay can check them from the scorecard's list.
    """
    if not r:
        return None
    o = (r.get("outcome") or "").lower()
    why = (r.get("why") or "").strip()
    if o == "showed":
        sp, zg = r.get("recording_speakers") or 0, r.get("zoom_guests") or 0
        if sp >= 2:
            return f"Showed (call-reviewer: {why or f'recording, {sp} speakers'})"
        if zg >= 1:
            return f"Showed (call-reviewer: {zg} guest{'s' if zg > 1 else ''} on the Zoom)"
        if r.get("held_from") == "phone":
            return "No-show (call-reviewer said showed from a phone call only; nobody joined the Zoom)"
        return f"Showed (call-reviewer: {r.get('held_from') or 'closer'}{': ' + why if why else ''})"
    if o == "no_show":
        return f"No-show (call-reviewer{': ' + why if why else ''})"
    if o.startswith("cancel") or o.startswith("resched"):
        return "Cancelled or rescheduled"
    return None
