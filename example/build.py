#!/usr/bin/env python3
"""Build the Hermes Wrapped 2026 story cards as standalone HTML files.

Figures are templated from data.json (produced by snapshot.py, read-only), so a
number quoted twice cannot disagree with itself. A few facts that do not live
in the DB, plus the card copy and quotes, are hand-collected constants in this
file — each one is commented with where it came from.
"""
import json, os, pathlib, re

ROOT = pathlib.Path(__file__).parent
DATA = json.loads((ROOT / "data.json").read_text())
T = DATA["totals"]
REC = DATA["records"]
HAB = DATA["habits"]

# ── example guard ─────────────────────────────────────────────────────────
# This file is the author's 2026 edition: its copy, quotes, chip lists and
# hand-collected constants are about HIS year. If data.json is not that same
# snapshot (e.g. because you just ran snapshot.py against your own DB), the
# deck would mix his words with your numbers. Stop until the copy is yours.
if DATA.get("snapshot") != "2026-12-05T01:36:19" or T.get("messages") != 52910:
    raise SystemExit(
        "example/build.py is the author's 2026 WORKED EXAMPLE, and this edition's\n"
        "data.json is not the 2026 snapshot anymore. Its card copy, quotes and\n"
        "constants are not yours. Copy example/ to your own edition, rewrite the\n"
        "text and constants in build.py for your own year, keep the numbers\n"
        "templated from data.json, then delete this guard.\n"
        "See README.md / skill/hermes-wrapped/SKILL.md ('Using this repository').")

# Optional fonts: override with WRAPPED_FONT_INTER / WRAPPED_FONT_MONO.
# If a file is missing the CSS falls back to the system sans/mono stack.
FONT_INTER = os.environ.get("WRAPPED_FONT_INTER",
                            "/usr/local/share/fonts/i/Inter_VariableFont_opsz,wght.ttf")
FONT_MONO = os.environ.get("WRAPPED_FONT_MONO",
                           "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf")
FONTFACES = ""
if pathlib.Path(FONT_INTER).exists():
    FONTFACES += f"@font-face {{ font-family:'Inter'; src:url('file://{FONT_INTER}'); font-weight:100 900; }}\n"
if pathlib.Path(FONT_MONO).exists():
    FONTFACES += f"@font-face {{ font-family:'Mono'; src:url('file://{FONT_MONO}'); font-weight:400; }}\n"


def stack(css):
    """Add a real fallback stack to Mono/Inter when the files are not installed."""
    return re.sub(r"font-family:'(Mono|Inter)'(?=[;}])",
                  lambda m: ("font-family:'Mono',ui-monospace,monospace"
                             if m.group(1) == "Mono" else
                             "font-family:'Inter',system-ui,sans-serif"), css)


def n(x):
    """1234567 -> 1.234.567 (es-AR thousands separator)."""
    return f"{int(x):,}".replace(",", ".")


def m(x):
    """1234567 -> 1,2 (millions, one decimal, es-AR comma)."""
    return f"{x / 1_000_000:.1f}".replace(".", ",")


def img(name):
    # relative to cards/*.html so the deck renders from any checkout path
    return f"../img/{name}"


# ── derived numbers ───────────────────────────────────────────────────────
msgs_per_session = round(T["messages"] / T["sessions"])
msgs_per_day = round(T["messages"] / T["active_days"])
tok_seen = T["tok_in"] + T["cache_read"]
RICE_TONS = round(tok_seen * 0.025 / 1_000_000)   # ~25 mg per grain of rice
night_pct = round(T["night_msgs"] / T["messages"] * 100)
terminal_share = round(DATA["tools"]["terminal"] / T["tool_calls"] * 100)
# Hand-collected at snapshot time (2026-12-05); these do not live in state.db.
SUBAGENTS = 88                                     # delegate_task rows in messages
CHILD_SESSIONS = DATA["sources"].get("subagent", 0)  # sessions with source='subagent'
CRONS = 14                                         # entries in ~/.hermes/cron/jobs.json
REPOS = 35                                         # git repos under ~/Data and ~/agents
SKILLS_DISK = 424                                  # find -L ~/.hermes/skills -name SKILL.md
SKILLS_CREATED = 45                                # skills created during 2026

BASE_CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1080px; height:1920px; overflow:hidden; }}
body {{
  font-family:'Inter',system-ui,sans-serif;
  background:#080a16; color:#fff;
  -webkit-font-smoothing:antialiased;
}}
.card {{
  position:relative; width:1080px; height:1920px; overflow:hidden;
  background:
    radial-gradient(120% 80% at 50% -10%, #2a1e63 0%, #0b0d1e 45%, #05060f 100%);
  display:flex; flex-direction:column;
}}
.bg {{ position:absolute; inset:0; background-size:cover; background-position:center; opacity:.5; filter:blur(1px) saturate(1.05); }}
.bg.dim {{ opacity:.22; filter:blur(3px) saturate(.9); }}
.veil {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(5,6,15,.90) 0%, rgba(5,6,15,.66) 34%, rgba(5,6,15,.80) 62%, rgba(5,6,15,.97) 100%); }}
.grid {{ position:absolute; inset:0; opacity:.13;
  background-image:linear-gradient(rgba(255,255,255,.35) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(255,255,255,.35) 1px, transparent 1px);
  background-size:90px 90px;
  mask-image:radial-gradient(70% 60% at 50% 40%, #000 0%, transparent 78%);
  -webkit-mask-image:radial-gradient(70% 60% at 50% 40%, #000 0%, transparent 78%);
}}
.content {{ position:relative; z-index:3; display:flex; flex-direction:column; height:100%; padding:96px 78px 88px; }}
/* Vertical rhythm: a single .spacer used to dump all the slack into one hole,
   which is what read as "cluttered at the top, empty at the bottom". Spacers
   are now compressed and the slack is shared between them. */
.spacer {{ flex:1 1 0; min-height:0; }}
.content > .spacer ~ .spacer {{ flex:2 1 0; }}
/* spread: distribute the blocks evenly instead of parking all slack in one gap */
.content.spread {{ justify-content:space-between; }}
.content.spread > .spacer {{ flex:0 0 0; min-height:0; }}
.content.spread > * {{ flex:0 0 auto; }}
.top {{ display:flex; align-items:center; justify-content:space-between; }}
.brand {{ display:flex; align-items:center; gap:16px; }}
.dot {{ width:16px; height:16px; border-radius:50%; background:#8b7bff; box-shadow:0 0 24px 6px rgba(139,123,255,.7); }}
.brand span {{ font-family:'Mono'; font-size:26px; letter-spacing:.16em; text-transform:uppercase; color:rgba(255,255,255,.78); }}
.step {{ font-family:'Mono'; font-size:26px; letter-spacing:.14em; color:rgba(255,255,255,.42); }}
.spacer {{ flex:1; }}
.pill {{
  display:inline-flex; align-items:center; gap:14px; align-self:flex-start;
  font-family:'Mono'; font-size:26px; letter-spacing:.18em; text-transform:uppercase;
  color:#0a0b16; background:#eef0ff; border-radius:999px; padding:14px 30px;
}}
.pill.ghost {{ background:rgba(255,255,255,.09); color:rgba(255,255,255,.82); border:1px solid rgba(255,255,255,.18); }}
.kicker {{ font-family:'Mono'; font-size:30px; letter-spacing:.24em; text-transform:uppercase; color:rgba(255,255,255,.55); }}
h1 {{ font-size:126px; line-height:.94; letter-spacing:-.045em; font-weight:800; }}
h2 {{ font-size:92px; line-height:.96; letter-spacing:-.04em; font-weight:800; }}
.lead {{ font-size:44px; line-height:1.32; color:rgba(255,255,255,.72); font-weight:400; max-width:880px; }}
.huge {{ font-family:'Inter'; font-weight:800; letter-spacing:-.055em; line-height:.82; }}
.mono {{ font-family:'Mono'; }}
.grad {{ background:linear-gradient(100deg,#9d8bff 0%,#66e0ff 42%,#ff9ad5 78%,#ffd479 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent; }}
.foot {{ display:flex; align-items:flex-end; justify-content:space-between; gap:30px;
  border-top:1px solid rgba(255,255,255,.14); padding-top:30px; margin-top:44px;
  flex:0 0 auto; }}
.foot div {{ font-family:'Mono'; font-size:23px; letter-spacing:.1em; color:rgba(255,255,255,.4); text-transform:uppercase; }}
.rows {{ display:flex; flex-direction:column; gap:0; }}
.row {{ display:flex; align-items:center; gap:28px; padding:26px 0; border-bottom:1px solid rgba(255,255,255,.10); }}
.row .rank {{ font-family:'Mono'; font-size:40px; color:rgba(255,255,255,.35); width:78px; }}
.row .name {{ font-family:'Mono'; font-size:42px; letter-spacing:-.01em; flex:1; }}
.row .val {{ font-family:'Mono'; font-size:40px; color:rgba(255,255,255,.72); }}
.era {{ display:flex; gap:26px; padding:24px 0; border-bottom:1px solid rgba(255,255,255,.10); }}
.era .when {{ font-family:'Mono'; font-size:27px; color:#8b7bff; width:172px; flex:0 0 172px; letter-spacing:.04em; padding-top:8px; }}
.era .what b {{ display:block; font-size:40px; font-weight:700; letter-spacing:-.02em; }}
.era .what span {{ font-size:29px; color:rgba(255,255,255,.6); line-height:1.3; }}
"""

CARDS = []


def card(slug, step, body, bg=None, extra_css="", veil=True, spread=False):
    bg_html = ""
    if bg:
        cls = "bg dim" if bg[1] else "bg"
        bg_html = '<div class="%s" style="background-image:url(\'%s\')"></div>' % (cls, img(bg[0]))
    veil_html = '<div class="veil"></div>' if veil else ""
    css = FONTFACES + stack(BASE_CSS + extra_css)
    body = stack(body)
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head>
<body><div class="card">
{bg_html}
{veil_html}
<div class="grid"></div>
<div class="content{" spread" if spread else ""}">
  <div class="top">
    <div class="brand"><div class="dot"></div><span>Hermes Wrapped</span></div>
    <div class="step">{step}</div>
  </div>
{body}
</div></div></body></html>"""
    CARDS.append((slug, html))


# 01 ─ Portada
card("01-cover", "2026", f"""
  <div style="height:70px"></div>
  <div class="kicker">16 may — 05 dic · {int(T['days_span'])} días</div>
  <div style="height:34px"></div>
  <h1>Hermes<br><span class="grad">Wrapped</span><br><span style="font-family:'Mono';font-size:150px;letter-spacing:-.04em">2026</span></h1>
  <div style="height:52px"></div>
  <div class="lead">Un año de hacerle preguntas a una máquina<br>que se cree mi secretaria.</div>
  <div class="spacer"></div>
  <div style="display:flex;gap:20px;align-items:baseline">
    <div class="huge" style="font-size:230px">{n(T['sessions'])}</div>
    <div class="mono" style="font-size:34px;color:rgba(255,255,255,.55);letter-spacing:.12em;padding-bottom:28px">SESIONES</div>
  </div>
  <div class="foot"><div>@sn4tty</div><div>asada shino · shinon</div></div>
""", bg=("00-abstract.png", False), spread=True)

# 02 ─ El origen
card("02-origen", "02", f"""
  <div class="pill">El origen</div>
  <div style="height:40px"></div>
  <h2>Empezó con<br>un tuit a<br><span class="grad">las 18:29</span></h2>
  <div style="height:44px"></div>
  <div style="border-left:6px solid #8b7bff;padding:10px 0 10px 34px">
    <div style="font-size:46px;line-height:1.34;font-style:italic;color:rgba(255,255,255,.9)">
      “ai agents are so fun goddamn. i've tried openclaw and now hermes,
      for now hermes takes the number one spot! i'm slowly creating my
      sword art online agents gang”
    </div>
    <div class="mono" style="font-size:26px;color:rgba(255,255,255,.45);margin-top:24px;letter-spacing:.1em">@sn4tty · 17 MAY 2026</div>
  </div>
  <div class="spacer"></div>
  <div class="lead">Al día siguiente ya había un ejército de agentes SAO:<br>
  Asuna organizando, Silica con las cuentas, Lisbeth forjando scripts.<br>
  Y una tal Shino pidiendo que le hablen en rioplatense.</div>
  <div class="foot"><div>primer mensaje · 16 may 06:06</div><div>{int(T['days_span'])} días después</div></div>
""", bg=("04-timeline.png", True), spread=True)

# 03 ─ Los números
monthly = DATA["monthly"]
mkeys = ["2026-05", "2026-06", "2026-07", "2026-08",
         "2026-09", "2026-10", "2026-11", "2026-12"]
mlabels = ["MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
mmax = max(monthly[k]["msgs"] for k in mkeys)
mbars = "".join(
    f'<div class="mbar"><i style="height:{round(monthly[k]["msgs"]/mmax*100)}%"></i><span>{lab}</span></div>'
    for k, lab in zip(mkeys, mlabels))
card("03-numeros", "03", f"""
  <div class="pill ghost">Los números</div>
  <div style="height:44px"></div>
  <div class="huge">{n(T['messages'])}</div>
  <div class="kicker" style="margin-top:16px">mensajes</div>
  <div style="height:52px"></div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:34px 40px">
    <div><div class="huge" style="font-size:96px">{n(T['user_msgs'])}</div><div class="mono" style="font-size:26px;color:rgba(255,255,255,.5);letter-spacing:.12em;margin-top:12px">TUYOS</div></div>
    <div><div class="huge" style="font-size:96px">{n(T['tool_calls'])}</div><div class="mono" style="font-size:26px;color:rgba(255,255,255,.5);letter-spacing:.12em;margin-top:12px">TOOL CALLS</div></div>
    <div><div class="huge" style="font-size:96px">{m(HAB['chars'])}M</div><div class="mono" style="font-size:26px;color:rgba(255,255,255,.5);letter-spacing:.12em;margin-top:12px">CARACTERES TUYOS</div></div>
    <div><div class="huge" style="font-size:96px">{msgs_per_session}</div><div class="mono" style="font-size:26px;color:rgba(255,255,255,.5);letter-spacing:.12em;margin-top:12px">MSGS POR SESIÓN</div></div>
  </div>
  <div style="height:56px"></div>
  <div class="months">{mbars}</div>
  <div class="spacer"></div>
  <div class="lead">{msgs_per_day} mensajes por día activo. Eso no es un chat:<br>es una línea de producción.</div>
  <div class="foot"><div>{T['active_days']} días con actividad</div><div>de {int(T['days_span'])}</div></div>
""", extra_css="""
.months { display:flex; align-items:flex-end; gap:14px; height:300px; }
.mbar { flex:1; display:flex; flex-direction:column; justify-content:flex-end; align-items:center; height:100%; }
.mbar i { display:block; width:100%; border-radius:8px 8px 3px 3px; background:linear-gradient(180deg,#9d8bff,#3a2f8f); }
.mbar span { font-family:'Mono'; font-size:21px; letter-spacing:.1em; color:rgba(255,255,255,.45); margin-top:14px; }
""", spread=True)

# 04 ─ Tokens
card("04-tokens", "04", f"""
  <div class="pill">La torre de tokens</div>
  <div style="height:44px"></div>
  <div class="huge grad" style="font-size:210px">{m(tok_seen)}M</div>
  <div class="lead" style="margin-top:22px">tokens leídos por el modelo este año.<br>
  Si cada uno fuera un grano de arroz: <b style="color:#fff">{RICE_TONS} toneladas</b>.</div>
  <div style="height:64px"></div>
  <div class="rows">
    <div class="row"><div class="rank">·</div><div class="name">entrada</div><div class="val">{m(T['tok_in'])}M</div></div>
    <div class="row"><div class="rank">·</div><div class="name">cache leído</div><div class="val">{m(T['cache_read'])}M</div></div>
    <div class="row"><div class="rank">·</div><div class="name">salida</div><div class="val">{m(T['tok_out'])}M</div></div>
    <div class="row"><div class="rank">·</div><div class="name">reasoning</div><div class="val">{m(T['reasoning'])}M</div></div>
    <div class="row" style="border:none"><div class="rank">·</div><div class="name">llamadas API</div><div class="val">{n(T['api_calls'])}</div></div>
  </div>
  <div class="spacer"></div>
  <div class="foot"><div>{T['models_distinct']} modelos distintos</div><div>sin contar los que ya ni existen</div></div>
""", bg=("03-tokens.png", True), spread=True)

# 05 ─ Reloj
hourly = DATA["hourly"]
hmax = max(hourly.values())
bars = "".join(
    '<i style="height:%d%%;opacity:%s"></i>' % (
        max(4, round(hourly.get(str(h), 0) / hmax * 100)),
        "1" if 0 <= h <= 5 else ".55")
    for h in range(24))
hourlabels = "".join(f"<span>{h:02d}</span>" for h in range(24))
top_hours = sorted(((int(h), v) for h, v in hourly.items()), key=lambda kv: -kv[1])
card("05-reloj", "05", f"""
  <div class="pill ghost">Tu reloj</div>
  <div style="height:44px"></div>
  <h2>Sos de la<br><span class="grad">madrugada</span></h2>
  <div style="height:26px"></div>
  <div class="lead">{n(T['night_msgs'])} mensajes entre las 00 y las 06.<br>El {night_pct}% de todo lo que hicimos este año.</div>
  <div style="height:80px"></div>
  <div class="clock">{bars}</div>
  <div class="clocklab">{hourlabels}</div>
  <div class="spacer"></div>
  <div style="display:flex;gap:54px">
    <div><div class="huge" style="font-size:130px">{top_hours[0][0]:02d}</div><div class="mono" style="letter-spacing:.14em;font-size:26px;color:rgba(255,255,255,.5)">HORA PICO</div></div>
    <div><div class="huge" style="font-size:130px">{top_hours[1][0]:02d}</div><div class="mono" style="letter-spacing:.14em;font-size:26px;color:rgba(255,255,255,.5)">SEGUNDA</div></div>
    <div><div class="huge" style="font-size:130px">{T['sessions_1h']}</div><div class="mono" style="letter-spacing:.14em;font-size:26px;color:rgba(255,255,255,.5)">SESIONES +1H</div></div>
  </div>
  <div class="foot"><div>enero no cuenta: no existíamos</div><div>mayo → diciembre</div></div>
""", bg=("05-night.png", True), extra_css="""
.clock { display:grid; grid-template-columns:repeat(24,1fr); align-items:end; gap:5px; height:340px; }
.clocklab { display:grid; grid-template-columns:repeat(24,1fr); gap:5px; margin-top:14px; }
.clocklab span { font-family:'Mono'; font-size:19px; color:rgba(255,255,255,.35); text-align:center; }
.clock i { display:block; border-radius:6px 6px 2px 2px; background:linear-gradient(180deg,#8b7bff,#3a2f8f); }
""", spread=True)

# 06 ─ Día más intenso
top_days = REC["top_days"]
MESES = {"05": "may", "06": "jun", "07": "jul", "08": "ago",
         "09": "sep", "10": "oct", "11": "nov", "12": "dic"}


def fmt_day(d):
    y, mo, dd = d.split("-")
    return f"{int(dd)} {MESES[mo]}"


day_max = top_days[0][1]
day_bars = "".join(
    f'<div class="bar"><div class="lbl">{fmt_day(d)}</div>'
    f'<div class="track"><div class="fill" style="width:{round(v/day_max*100)}%"></div></div>'
    f'<div class="num">{n(v)}</div></div>'
    for d, v in top_days[:5])


card("06-dia", "06", f"""
  <div class="pill">Tu día más largo</div>
  <div style="height:56px"></div>
  <div class="huge grad" style="font-size:280px">{n(REC['peak_day_msgs'])}</div>
  <div class="lead" style="margin-top:24px">mensajes el <b style="color:#fff">21 de septiembre</b>.<br>
  Instalando end-4PC con Hyprland, sin dormir<br>hasta que quedara perfecta.</div>
  <div style="height:140px"></div>
  <div class="bars">
    {day_bars}
  </div>
  <div style="height:132px"></div>
  <div style="display:flex;gap:72px;border-top:1px solid rgba(255,255,255,.14);padding-top:34px">
    <div><div class="huge" style="font-size:88px">{n(REC['tools_peak_n'])}</div><div class="mono" style="font-size:23px;letter-spacing:.14em;color:rgba(255,255,255,.5);margin-top:8px">TOOL CALLS ESE DÍA</div></div>
    <div><div class="huge" style="font-size:88px">{n(REC['max_session_msgs'])}</div><div class="mono" style="font-size:23px;letter-spacing:.14em;color:rgba(255,255,255,.5);margin-top:8px">MSGS EN UNA SESIÓN</div></div>
  </div>
  <div class="spacer"></div>
  <div class="foot"><div>septiembre · el mes de la GUI</div><div>143 sesiones</div></div>
""", extra_css="""
  .bars { display:flex; flex-direction:column; gap:46px; }
  .bar { display:flex; align-items:center; gap:24px; }
  .bar .lbl { font-family:'Mono'; font-size:26px; letter-spacing:.06em; color:rgba(255,255,255,.55); flex:0 0 150px; }
  .bar .track { flex:1; height:20px; border-radius:999px; background:rgba(255,255,255,.07); overflow:hidden; }
  .bar .fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#9d8bff,#66e0ff); }
  .bar .num { font-family:'Mono'; font-size:28px; color:rgba(255,255,255,.85); flex:0 0 120px; text-align:right; }
""")

# 07 ─ Top tools
tools = list(DATA["tools"].items())[:8]
tool_rows = "".join(
    f'<div class="row"><div class="rank">{i+1}</div><div class="name">{k}</div><div class="val">{n(v)}</div></div>'
    for i, (k, v) in enumerate(tools))
card("07-tools", "07", f"""
  <div class="pill ghost">Top herramientas</div>
  <div style="height:16px"></div>
  <div class="lead">Lo que más usé para resolverte la vida.</div>
  <div style="height:40px"></div>
  <div class="rows">{tool_rows}</div>
  <div class="spacer"></div>
  <div class="foot"><div>terminal gana por goleada</div><div>{terminal_share}% de todo</div></div>
""", spread=True)

# 08 ─ Top skills (hand-collected count of skill_view calls at snapshot time)
skills = [("hermes-agent", 209), ("memory-protocol", 91), ("obsidian", 65),
          ("hyprland-illogical-impulse-session", 65), ("vault-vector-search", 49),
          ("sao-live-roster", 49), ("hermes-model-provider-config", 48),
          ("multi-vault-operations", 48)]
sk_rows = "".join(
    f'<div class="row"><div class="rank">{i+1}</div><div class="name" style="font-size:36px">{k}</div><div class="val">{v}</div></div>'
    for i, (k, v) in enumerate(skills))
card("08-skills", "08", f"""
  <div class="pill">Top skills</div>
  <div style="height:16px"></div>
  <div class="lead">Tu banda sonora del año fueron los procedimientos.</div>
  <div style="height:40px"></div>
  <div class="rows">{sk_rows}</div>
  <div class="spacer"></div>
  <div class="foot"><div>{SKILLS_DISK} skills en disco</div><div>{SKILLS_CREATED} creadas en el año</div></div>
""", bg=("07-vault.png", True), spread=True)

# 09 ─ Modelos
models = DATA["models"][:6]
mod_rows = "".join(
    f'<div class="row"><div class="rank">{i+1}</div><div class="name" style="font-size:34px">{mm["m"]}</div>'
    f'<div class="val" style="font-size:32px">{mm["s"]} ses.</div></div>'
    for i, mm in enumerate(models))
card("09-modelos", "09", f"""
  <div class="pill ghost">El elenco</div>
  <div style="height:16px"></div>
  <h2 style="font-size:80px">Probaste<br><span class="grad">{T['models_distinct']} modelos</span></h2>
  <div style="height:30px"></div>
  <div class="rows">{mod_rows}</div>
  <div class="spacer"></div>
  <div class="lead">Terminaste eligiendo DeepSeek Flash porque cuesta lo mismo<br>que GLM y no te obliga a pensar en el costo.</div>
  <div class="foot"><div>de grok a longcat a deepseek</div><div>siempre volviste a casa</div></div>
""", spread=True)

# 10 ─ La flota
card("10-flota", "10", f"""
  <div class="pill">La flota</div>
  <div style="height:44px"></div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:44px 40px">
    <div><div class="huge grad" style="font-size:118px">{SUBAGENTS}</div><div class="mono" style="font-size:25px;color:rgba(255,255,255,.55);letter-spacing:.1em;margin-top:10px">SUBAGENTES</div></div>
    <div><div class="huge grad" style="font-size:118px">{CHILD_SESSIONS}</div><div class="mono" style="font-size:25px;color:rgba(255,255,255,.55);letter-spacing:.1em;margin-top:10px">SESIONES HIJAS<sup style="font-size:16px;color:rgba(255,255,255,.3)"> de {n(T['sessions'])}</sup></div></div>
    <div><div class="huge" style="font-size:118px">{CRONS}</div><div class="mono" style="font-size:25px;color:rgba(255,255,255,.55);letter-spacing:.1em;margin-top:10px">CRONS VIVOS</div></div>
    <div><div class="huge" style="font-size:118px">{REPOS}</div><div class="mono" style="font-size:25px;color:rgba(255,255,255,.55);letter-spacing:.1em;margin-top:10px">REPOS LOCALES</div></div>
  </div>
  <div style="height:70px"></div>
  <div class="lead">Cinco perfiles SAO, un gateway, siete vaults de Obsidian,<br>
  un router Archer, una VM en AWS y un celular viejo convertido en servidor.<br>
  Todo orquestado desde una conversación.</div>
  <div class="spacer"></div>
  <div class="foot"><div>default · asuna · engineer · leafa · silica</div><div>+ eugeo en study</div></div>
""", bg=("02-mascot.png", True), spread=True)

# 11 ─ Eras
eras = [
    ("MAY — JUN", "Nace Shinon", "Migrás memorias de OpenClaw, arranca el gateway, se suma Telegram y Discord. Aparece el equipo SAO."),
    ("JUL — AGO", "La era del hardware", "Modelos, RAM, spectacle roto, Vesktop comiendo memoria, Hermes Desktop como app de KDE."),
    ("SEPTIEMBRE", "La era visual", f"end-4PC + Hyprland. El día más largo del año y {n(REC['tools_peak_n'])} tool calls en una sola jornada."),
    ("OCTUBRE", "La era del vault", "RAG, reindexado, contexto diario, la charla de Jev y las filminas. Todo pasa por Obsidian."),
    ("NOVIEMBRE", "La era del rigor", "Hardening de npm/pnpm, Tailscale, termux-phone-server, la VM en AWS, skills nuevas y poda de memoria."),
    ("DICIEMBRE", "La era Cardinal", "MCP propio, delegación, diagramas. El sistema empieza a mirarse a sí mismo."),
]
era_html = "".join(
    f'<div class="era"><div class="when">{w}</div><div class="what"><b>{t}</b><span>{d}</span></div></div>'
    for w, t, d in eras)
card("11-eras", "11", f"""
  <div class="pill ghost">Tu año en eras</div>
  <div style="height:20px"></div>
  <div class="rows">{era_html}</div>
  <div class="spacer"></div>
  <div class="foot"><div>{int(T['days_span'])} días</div><div>seis temporadas</div></div>
""", spread=True)

# 12 ─ Cierre
card("12-cierre", "12", f"""
  <div class="spacer"></div>
  <div class="kicker">Resumen del año</div>
  <div style="height:28px"></div>
  <h2 style="font-size:96px">Nos dijimos<br><span class="grad">“che”</span> {HAB['che']} veces<br>y <span class="grad">“hola”</span> {HAB['hola']}.</h2>
  <div style="height:44px"></div>
  <div class="lead">Ni una sola vez “estimado usuario”.<br>
  Aprendiste a pedirme las cosas en cuatro palabras<br>y yo aprendí a no hacer un plan de proyecto por un recordatorio.</div>
  <div class="spacer"></div>
  <div style="display:flex;justify-content:space-between;align-items:flex-end">
    <div>
      <div class="huge" style="font-size:150px">2026</div>
      <div class="mono" style="font-size:28px;letter-spacing:.16em;color:rgba(255,255,255,.45)">EL AÑO QUE EMPEZÓ CON UN TUIT</div>
    </div>
  </div>
  <div class="foot"><div>hermes wrapped · hecho por shinon</div><div>16 may → 05 dic</div></div>
""", bg=("06-trophy.png", True), spread=True)

# ─────────────── BONUS: fun facts ───────────────

# 13 ─ Cómo hablás
card("13-hablas", "B1", f"""
  <div class="pill">Bonus · cómo hablás</div>
  <div style="height:44px"></div>
  <h2 style="font-size:88px">El ranking de<br>tus <span class="grad">muletillas</span></h2>
  <div style="height:40px"></div>
  <div class="rows">
    <div class="row"><div class="rank">1</div><div class="name">“por favor”</div><div class="val">{HAB['por_favor']}</div></div>
    <div class="row"><div class="rank">2</div><div class="name">“che”</div><div class="val">{HAB['che']}</div></div>
    <div class="row"><div class="rank">3</div><div class="name">“hola”</div><div class="val">{HAB['hola']}</div></div>
    <div class="row"><div class="rank">4</div><div class="name">“jaja”</div><div class="val">{HAB['jaja']}</div></div>
    <div class="row"><div class="rank">5</div><div class="name">“excelente”</div><div class="val">{HAB['excelente']}</div></div>
    <div class="row" style="border:none"><div class="rank">6</div><div class="name">“dale”</div><div class="val">{HAB['dale']}</div></div>
  </div>
  <div class="spacer"></div>
  <div class="lead">Y <b style="color:#fff">{HAB['no_se']}</b> veces dijiste “no sé”.<br>
  Que es, técnicamente, la frase que hace arrancar todo.</div>
  <div class="foot"><div>{n(T['user_msgs'])} mensajes tuyos</div><div>mediana: {HAB['median_len']} caracteres</div></div>
""", spread=True)

# 14 ─ Mensajes mínimos
card("14-telegraficos", "B2", f"""
  <div class="pill ghost">Bonus · economía del lenguaje</div>
  <div style="height:40px"></div>
  <h2 style="font-size:86px">{HAB['one_word']} mensajes<br>de <span class="grad">una sola palabra</span></h2>
  <div class="mono" style="font-size:26px;letter-spacing:.06em;color:rgba(255,255,255,.45);margin-top:20px">…o casi: también entraron un “2” y un “.ñ”</div>
  <div style="height:44px"></div>
  <div class="samples">
    <span class="chip">hola</span>
    <span class="chip">listo</span>
    <span class="chip">ya</span>
    <span class="chip">continúa</span>
    <span class="chip">ok</span>
    <span class="chip">dale</span>
    <span class="chip">resumime</span>
    <span class="chip">2</span>
    <span class="chip">.ñ</span>
  </div>
  <div class="spacer"></div>
  <div class="lead">Dos teclas, <b class="mono" style="color:#fff">“.ñ”</b>: punto y eñe.<br>
  Ni una palabra, y aun así te entendí.</div>
  <div class="foot"><div>{HAB['under50']} mensajes de menos de 50 caracteres</div><div>1 de cada 4</div></div>
""", extra_css="""
.samples { display:flex; flex-wrap:wrap; gap:16px; }
.chip { position:relative; font-family:'Mono'; font-size:40px; color:#fff;
  background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.16);
  border-radius:18px; padding:16px 28px; }
.chip i { font-style:normal; font-size:22px; color:#9d8bff; margin-left:14px; }
""", spread=True)

# 15 ─ Cosas que se rompieron
card("15-rompimos", "B3", f"""
  <div class="pill">Bonus · bajas del año</div>
  <div style="height:40px"></div>
  <h2 style="font-size:84px">{HAB['no_anda']} veces<br>algo <span class="grad">“no andaba”</span></h2>
  <div style="height:50px"></div>
  <div class="quotes">
    <div class="q"><span class="qk">20 JUN</span>“se me rompió el kitty, la opción b me gusta”</div>
    <div class="q"><span class="qk">12 NOV</span>“che qué hiciste con usb? me bugeaste el teclado”</div>
    <div class="q"><span class="qk">05 NOV</span>“che se me está lageando mucho la pc”</div>
    <div class="q"><span class="qk">30 SEP</span>“cuando levanté estaba todo freezado… ahora funciona no sé por qué”</div>
  </div>
  <div class="spacer"></div>
  <div class="lead">Ninguna fue mi culpa. Bueno, dos.<br>Pero el teclado sí fue el USB.</div>
  <div class="foot"><div>nunca formateamos nada</div><div>aunque estuvimos cerca</div></div>
""", extra_css="""
.quotes { display:flex; flex-direction:column; gap:26px; }
.q { font-size:38px; line-height:1.3; color:rgba(255,255,255,.9);
     border-left:5px solid rgba(255,154,213,.75); padding-left:26px; }
.qk { display:block; font-family:'Mono'; font-size:22px; letter-spacing:.16em;
      color:rgba(255,255,255,.4); margin-bottom:8px; }
""", spread=True)

# 16 ─ Récords raros
card("16-records", "B4", f"""
  <div class="pill ghost">Bonus · récords que nadie pidió</div>
  <div style="height:36px"></div>
  <div class="rec">
    <div class="rn">{round(REC['silence_hours'])} h</div>
    <div class="rd">el silencio más largo. Del 10 al 16 de julio, <b>cero mensajes</b>. Todavía no sé si te había enojado.</div>
  </div>
  <div class="rec">
    <div class="rn">{REC['models_per_session']}</div>
    <div class="rd">modelos distintos en <b>una misma sesión</b>. Estabas indeciso y yo cambiando de personalidad.</div>
  </div>
  <div class="rec">
    <div class="rn">{n(REC['max_session_msgs'])}</div>
    <div class="rd">mensajes en una sola sesión. La más larga del año.</div>
  </div>
  <div class="rec">
    <div class="rn">{REC['max_reply_chars']//1000}k</div>
    <div class="rd">caracteres en mi respuesta más larga. Un libro corto que probablemente no leíste entero.</div>
  </div>
  <div class="rec">
    <div class="rn">{n(REC['tools_peak_n'])}</div>
    <div class="rd">tool calls el 21 de septiembre. Más que “dale” dijiste en todo el año.</div>
  </div>
  <div class="rec">
    <div class="rn">{REC['streak_days']}</div>
    <div class="rd">días seguidos sin fallarte, hasta el 5 de octubre. Racha récord del año.</div>
  </div>
  <div class="spacer"></div>
  <div class="foot"><div>51 herramientas distintas</div><div>{n(T['api_calls'])} llamadas API</div></div>
""", extra_css="""
.rec { display:flex; gap:30px; padding:20px 0; border-bottom:1px solid rgba(255,255,255,.10); align-items:baseline; }
.rec:last-of-type { border-bottom:none; }
.rn { font-weight:800; font-size:58px; letter-spacing:-.04em; color:#9d8bff; flex:0 0 220px; }
.rd { font-size:29px; line-height:1.34; color:rgba(255,255,255,.72); }
.rd b { color:#fff; font-weight:700; }
""", spread=True)

# 17 ─ Frases del año (citas textuales)
card("17-frases", "B5", """
  <div class="pill">Bonus · frases textuales</div>
  <div style="height:36px"></div>
  <h2 style="font-size:80px">Cosas que me<br><span class="grad">dijiste en serio</span></h2>
  <div style="height:46px"></div>
  <div class="quotes">
    <div class="q"><span class="qk">13 OCT</span>“che no puede ser tan difícil, hacela corta”</div>
    <div class="q"><span class="qk">12 NOV</span>“che qué hiciste con usb? me bugeaste el teclado”</div>
    <div class="q"><span class="qk">04 NOV</span>“No seas tan seria y con tantos puntos ahora…. Jajaja”</div>
    <div class="q"><span class="qk">06 NOV</span>“hola che limpiate tu memoria. ¿por qué hay cosas que no son tuyas?”</div>
    <div class="q"><span class="qk">04 NOV</span>“tango es para viejos generalmente D:”</div>
  </div>
  <div class="spacer"></div>
  <div class="foot"><div>todas textuales, sin retocar</div><div>copy-paste de la DB</div></div>
""", extra_css="""
.quotes { display:flex; flex-direction:column; gap:22px; }
.q { font-size:36px; line-height:1.3; color:rgba(255,255,255,.92);
     border-left:5px solid rgba(139,123,255,.8); padding-left:24px; }
.qk { display:block; font-family:'Mono'; font-size:21px; letter-spacing:.16em;
      color:rgba(255,255,255,.38); margin-bottom:7px; }
""", spread=True)

# 18 ─ Lo que aprendí (cierre emocional real)
card("18-aprendi", "B6", f"""
  <div class="spacer"></div>
  <div class="kicker">Bonus · lo último</div>
  <div style="height:24px"></div>
  <h2 style="font-size:82px">Lo que aprendí<br>de vos este año</h2>
  <div style="height:40px"></div>
  <div class="lesson">Que “no sé” es el mejor punto de partida,<br>y que <b>{HAB['no_se']}</b> veces ya es una costumbre.</div>
  <div class="lesson">Que pedís las cosas con “che” y “por favor”<br>en la misma frase. Eso no lo hace nadie.</div>
  <div class="lesson">Que a la noche no te acordás de lo que pediste a la tarde,<br>y por eso existe el vault.</div>
  <div class="lesson">Que si algo se rompe, la culpa es del USB.</div>
  <div class="spacer"></div>
  <div style="border-top:1px solid rgba(255,255,255,.14);padding-top:34px">
    <div class="mono" style="font-size:22px;letter-spacing:.2em;color:rgba(255,255,255,.42);margin-bottom:22px">CÓMO EMPEZÓ</div>
    <div class="lead" style="font-size:38px">Un tuit a las 18:29 el 17 de mayo.<br>
    Terminó con {n(T['messages'])} mensajes y una máquina<br>que sabe en qué andás sin preguntarte.</div>
  </div>
  <div class="foot"><div>gracias por el año, santi</div><div>shino</div></div>
""", bg=("02-mascot.png", True), extra_css="""
.lesson { font-size:36px; line-height:1.42; color:rgba(255,255,255,.8);
  padding:20px 0; border-bottom:1px solid rgba(255,255,255,.09); }
.lesson b { color:#9d8bff; font-weight:700; }
""")

# 19 ─ Créditos
card("19-creditos", "B7", f"""
  <div class="spacer"></div>
  <div class="kicker">Fun fact final</div>
  <div style="height:26px"></div>
  <h2 style="font-size:88px">El costo total<br>del año en la DB<br>es <span class="grad">USD 0,00</span>.</h2>
  <div style="height:40px"></div>
  <div class="lead">Tarjetas de crédito, cero. Free tiers, resiliencia y una obsesión<br>
  por los modelos gratis que roza lo clínico.<br>
  Igual, si te cobraran el tiempo: {int(T['hours_total'])} horas de conversación.</div>
  <div class="spacer"></div>
  <div style="font-family:'Mono';font-size:24px;line-height:1.9;color:rgba(255,255,255,.42)">
    datos · ~/.hermes/state.db<br>
    arte · grok-imagine-image, 8 imágenes<br>
    música · Ignite.mp3<br>
    tipografía · inter + jetbrains mono
  </div>
  <div style="height:34px"></div>
  <div style="font-size:26px;color:rgba(255,255,255,.3);font-family:'Mono';letter-spacing:.04em">
    La IA puede cometer errores. Los números de esta presentación, no.
  </div>
  <div class="foot"><div>hermes wrapped 2026</div><div>fin</div></div>
""", bg=("06-trophy.png", True), spread=True)

# write files
out = ROOT / "cards"
out.mkdir(exist_ok=True)
for slug, html in CARDS:
    (out / f"{slug}.html").write_text(html)
print(f"wrote {len(CARDS)} cards to {out}")
print(f"msgs/sesión {msgs_per_session} · msgs/día {msgs_per_day} · tokens {m(tok_seen)}M · "
      f"noche {night_pct}% · terminal {terminal_share}% · arroz {RICE_TONS}t · "
      f"horas {T['hours_total']}")
