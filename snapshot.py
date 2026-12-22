#!/usr/bin/env python3
"""Snapshot Hermes usage stats from state.db into data.json (read-only)."""
import os, sqlite3, json, pathlib, datetime, collections, sys

# Usage: python3 snapshot.py [edition_dir]   (default: example)
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "example").resolve()
# override with HERMES_STATE_DB=/path/to/state.db
DB = pathlib.Path(os.environ.get("HERMES_STATE_DB", pathlib.Path.home() / ".hermes/state.db"))
db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
c = db.cursor()
q = lambda s, a=(): c.execute(s, a).fetchone()[0] or 0

# ── totals ────────────────────────────────────────────────────────────────
tot = {
    "sessions":       q("select count(*) from sessions"),
    "messages":       q("select count(*) from messages"),
    "user_msgs":      q("select count(*) from messages where role='user'"),
    "asst_msgs":      q("select count(*) from messages where role='assistant'"),
    # one row per executed tool = one tool call (same denominator as the
    # per-tool ranking below, so the deck never contradicts itself)
    "tool_calls":     q("select count(*) from messages where role='tool'"),
    "tok_in":         q("select sum(input_tokens) from session_model_usage"),
    "tok_out":        q("select sum(output_tokens) from session_model_usage"),
    "cache_read":     q("select sum(cache_read_tokens) from session_model_usage"),
    "reasoning":      q("select sum(reasoning_tokens) from session_model_usage"),
    "api_calls":      q("select sum(api_call_count) from session_model_usage"),
    "models_distinct": q("select count(distinct model) from session_model_usage"),
    "active_days":    q("select count(distinct date(timestamp,'unixepoch','localtime')) from messages"),
    "night_msgs":     q("select count(*) from messages where cast(strftime('%H',timestamp,'unixepoch','localtime') as integer) between 0 and 5"),
    "days_span":      q("select julianday(max(date(timestamp,'unixepoch','localtime'))) - julianday(min(date(timestamp,'unixepoch','localtime'))) + 1 from messages"),
}
first, last = c.execute(
    "select min(timestamp), max(timestamp) from messages").fetchone()
tot["first_ts"] = datetime.datetime.fromtimestamp(first).isoformat()
tot["last_ts"] = datetime.datetime.fromtimestamp(last).isoformat()

# sessions longer than an hour (ignore corrupt ended_at rows)
rows = c.execute("""
    select min(timestamp) a, max(timestamp) b from messages group by session_id
""").fetchall()
dur = [(b - a) / 3600 for a, b in rows if 0 < (b - a) < 86400 * 6]
tot["sessions_1h"] = sum(1 for d in dur if d > 1)
tot["hours_total"] = round(sum(dur), 1)
tot["median_min"] = round(sorted(dur)[len(dur) // 2] * 60, 1)

# ── distributions ─────────────────────────────────────────────────────────
hourly = {str(h): 0 for h in range(24)}
for h, n in c.execute("""
    select cast(strftime('%H',timestamp,'unixepoch','localtime') as integer), count(*)
    from messages group by 1"""):
    hourly[str(h)] = n

daily = dict(c.execute("""
    select date(timestamp,'unixepoch','localtime'), count(*)
    from messages group by 1 order by 1"""))

monthly = {}
for mth, n, users in c.execute("""
    select strftime('%Y-%m',timestamp,'unixepoch','localtime') m, count(*),
           sum(role='user')
    from messages group by m order by m"""):
    monthly[mth] = {"msgs": n, "user": users}

tools = {k: v for k, v in c.execute("""
    select tool_name, count(*) from messages
    where role='tool' and tool_name is not null and tool_name!=''
    group by 1 order by 2 desc""")}

models = []
for m, s, tok in c.execute("""
    select model, count(distinct session_id) sess,
           sum(input_tokens + output_tokens + cache_read_tokens)
    from session_model_usage group by 1 order by sess desc limit 12"""):
    models.append({"m": m, "s": s, "tok": tok or 0})

sources = {k: v for k, v in c.execute("""
    select coalesce(source,'?'), count(*) from sessions group by 1 order by 2 desc""")}

# ── records ───────────────────────────────────────────────────────────────
peak_day, peak_n = max(daily.items(), key=lambda kv: kv[1])
top_days = sorted(daily.items(), key=lambda kv: -kv[1])[:5]

max_session = c.execute("""
    select session_id, count(*) n from messages group by 1 order by n desc limit 1""").fetchone()
max_reply = q("select max(length(content)) from messages where role='assistant'")

tools_peak_day = q("""
    select max(n) from (
      select date(timestamp,'unixepoch','localtime') d, count(*) n
      from messages where role='tool' group by d)""")
tools_peak_date = c.execute("""
    select d from (select date(timestamp,'unixepoch','localtime') d, count(*) n
      from messages where role='tool' group by d order by n desc limit 1)""").fetchone()[0]

models_per_session = q("""
    select max(n) from (select session_id, count(distinct model) n
    from session_model_usage group by 1)""")

# longest silence between two consecutive user messages
uts = [r[0] for r in c.execute(
    "select timestamp from messages where role='user' order by timestamp")]
gap = max((uts[i + 1] - uts[i], uts[i], uts[i + 1]) for i in range(len(uts) - 1))

# longest streak of consecutive active days
days = sorted(datetime.date.fromisoformat(d) for d in daily)
best, run, prev = 1, 1, days[0]
best_end = days[0]
for d in days[1:]:
    run = run + 1 if (d - prev).days == 1 else 1
    if run > best:
        best, best_end = run, d
    prev = d

# ── language habits (user messages only) ──────────────────────────────────
import re
txts = [r[0] for r in c.execute(
    "select content from messages where role='user' and content is not null")]
low = [t.lower() for t in txts]
cnt = lambda p: sum(1 for t in low if re.search(p, t))
habits = {
    "che":       sum(1 for t in low if re.match(r"^\s*che\b", t)),
    "hola":      sum(1 for t in low if re.match(r"^\s*hola\b", t)),
    "por_favor": cnt(r"por favor"),
    "jaja":      cnt(r"jaj"),
    "excelente": cnt(r"\bexcelente"),
    "dale":      cnt(r"\bdale\b"),
    "no_se":     cnt(r"\bno s[eé]\b"),
    "gracias":   cnt(r"\bgracias\b"),
    "one_word":  sum(1 for t in txts if len(t.split()) == 1),
    "under50":   sum(1 for t in txts if len(t) < 50),
    "chars":     sum(len(t) for t in txts),
    "no_anda":   cnt(r"\bno anda\b|se rompi|no funciona"),
    "median_len": sorted(len(t) for t in txts)[len(txts) // 2],
}

data = {
    "snapshot": datetime.datetime.now().isoformat(timespec="seconds"),
    "totals": tot,
    "hourly": hourly,
    "daily": daily,
    "monthly": monthly,
    "tools": tools,
    "models": models,
    "sources": sources,
    "records": {
        "peak_day": peak_day, "peak_day_msgs": peak_n,
        "top_days": top_days,
        "max_session_msgs": max_session[1],
        "max_reply_chars": max_reply,
        "tools_peak_day": tools_peak_date, "tools_peak_n": tools_peak_day,
        "models_per_session": models_per_session,
        "silence_hours": round(gap[0] / 3600, 1),
        "silence_from": datetime.datetime.fromtimestamp(gap[1]).date().isoformat(),
        "silence_to": datetime.datetime.fromtimestamp(gap[2]).date().isoformat(),
        "streak_days": best, "streak_end": best_end.isoformat(),
    },
    "habits": habits,
}
(ROOT / "data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print(json.dumps({k: data["totals"][k] for k in
                  ("sessions", "messages", "user_msgs", "tool_calls", "api_calls")}, indent=1))
print(json.dumps(data["records"], indent=1, ensure_ascii=False))
print(json.dumps(data["habits"], indent=1, ensure_ascii=False))
print("tools sum:", sum(tools.values()))
