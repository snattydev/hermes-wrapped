# Hermes state data reads for recap decks

Batch all reads first, in one pass, before writing anything. Adapt to schema:
run the table list / `.schema` before trusting any query below — column names
drift between Hermes versions.

## Core read (read-only, always)

```sh
sqlite3 "file:$HOME/.hermes/state.db?mode=ro" ".tables"
sqlite3 "file:$HOME/.hermes/state.db?mode=ro" ".schema sessions"
```

Useful aggregates (patterns — check the schema, then write your own):

- Totals by role: `SELECT role, COUNT(*) FROM messages GROUP BY role;`
- Tool-call ranking: `SELECT tool_name, COUNT(*) FROM messages WHERE
  tool_name IS NOT NULL GROUP BY tool_name ORDER BY 2 DESC LIMIT 10;`
- Hour-of-day histogram: group messages by local hour; the DB stores
  snowflake ms, so convert with `'unixepoch','localtime'` and name the
  timezone in the card.
- Per-month and per-day volume: one query each, for the activity chart and
  the longest-day card (top 3 days, not just the winner).
- Model usage: `session_model_usage` (one row per API call) — calls, tokens
  by kind (input, cache read, output, reasoning), distinct model count,
  sessions per model.
- Child sessions: sessions whose `parent_session_id` is set → subagent/child
  count. Parent chains distinguish delegation from normal sessions.
- Distinct active days vs span: daily histogram from the same base query.

## Outside the DB

- Crons: parse `~/.hermes/cron/jobs.json` with python json, split
  active vs paused. Paused is "not running", not a failure.
- Skills on disk: `find -L ~/.hermes/skills -name SKILL.md | wc -l` —
  `find` without `-L` does not descend the symlinked skill trees and
  undercounts badly. Name the counting method in the footer.
- Longest session / first session: timestamps may be snowflake ms in the id
  itself; decode if `created_at` is missing.

## Consistency rule

A figure shown in two places (a list AND a footer, two cards) must be
generated from `data.json` in both places. Write each query's output into
data.json exactly once and template it; never compute the same number twice
in build.py, and never paste a query result as a literal in card copy.
