import json, re, glob, os, sys

# ===== SETTINGS: edit these =====
GITHUB_REPO = 'nt4nnc/FDL'        # repo that receives record submissions as issues
DISCORD_URL = 'https://discord.gg/VrWKmRFntJ'                  # paste your Discord invite here, or leave '' to hide the button
DISCORD_WEBHOOK = 'https://discord.com/api/webhooks/1580972453402910770/l2BrXGKcO6ZUuQdmsMSyHo_yzTPw42Uo3B_tC5h4XiuhUP0vL4O_7LUIqTjdhv4d_WMo'              # paste your channel's webhook URL here (keep it secret) - submissions are posted here
# Player flags: name (any capitalization) -> ISO country code.
# Codes match the files in static/images/flags/ (e.g. 'ua' = Ukraine, 'es' = Spain).
# Players not listed get the grey "?" flag.
PLAYER_FLAGS = {
    'andrewnt': 'ua',
    'damcdavid': 'mx',
    'eduflamewall': 'es',
    'play': 'es',
    'cbf': 'es'
}
STAFF_ROLE_ID = ''                # optional: a Discord role ID to ping on every submission (only that role gets pinged)
# ================================

HERE = os.path.dirname(os.path.abspath(__file__))
# Build mode: "python build.py" -> main list (index.html)
#             "python build.py ratedplus" -> Rated+ dark list (ratedplus.html)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'main'
if MODE not in ('main', 'ratedplus'):
    raise SystemExit('Unknown build mode: ' + MODE)
DATA_DIR = 'data' if MODE == 'main' else 'data-ratedplus'
OUT_NAME = 'index.html' if MODE == 'main' else 'ratedplus.html'
ROOT = os.path.join(HERE, DATA_DIR)
order = json.load(open(os.path.join(ROOT, '_list.json')))
editors = json.load(open(os.path.join(ROOT, '_editors.json')))

def yt_id(url):
    m = re.search(r'(?:v=|youtu\.be/)([\w-]{11})', url or '')
    return m.group(1) if m else ''

levels = []
for i, p in enumerate(order):
    d = json.load(open(os.path.join(ROOT, p + '.json')))
    levels.append({
        'rank': i + 1,
        'name': d.get('name', p),
        'file': p,
        'raw': d,
        'id': d.get('id', ''),
        'author': d.get('author', ''),
        'verifier': d.get('verifier', ''),
        'video': d.get('verification', ''),
        'vid': yt_id(d.get('verification', '')),
        'percent': int(d.get('percentToQualify', 100)),
        'password': d.get('password', ''),
        'records': [{
            'user': r.get('user', ''),
            'link': r.get('link', ''),
            'percent': int(r.get('percent', 0)),
            'hz': r.get('hz', ''),
        } for r in sorted(d.get('records', []), key=lambda r: -int(r.get('percent', 0)))],
    })

DATA = json.dumps({'levels': levels, 'editors': editors, 'order': order}, ensure_ascii=False)

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>FlamewallDL</title>
<link rel="icon" href="list_icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="static/css/fa.all.min.css" />
<link rel="stylesheet" href="static/css/main.css" />
<link rel="stylesheet" href="static/css/core.css" />
<link rel="stylesheet" href="static/css/ui.css" />
<link rel="stylesheet" href="static/css/nav.css" />
<link rel="stylesheet" href="static/css/sidebar.css" />
<link rel="stylesheet" href="static/css/demonlist.css" />
<style>
  /* ---------- base additions ---------- */
  .ratio-16-9 { aspect-ratio: 16 / 9; display: block; }
  header nav a { text-decoration: none; color: inherit; }
  header nav .nav-item.active { color: #0881c6; box-shadow: inset 0 -3px 0 #0881c6; }
  .search-input { width: 100%; padding: 12px 16px; font-size: 1em; border: 1px solid var(--color-border); margin: 0 0 20px; box-sizing: border-box; transition: box-shadow .25s, border-color .25s, transform .25s; }
  .search-input:focus { outline: none; border-color: #0881c6; box-shadow: 0 0 0 4px rgba(8,129,198,.15); transform: translateY(-1px); }
  .hidden { display: none !important; }
  .view { animation: viewIn .45s cubic-bezier(.2,.8,.2,1); }
  @keyframes viewIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }

  /* ---------- level cards ---------- */
  .level-card { cursor: pointer; transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s, border-color .3s; transform-style: preserve-3d; opacity: 0; animation: cardIn .6s cubic-bezier(.2,.8,.2,1) forwards; animation-delay: var(--d, 0s); }
  @keyframes cardIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
  .level-card:hover { transform: translateY(-4px) scale(1.012); box-shadow: 0 18px 38px -14px rgba(8,129,198,.45); border-color: #0881c6; }
  .level-card:active { transform: scale(.985); transition-duration: .08s; }
  .level-card .thumb { transition: transform .5s ease, filter .3s; }
  .level-card:hover .thumb { transform: scale(1.04); filter: brightness(1.1); }
  .level-card h2 a { color: var(--color-text-accent); }
  .level-card h2 a { transition: color .2s, letter-spacing .3s; }
  .level-card:hover h2 a { color: #0881c6; letter-spacing: .3px; }
  .rank-pill { display: inline-block; min-width: 2.2em; padding: 2px 8px; margin-right: 6px; background: #0881c6; color: #fff; font-size: .8em; transition: transform .35s cubic-bezier(.34,1.56,.64,1); }
  .level-card:hover .rank-pill { transform: rotate(-6deg) scale(1.12); }
  .top1 .rank-pill { background: #e6b800; color: #111; }
  .top2 .rank-pill { background: #9aa6b8; color: #111; }
  .top3 .rank-pill { background: #c77d3c; color: #111; }

  /* ---------- buttons ---------- */
  .button, .blue, .white { transition: transform .15s ease, box-shadow .25s ease, background-color .25s ease; }
  .button:hover { transform: translateY(-2px); }
  .button:active { transform: scale(.95); }
  .tab-link { cursor: pointer; }
  .tab-link:active { transform: scale(.94); }

  /* ---------- ripple ---------- */
  .ripple-host { position: relative; overflow: hidden; }
  .ripple { position: absolute; border-radius: 50%; pointer-events: none; background: rgba(8,129,198,.35); transform: scale(0); animation: ripple .6s ease-out forwards; }
  @keyframes ripple { to { transform: scale(3.5); opacity: 0; } }

  /* ---------- detail view ---------- */
  .back-btn { margin-bottom: 14px; display: inline-flex; width: auto; padding: 10px 18px; }
  .detail-head { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; justify-content: space-between; margin-bottom: 10px; }
  .detail-head h1 { font-size: 2em; text-align: left; }
  .video-frame { width: 100%; aspect-ratio: 16/9; border: 0; animation: fadeUp .6s ease both; }
  @keyframes fadeUp { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
  .stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin: 18px 0; }
  .stat { padding: 14px; background: #f5f8ff; border: 1px solid var(--color-border); text-align: center; transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s, background .3s; cursor: default; }
  .stat:hover { transform: translateY(-4px); box-shadow: 0 12px 24px -12px rgba(0,0,0,.35); background: #fff; }
  .stat b { display: block; font-size: 1.6em; color: var(--color-text-accent); }
  .stat span { font-size: .8em; color: #666; }

  /* ---------- tables / records ---------- */
  .tbl { width: 100%; border-collapse: collapse; margin-top: 10px; }
  .tbl th, .tbl td { padding: 10px 12px; text-align: left; }
  .tbl th { background: #0881c6; color: #fff; font-weight: 600; font-size: .9em; }
  .tbl td { border-bottom: 1px solid #e3ebf7; text-indent: 0; line-height: 1.4; }
  .tbl tbody tr { transition: background .25s, transform .25s; cursor: pointer; opacity: 0; animation: rowIn .45s cubic-bezier(.2,.8,.2,1) forwards; animation-delay: var(--d, 0s); }
  @keyframes rowIn { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: none; } }
  .tbl tbody tr:hover { background: #e6f1fb; transform: translateX(4px); }
  .tbl tbody tr:active { transform: scale(.99); }
  .tbl tbody tr.completed td:first-child { color: #1d8a3c; font-weight: 700; }
  .bar { height: 8px; background: #e3ebf7; width: 100%; min-width: 120px; overflow: hidden; }
  .bar > i { display: block; height: 100%; width: 0; background: linear-gradient(90deg, #0881c6, #4fb3ff); transition: width 1s cubic-bezier(.2,.8,.2,1); }
  .tbl tbody tr:hover .bar > i { background: linear-gradient(90deg, #f77e39, #ffb27a); }
  .section-title { margin: 26px 0 6px; text-align: left; font-size: 1.2em; }
  .empty-note { color: #777; padding: 14px 0; }

  /* ---------- leaderboard ---------- */
  .lb-row td:first-child { font-weight: 700; width: 56px; }
  .lb-row:nth-child(1) td:first-child { color: #e6b800; }
  .lb-row:nth-child(2) td:first-child { color: #7b8698; }
  .lb-row:nth-child(3) td:first-child { color: #c77d3c; }
  .player-name { font-weight: 700; }
  .score-num { font-weight: 700; color: #0881c6; font-variant-numeric: tabular-nums; }

  /* ---------- roulette ---------- */
  .roulette-stage { text-align: center; padding: 30px 10px; }
  .roulette-name { font-size: 2em; font-weight: 700; min-height: 1.4em; transition: transform .15s; }
  .roulette-name.spin { animation: spinTick .12s linear infinite; }
  @keyframes spinTick { 0% { transform: translateY(-6px); opacity: .6; } 100% { transform: translateY(6px); opacity: 1; } }

  /* ---------- sidebar ---------- */
  .panel h2 { transition: color .25s; }
  .panel:hover h2 { color: #0881c6; }
  .button.blue.hover:hover { box-shadow: 0 10px 22px -10px rgba(8,129,198,.8); }

  .pct-tag { display: inline-block; padding: 1px 7px; background: #eef5fc; border: 1px solid #b9d7f0; color: #0671ad; font-weight: 600; }
  /* ---------- submit modal ---------- */
  .submit-overlay { position: fixed; inset: 0; background: rgba(10,20,35,.55); backdrop-filter: blur(4px); display: flex; align-items: center; justify-content: center; padding: 20px; z-index: 60; opacity: 0; pointer-events: none; transition: opacity .3s; }
  .submit-overlay.open { opacity: 1; pointer-events: auto; }
  .submit-modal { position: relative; width: min(560px, 100%); max-height: 90vh; overflow: auto; background: #fff; padding: 26px; box-shadow: 0 30px 70px -20px rgba(0,0,0,.5); transform: translateY(30px) scale(.96); transition: transform .45s cubic-bezier(.2,.8,.2,1); }
  .submit-overlay.open .submit-modal { transform: none; }
  .submit-x { position: absolute; top: 8px; right: 12px; background: none; border: 0; font-size: 28px; color: #888; cursor: pointer; transition: transform .3s, color .2s; }
  .submit-x:hover { color: #0881c6; transform: rotate(90deg) scale(1.15); }
  #submit-form label { display: block; text-align: left; font-weight: 600; font-size: .9em; margin-top: 12px; }
  .submit-field { display: block; width: 100%; margin-top: 5px; padding: 10px 12px; border: 1px solid #c9d6e6; font: inherit; font-weight: 400; box-sizing: border-box; background: #fff; transition: border-color .25s, box-shadow .25s, transform .2s; }
  .submit-field:focus { outline: none; border-color: #0881c6; box-shadow: 0 0 0 4px rgba(8,129,198,.15); transform: translateY(-1px); }
  .submit-field.bad { border-color: #d9423c; animation: shake .4s; }
  @keyframes shake { 20%,60% { transform: translateX(-5px); } 40%,80% { transform: translateX(5px); } }
  .submit-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .submit-row label { margin-top: 12px; }
  .opt { font-weight: 400; color: #888; font-size: .85em; }
  .submit-err { color: #d9423c; min-height: 1.2em; margin-top: 10px; font-size: .9em; text-align: left; }
  .submit-go { margin-top: 10px; width: 100%; }
  .submit-done { display: none; text-align: center; padding: 10px 0; }
  .submit-done.show { display: block; animation: viewIn .45s cubic-bezier(.2,.8,.2,1); }
  .snippet { text-align: left; background: #f4f7fb; border: 1px solid #dde6f2; padding: 12px; font-size: .8em; overflow: auto; margin: 14px 0; }
  .check svg { width: 80px; height: 80px; margin: 6px auto; display: block; }
  .check circle { fill: none; stroke: #1d8a3c; stroke-width: 3; stroke-dasharray: 152; stroke-dashoffset: 152; animation: draw .6s ease forwards; }
  .check path { fill: none; stroke: #1d8a3c; stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 40; stroke-dashoffset: 40; animation: draw .4s .5s ease forwards; }
  @keyframes draw { to { stroke-dashoffset: 0; } }
  #open-submit { background: #0881c6; color: #fff; }
  #open-submit:hover { background: #066aa3; transform: translateY(-2px); box-shadow: 0 8px 18px -8px rgba(8,129,198,.9); }
  #open-submit:active { transform: scale(.95); }
  #open-level { background: #0881c6; color: #fff; }
  #open-level:hover { background: #066aa3; transform: translateY(-2px); box-shadow: 0 8px 18px -8px rgba(8,129,198,.9); }
  #open-level:active { transform: scale(.95); }
  .hp { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
  @media (max-width: 600px) { .submit-row { grid-template-columns: 1fr; } }

  /* ---------- flags ---------- */
  .flag { width: 24px; height: 16px; display: inline-block; vertical-align: middle; margin-right: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.3); transition: transform .35s cubic-bezier(.34,1.56,.64,1); }
  .flag svg { width: 100%; height: 100%; display: block; }
  tr:hover .flag, .player-title:hover .flag { transform: scale(1.25) rotate(-4deg); }

  /* ---------- toast ---------- */
  .toast { position: fixed; left: 50%; bottom: 26px; transform: translate(-50%, 140px); background: #0881c6; color: #fff; padding: 12px 20px; font-weight: 600; box-shadow: 0 14px 30px -10px rgba(0,0,0,.5); transition: transform .45s cubic-bezier(.34,1.56,.64,1); z-index: 50; }
  .toast.show { transform: translate(-50%, 0); }

  @media (max-width: 767px) {
    .tbl th:nth-child(3), .tbl td:nth-child(3) { display: none; }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
  }
</style>
</head>
<body>

<header>
  <nav>
    <div class="nav-group">
      <a href="#list" class="nav-item nav-icon" aria-label="Home">FlamewallDL</a>
      <a href="#list" class="nav-item hover white tab-link" data-tab="list">List</a>
      <a href="#leaderboard" class="nav-item hover white tab-link" data-tab="leaderboard">Leaderboard</a>
      <a href="#roulette" class="nav-item hover white tab-link" data-tab="roulette">Roulette</a>
      __EXTRA_NAV__
    </div>
    <div class="nav-group nav-group-right">
      <a class="nav-item nav-button hover white" id="open-submit" href="#submit" aria-label="Submit record">Submit Record</a>
      <a class="nav-item nav-button hover white" id="open-level" href="#submit-level" aria-label="Submit level">Submit Level</a>
      <a class="nav-item nav-button hover white" href="https://github.com/__GITHUB_REPO__" target="_blank" rel="noopener" aria-label="GitHub"><i class="fab fa-github"></i></a>
      __DISCORD__
    </div>
  </nav>
</header>

<main class="content center" style="padding-top:100px">
  <div class="flex container">
    <div class="left">

      <!-- LIST VIEW -->
      <section id="view-list" class="view">
        <input class="search-input" id="search" type="search" placeholder="Search levels, creators or verifiers" autocomplete="off" />
        <div id="list"></div>
      </section>

      <!-- DETAIL VIEW -->
      <section id="view-detail" class="view hidden">
        <a class="blue hover button back-btn" href="#list">&larr; Back to list</a>
        <div class="panel fade" style="margin:0 0 20px">
          <div class="detail-head">
            <h1 id="d-name"></h1>
            <span class="rank-pill" id="d-rank" style="font-size:1em"></span>
          </div>
          <p id="d-author" style="text-align:left"></p>
          <iframe class="video-frame" id="d-video" allowfullscreen loading="lazy"></iframe>
          <div class="stat-grid" id="d-stats"></div>
          <p style="text-align:left"><b>Verified by</b> <span id="d-verifier"></span> &middot; <b>Password:</b> <span id="d-pass"></span></p>
          <h2 class="section-title">Records</h2>
          <p class="empty-note" id="d-noRecords" style="display:none">No records yet.</p>
          <table class="tbl" id="d-records">
            <thead><tr><th>Player</th><th>Progress</th><th>Refresh</th><th>Proof</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </section>

      <!-- LEADERBOARD VIEW -->
      <section id="view-leaderboard" class="view hidden">
        <div class="panel fade" style="margin:0">
          <h1 style="text-align:left; margin-bottom:6px">Leaderboard</h1>
          <p style="text-align:left; font-size:.9em; color:#666">Ranked by total points from verified, completed and progressed levels.</p>
          <table class="tbl" id="lb-table">
            <thead><tr><th>#</th><th>Player</th><th>Points</th><th>Verified</th><th>Completed</th><th>Progressed</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </section>

      <!-- PLAYER VIEW -->
      <section id="view-player" class="view hidden">
        <a class="blue hover button back-btn" href="#leaderboard">&larr; Back to leaderboard</a>
        <div class="panel fade" style="margin:0">
          <h1 id="p-name" style="text-align:left"></h1>
          <div class="stat-grid" id="p-stats"></div>
          <h2 class="section-title">Completed</h2>
          <table class="tbl" id="p-completed"><thead><tr><th>Level</th><th>Rank</th><th>Points</th></tr></thead><tbody></tbody></table>
          <h2 class="section-title">Progressed</h2>
          <table class="tbl" id="p-progressed"><thead><tr><th>Level</th><th>Progress</th><th>Points</th></tr></thead><tbody></tbody></table>
          <h2 class="section-title">Verified</h2>
          <table class="tbl" id="p-verified"><thead><tr><th>Level</th><th>Rank</th><th>Points</th></tr></thead><tbody></tbody></table>
        </div>
      </section>

      <!-- ROULETTE VIEW -->
      <section id="view-roulette" class="view hidden">
        <div class="panel fade" style="margin:0">
          <div class="roulette-stage">
            <p>Spin the wheel for a random level</p>
            <div class="roulette-name" id="r-name">?</div>
            <p style="margin-top:14px"><a class="blue hover button" id="r-spin" href="#" style="display:inline-flex">Spin</a></p>
          </div>
        </div>
      </section>

    </div>

    <aside class="right">
      <section class="panel fade" id="side-rules">
        <h2 class="underlined pad">Guidelines</h2>
        <p>Achieved the record without using hacks (FPS bypass is allowed, up to 360fps).</p>
        <p>Have either source audio or clicks/taps in the video. Edited audio only does not count.</p>
        <p>Do not use secret routes or bug routes. Do not use easy modes.</p>
      </section>
      <section class="panel fade" id="side-stats">
        <h2 class="underlined pad">Overview</h2>
        <div id="side-stats-body"></div>
      </section>
      <section class="panel fade" id="side-editors">
        <h2 class="underlined pad">List editors</h2>
        <ul id="editors" style="list-style:none; padding:0"></ul>
      </section>
    </aside>
  </div>
</main>

<footer style="text-align:center; font-size:.8em; padding:30px 0;">
  Credits go to TheShittyList. We do not own the original project.
</footer>

<div class="submit-overlay" id="submit-overlay" aria-hidden="true">
  <div class="submit-modal" role="dialog" aria-modal="true" aria-labelledby="submit-title">
    <button class="submit-x" id="submit-x" aria-label="Close">&times;</button>
    <h1 id="submit-title" style="text-align:left">Submit a record</h1>
    <p style="text-align:left; font-size:.9em; color:#666">Fill this in and we'll open a pre-filled GitHub issue for the list staff to review.</p>
    <form id="submit-form" novalidate>
      <label>Level
        <select id="f-level" class="submit-field"></select>
      </label>
      <label>Player name
        <input id="f-player" class="submit-field" type="text" maxlength="40" placeholder="Your in-game name" autocomplete="off" />
      </label>
      <div class="submit-row">
        <label>Progress (%)
          <input id="f-percent" class="submit-field" type="number" min="1" max="100" value="100" />
        </label>
        <label>Refresh rate (Hz) <span class="opt">optional</span>
          <input id="f-hz" class="submit-field" type="number" min="1" max="1000" placeholder="e.g. 240" />
        </label>
      </div>
      <label>Proof link (YouTube, Twitch, etc.)
        <input id="f-link" class="submit-field" type="url" placeholder="https://..." />
      </label>
      <div class="hp" aria-hidden="true"><label>Leave this empty<input id="f-website" type="text" tabindex="-1" autocomplete="off" /></label></div>
      <p class="submit-err" id="f-err"></p>
      <button class="blue hover button submit-go" type="submit" id="f-go">Submit record</button>
    </form>

    <div class="submit-done" id="submit-done">
      <div class="check"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24"/><path d="M14 27 l8 8 l16 -16"/></svg></div>
      <p style="text-align:center">Thanks! Your record was submitted for review.</p>
      <p style="text-align:center; font-size:.85em; color:#666">Copy of the record:</p>
      <pre class="snippet" id="f-snippet"></pre>
      <div style="text-align:center"><button class="blue hover button" id="f-download" type="button">Download file</button>
      <button class="blue hover button" id="f-copy" type="button" style="margin-left:8px">Copy record</button>
      <button class="button" id="f-again" type="button" style="margin-left:8px">Submit another</button></div>
    </div>
  </div>
</div>

<div class="submit-overlay" id="level-overlay" aria-hidden="true">
  <div class="submit-modal" role="dialog" aria-modal="true" aria-labelledby="level-title">
    <button class="submit-x" id="level-x" aria-label="Close">&times;</button>
    <h1 id="level-title" style="text-align:left">Submit a level</h1>
    <p style="text-align:left; font-size:.9em; color:#666">Suggest a level for the list. The list staff will review it.</p>
    <form id="level-form" novalidate>
      <label>Level name
        <input id="l-name" class="submit-field" type="text" maxlength="60" />
      </label>
      <label>Creator
        <input id="l-creator" class="submit-field" type="text" maxlength="40" />
      </label>
      <div class="submit-row">
        <label>Level ID <span class="opt">optional</span>
          <input id="l-id" class="submit-field" type="number" min="1" />
        </label>
        <label>Qualify at (%)
          <input id="l-percent" class="submit-field" type="number" min="1" max="100" value="100" />
        </label>
      </div>
      <label>Verifier <span class="opt">optional</span>
        <input id="l-verifier" class="submit-field" type="text" maxlength="40" />
      </label>
      <label>Verification video link
        <input id="l-video" class="submit-field" type="url" placeholder="https://..." />
      </label>
      <label>Suggested position <span class="opt">optional</span>
        <input id="l-pos" class="submit-field" type="number" min="1" max="150" />
      </label>
      <label>Notes <span class="opt">optional</span>
        <textarea id="l-notes" class="submit-field" rows="3" maxlength="500"></textarea>
      </label>
      <div class="hp" aria-hidden="true"><label>Leave this empty<input id="l-website" type="text" tabindex="-1" autocomplete="off" /></label></div>
      <p class="submit-err" id="l-err"></p>
      <button class="blue hover button submit-go" type="submit" id="l-go">Submit level</button>
    </form>
    <div class="submit-done" id="level-done">
      <div class="check"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24"/><path d="M14 27 l8 8 l16 -16"/></svg></div>
      <p style="text-align:center">Thanks! Your level was submitted for review.</p>
      <div style="text-align:center"><button class="blue hover button" id="l-download" type="button">Download files</button>
      <button class="button" id="l-again" type="button" style="margin-left:8px">Submit another</button></div>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
const DATA = __DATA__;
const LEVELS = DATA.levels;
const EDITORS = DATA.editors;

/* ---------- helpers ---------- */
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const plural = (n, w) => n + ' ' + w + (n === 1 ? '' : 's');

/* Flags: andrewNt gets Ukraine, everyone else gets an unknown flag */
const FLAG_UA = '<svg viewBox="0 0 3 2"><rect width="3" height="1" fill="#005BBB"/><rect y="1" width="3" height="1" fill="#FFD500"/></svg>';
const FLAG_UNKNOWN = '<svg viewBox="0 0 3 2"><rect width="3" height="2" fill="#c9d1e0"/><text x="1.5" y="1.38" font-size="1.25" text-anchor="middle" fill="#fff" font-family="Montserrat,sans-serif" font-weight="700">?</text></svg>';
function flagHtml(name) {
  const code = PLAYER_FLAGS[String(name).toLowerCase()];
  if (code) {
    return `<span class="flag" title="${esc(code.toUpperCase())}"><img src="static/images/flags/${esc(code)}.svg" alt="${esc(code.toUpperCase())}" style="width:100%;height:100%;display:block" /></span>`;
  }
  return `<span class="flag" title="Unknown">${FLAG_UNKNOWN}</span>`;
}

function toast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.remove('show'), 1700);
}

/* Ripple that expands from the click point */
function ripple(e, el) {
  const r = el.getBoundingClientRect();
  const s = Math.max(r.width, r.height) * 0.5;
  const d = document.createElement('span');
  d.className = 'ripple';
  d.style.width = d.style.height = s + 'px';
  d.style.left = (e.clientX - r.left - s / 2) + 'px';
  d.style.top = (e.clientY - r.top - s / 2) + 'px';
  el.classList.add('ripple-host');
  el.appendChild(d);
  setTimeout(() => d.remove(), 650);
}

/* Count a number up from 0 for a satisfying reveal */
function countUp(el, to, decimals = 0) {
  const start = performance.now(), dur = 700;
  function step(t) {
    const p = Math.min(1, (t - start) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = (to * eased).toFixed(decimals);
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

/* ---------- scoring (ported from js/score.js) ---------- */
function round3(num) { return Math.round(num * 1000) / 1000; }
function score(rank, percent, minPercent) {
  if (rank > 150) return 0;
  if (rank > 30 && percent < 100) return 0;
  let s = (-24.9975 * Math.pow(rank - 1, 0.4) + 200) * ((percent - (minPercent - 1)) / (100 - (minPercent - 1)));
  s = Math.max(0, s);
  if (percent != 100) return round3(s - s / 3);
  return Math.max(Math.round(s * 1000) / 1000, 0);
}

/* ---------- player aggregation (mirrors content.js fetchLeaderboard) ---------- */
function buildPlayers() {
  const map = {};
  const get = name => {
    const key = Object.keys(map).find(k => k.toLowerCase() === name.toLowerCase()) || name;
    map[key] ??= { name: key, verified: [], completed: [], progressed: [] };
    return map[key];
  };
  LEVELS.forEach(l => {
    get(l.verifier).verified.push({ rank: l.rank, level: l.name, vid: l.vid, points: score(l.rank, 100, l.percent) });
    l.records.forEach(r => {
      const p = get(r.user);
      if (r.percent === 100) {
        p.completed.push({ rank: l.rank, level: l.name, vid: l.vid, points: score(l.rank, 100, l.percent), link: r.link });
      } else {
        p.progressed.push({ rank: l.rank, level: l.name, vid: l.vid, percent: r.percent, points: score(l.rank, r.percent, l.percent), link: r.link });
      }
    });
  });
  return Object.values(map).map(p => {
    const all = [...p.verified, ...p.completed, ...p.progressed];
    p.total = round3(all.reduce((s, x) => s + x.points, 0));
    return p;
  }).sort((a, b) => b.total - a.total);
}
const PLAYERS = buildPlayers();

/* ---------- LIST ---------- */
function renderList(filter = '') {
  const q = filter.trim().toLowerCase();
  const wrap = $('list');
  wrap.innerHTML = '';
  LEVELS.forEach((l, i) => {
    const matches = !q || [l.name, l.author, l.verifier].some(v => v.toLowerCase().includes(q));
    if (!matches) return;
    const cls = l.rank <= 3 ? ' top' + l.rank : '';
    const card = document.createElement('section');
    card.className = 'panel fade flex mobile-col level-card' + cls;
    card.style.overflow = 'hidden';
    card.style.setProperty('--d', Math.min(i * 0.03, 0.9) + 's');
    const thumb = l.vid ? `https://img.youtube.com/vi/${l.vid}/mqdefault.jpg` : '';
    card.innerHTML = `
      <div class="thumb ratio-16-9" style="position:relative; background-image:url('${esc(thumb)}')"></div>
      <div class="flex demon-info" style="align-items:center; flex-grow:1">
        <div class="demon-byline" style="flex-grow:1">
          <h2 style="text-align:left; margin-bottom:0"><span class="rank-pill">#${l.rank}</span><a href="#level/${l.rank}">${esc(l.name)}</a></h2>
          <h3 style="text-align:left">Published by ${esc(l.author)}</h3>
          <div style="text-align:left; font-size:.8em">Verified by ${esc(l.verifier)} &middot; ${plural(l.records.length, 'record')} &middot; <span class="pct-tag">Qualify ${l.percent}%</span></div>
        </div>
      </div>`;
    card.addEventListener('click', e => { ripple(e, card); location.hash = '#level/' + l.rank; });
    wrap.appendChild(card);
  });
  if (!wrap.children.length) wrap.innerHTML = '<p class="empty-note">No levels match that search.</p>';
}

/* ---------- DETAIL ---------- */
function renderLevel(rank) {
  const l = LEVELS.find(x => x.rank === rank);
  if (!l) { location.hash = '#list'; return; }
  $('d-name').textContent = l.name;
  $('d-rank').textContent = '#' + l.rank;
  $('d-author').innerHTML = 'Published by <b>' + esc(l.author) + '</b>';
  $('d-verifier').textContent = l.verifier;
  $('d-pass').textContent = l.password || 'Free to copy';
  $('d-video').src = l.vid ? `https://www.youtube.com/embed/${l.vid}` : '';

  const completed = l.records.filter(r => r.percent === 100).length;
  const stats = [
    ['Rank', l.rank],
    ['Level ID', l.id],
    ['Points (100%)', score(l.rank, 100, l.percent)],
    ['Qualify at', l.percent + '%'],
    ['Records', l.records.length],
    ['Completions', completed],
  ];
  $('d-stats').innerHTML = stats.map(([k, v]) =>
    `<div class="stat"><b data-count="${esc(v)}">${esc(v)}</b><span>${k}</span></div>`).join('');
  // count-up for numeric stats
  document.querySelectorAll('#d-stats b').forEach(b => {
    const n = Number(b.dataset.count);
    if (!isNaN(n) && b.dataset.count !== '') countUp(b, n, Number.isInteger(n) ? 0 : 3);
  });

  const body = $('d-records').querySelector('tbody');
  body.innerHTML = '';
  $('d-noRecords').style.display = l.records.length ? 'none' : 'block';
  $('d-records').style.display = l.records.length ? '' : 'none';
  l.records.forEach((r, i) => {
    const pts = score(l.rank, r.percent, l.percent);
    const tr = document.createElement('tr');
    tr.className = r.percent === 100 ? 'completed' : '';
    tr.style.setProperty('--d', (i * 0.06) + 's');
    tr.innerHTML = `
      <td>${flagHtml(r.user)}<a href="#player/${encodeURIComponent(r.user)}" onclick="event.stopPropagation()">${esc(r.user)}</a></td>
      <td><div class="bar"><i data-w="${r.percent}"></i></div><small>${r.percent}% &middot; ${pts} pts</small></td>
      <td>${esc(r.hz)}${r.hz ? 'Hz' : '&mdash;'}</td>
      <td><a class="link" href="${esc(r.link)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Watch</a></td>`;
    tr.addEventListener('click', e => { ripple(e, tr); if (r.link) window.open(r.link, '_blank', 'noopener'); });
    body.appendChild(tr);
  });
  // animate progress bars after rows appear
  requestAnimationFrame(() => setTimeout(() => {
    body.querySelectorAll('.bar > i').forEach(i => i.style.width = i.dataset.w + '%');
  }, 120));
  showView('detail');
}

/* ---------- LEADERBOARD ---------- */
function renderLeaderboard() {
  const body = $('lb-table').querySelector('tbody');
  body.innerHTML = '';
  PLAYERS.forEach((p, i) => {
    const tr = document.createElement('tr');
    tr.className = 'lb-row';
    tr.style.setProperty('--d', Math.min(i * 0.03, 1) + 's');
    tr.innerHTML = `
      <td>${i + 1}</td>
      <td>${flagHtml(p.name)}<a class="player-name" href="#player/${encodeURIComponent(p.name)}" onclick="event.stopPropagation()">${esc(p.name)}</a></td>
      <td><span class="score-num">${p.total}</span></td>
      <td>${p.verified.length}</td>
      <td>${p.completed.length}</td>
      <td>${p.progressed.length}</td>`;
    tr.addEventListener('click', e => { ripple(e, tr); location.hash = '#player/' + encodeURIComponent(p.name); });
    body.appendChild(tr);
  });
}

/* ---------- PLAYER ---------- */
function renderPlayer(name) {
  const p = PLAYERS.find(x => x.name.toLowerCase() === decodeURIComponent(name).toLowerCase());
  if (!p) { location.hash = '#leaderboard'; return; }
  const rankPos = PLAYERS.indexOf(p) + 1;
  $('p-name').innerHTML = flagHtml(p.name) + esc(p.name);
  $('p-stats').innerHTML = [
    ['Total points', p.total],
    ['Leaderboard rank', '#' + rankPos],
    ['Completed', p.completed.length],
    ['Progressed', p.progressed.length],
    ['Verified', p.verified.length],
  ].map(([k, v]) => `<div class="stat"><b data-count="${esc(v)}">${esc(v)}</b><span>${k}</span></div>`).join('');
  document.querySelectorAll('#p-stats b').forEach(b => {
    const n = Number(b.dataset.count);
    if (!isNaN(n)) countUp(b, n, Number.isInteger(n) ? 0 : 2);
  });
  fillTable('p-completed', p.completed, x => `<td>${esc(x.level)}</td><td>#${x.rank}</td><td>${x.points}</td>`, x => x.link);
  fillTable('p-progressed', p.progressed, x => `<td>${esc(x.level)}</td><td>${x.percent}%</td><td>${x.points}</td>`, x => x.link);
  fillTable('p-verified', p.verified, x => `<td>${esc(x.level)}</td><td>#${x.rank}</td><td>${x.points}</td>`, x => null);
  showView('player');
}

function fillTable(id, items, rowHtml, linkOf) {
  const body = $(id).querySelector('tbody');
  body.innerHTML = '';
  if (!items.length) {
    body.innerHTML = '<tr><td colspan="3" class="empty-note">None yet.</td></tr>';
    return;
  }
  items.forEach((x, i) => {
    const tr = document.createElement('tr');
    tr.style.setProperty('--d', (i * 0.05) + 's');
    tr.innerHTML = rowHtml(x);
    tr.addEventListener('click', e => {
      ripple(e, tr);
      const link = linkOf(x);
      if (link) window.open(link, '_blank', 'noopener');
      else location.hash = '#level/' + x.rank;
    });
    body.appendChild(tr);
  });
}

/* ---------- ROULETTE ---------- */
let spinning = false;
$('r-spin').addEventListener('click', e => {
  e.preventDefault();
  ripple(e, e.currentTarget);
  if (spinning) return;
  spinning = true;
  const nameEl = $('r-name');
  nameEl.classList.add('spin');
  let ticks = 0;
  const timer = setInterval(() => {
    nameEl.textContent = LEVELS[Math.floor(Math.random() * LEVELS.length)].name;
    if (++ticks > 24) {
      clearInterval(timer);
      nameEl.classList.remove('spin');
      const pick = LEVELS[Math.floor(Math.random() * LEVELS.length)];
      nameEl.textContent = pick.name;
      nameEl.style.transform = 'scale(1.12)';
      setTimeout(() => nameEl.style.transform = '', 250);
      toast('Picked #' + pick.rank + ' ' + pick.name);
      spinning = false;
      setTimeout(() => location.hash = '#level/' + pick.rank, 900);
    }
  }, 70);
});

/* ---------- FILE HELPERS ---------- */
function downloadText(name, text) {
  const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
  const a = document.createElement('a');
  a.href = url; a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function slugify(n) {
  return String(n).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'level';
}

/* Shared sender for every Discord post. Pings only the staff role if one is set. */
function postToDiscord(content, onOk, onErr, files) {
  if (!DISCORD_WEBHOOK) {
    onErr('Submissions are not connected yet. Please try again later.');
    return;
  }
  const payload = {
    username: 'FlamewallDL Submissions',
    content: STAFF_ROLE_ID ? '<@&' + STAFF_ROLE_ID + '>' : '',
    allowed_mentions: STAFF_ROLE_ID ? { parse: [], roles: [STAFF_ROLE_ID] } : { parse: [] },
    embeds: [{ title: content.title, color: 0x0881c6, fields: content.fields, timestamp: new Date().toISOString() }]
  };
  let body, headers = {};
  if (files && files.length) {
    // multipart: the embed JSON plus each generated file as an attachment
    body = new FormData();
    body.append('payload_json', new Blob([JSON.stringify(payload)], { type: 'application/json' }));
    files.forEach((f, i) => body.append('files[' + i + ']', new Blob([f.text], { type: 'application/json' }), f.name));
  } else {
    body = JSON.stringify(payload);
    headers['Content-Type'] = 'application/json';
  }
  fetch(DISCORD_WEBHOOK, { method: 'POST', headers: headers, body: body }).then(res => {
    if (!res.ok) throw new Error('HTTP ' + res.status);
    try { localStorage.setItem('fl-last-submit', String(Date.now())); } catch (_) {}
    onOk();
  }).catch(() => onErr('Could not send right now. Please try again later.'));
}

/* ---------- SUBMIT RECORD ---------- */
const submitOverlay = $('submit-overlay');
const levelSelect = $('f-level');
levelSelect.innerHTML = LEVELS.map(l => `<option value="${l.rank}">#${l.rank} ${esc(l.name)}</option>`).join('');

function openSubmit(e) {
  if (e) e.preventDefault();
  $('submit-form').style.display = '';
  $('submit-done').classList.remove('show');
  submitOverlay.classList.add('open');
  submitOverlay.setAttribute('aria-hidden', 'false');
  setTimeout(() => $('f-player').focus(), 300);
}
function closeSubmit() {
  submitOverlay.classList.remove('open');
  submitOverlay.setAttribute('aria-hidden', 'true');
  if (location.hash === '#submit') history.replaceState(null, '', location.pathname + location.search);
}
$('open-submit').addEventListener('click', e => { ripple(e, e.currentTarget); openSubmit(e); });
$('submit-x').addEventListener('click', closeSubmit);
submitOverlay.addEventListener('click', e => { if (e.target === submitOverlay) closeSubmit(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSubmit(); });
if (location.hash === '#submit') openSubmit();

function fail(input, msg) {
  input.classList.remove('bad'); void input.offsetWidth; input.classList.add('bad');
  $('f-err').textContent = msg;
  input.focus();
  return false;
}

$('submit-form').addEventListener('submit', e => {
  e.preventDefault();
  $('f-err').textContent = '';
  document.querySelectorAll('.submit-field').forEach(i => i.classList.remove('bad'));

  const level = LEVELS.find(l => l.rank === Number($('f-level').value));
  const player = $('f-player').value.trim();
  const percent = Number($('f-percent').value);
  const hzRaw = $('f-hz').value.trim();
  const link = $('f-link').value.trim();

  if (!player) return fail($('f-player'), 'Please enter your player name.');
  if (!Number.isInteger(percent) || percent < 1 || percent > 100) return fail($('f-percent'), 'Progress must be a whole number from 1 to 100.');
  if (hzRaw && (!/^\d+$/.test(hzRaw) || Number(hzRaw) < 1)) return fail($('f-hz'), 'Refresh rate must be a positive number, or leave it empty.');
  if (!/^https?:\/\//.test(link)) return fail($('f-link'), 'Please paste a full proof link starting with https://');

  const record = { user: player, link: link, percent: percent, hz: hzRaw ? Number(hzRaw) : '' };
  const snippet = JSON.stringify(record, null, 4);
  const fileName = level.file + '.json';
  const title = `Record: ${player} on ${level.name} (${percent}%)`;
  const body = [
    `**Level:** #${level.rank} ${level.name} (${fileName})`,
    `**Player:** ${player}`,
    `**Progress:** ${percent}%`,
    `**Refresh rate:** ${hzRaw || 'not given'}`,
    `**Proof:** ${link}`,
    '',
    `Add this to \`data/${fileName}\` under "records":`,
    '```json',
    snippet,
    '```'
  ].join('\n');
  const url = `https://github.com/__GITHUB_REPO__/issues/new?title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;

  // spam trap: real users never fill this hidden field
  if ($('f-website').value) return fail($('f-player'), 'Submission blocked.');

  // cooldown: one submission per minute per browser
  let last = 0;
  try { last = Number(localStorage.getItem('fl-last-submit') || 0); } catch (_) {}
  if (Date.now() - last < 60000) {
    return fail($('f-go'), 'Please wait a minute before submitting another record.');
  }

  // the full updated level file, with this record added
  const updated = JSON.parse(JSON.stringify(level.raw));
  updated.records = updated.records || [];
  updated.records.push(record);
  const fileText = JSON.stringify(updated, null, 4) + '\n';

  $('f-snippet').textContent = snippet;
  $('f-copy').onclick = () => {
    navigator.clipboard?.writeText(snippet).then(() => toast('Record copied'));
  };
  $('f-download').onclick = () => downloadText(fileName, fileText);
  $('f-again').onclick = openSubmit;

  const showDone = () => {
    $('submit-form').style.display = 'none';
    $('submit-done').classList.add('show');
  };

  const safe = v => String(v ?? '').replace(/[@`]/g, m => m === '@' ? '@\u200b' : "'").slice(0, 1000);
  if (DISCORD_WEBHOOK) {
    postToDiscord({
      title: 'New record: ' + safe(player) + ' on ' + safe(level.name),
      fields: [
        { name: 'Level', value: '#' + level.rank + ' ' + safe(level.name) + ' (' + fileName + ')', inline: false },
        { name: 'Player', value: safe(player), inline: true },
        { name: 'Progress', value: percent + '%', inline: true },
        { name: 'Refresh rate', value: hzRaw || 'not given', inline: true },
        { name: 'Proof', value: link.slice(0, 1000), inline: false },
        { name: 'Attached', value: 'Replace data/' + fileName + ' with the attached file.', inline: false }
      ]
    }, showDone, msg => { $('f-err').textContent = msg; }, [{ name: fileName, text: fileText }]);
  } else {
    // no webhook configured: download the file and open a pre-filled GitHub issue
    try { localStorage.setItem('fl-last-submit', String(Date.now())); } catch (_) {}
    downloadText(fileName, fileText);
    showDone();
    window.open(url, '_blank', 'noopener');
  }
});

/* ---------- SUBMIT LEVEL ---------- */
const levelOverlay = $('level-overlay');
function openLevel(e) {
  if (e) e.preventDefault();
  $('level-form').style.display = '';
  $('level-done').classList.remove('show');
  levelOverlay.classList.add('open');
  levelOverlay.setAttribute('aria-hidden', 'false');
  setTimeout(() => $('l-name').focus(), 300);
}
function closeLevel() {
  levelOverlay.classList.remove('open');
  levelOverlay.setAttribute('aria-hidden', 'true');
  if (location.hash === '#submit-level') history.replaceState(null, '', location.pathname + location.search);
}
$('open-level').addEventListener('click', e => { ripple(e, e.currentTarget); openLevel(e); });
$('level-x').addEventListener('click', closeLevel);
levelOverlay.addEventListener('click', e => { if (e.target === levelOverlay) closeLevel(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLevel(); });
if (location.hash === '#submit-level') openLevel();

function lfail(input, msg) {
  input.classList.remove('bad'); void input.offsetWidth; input.classList.add('bad');
  $('l-err').textContent = msg;
  input.focus();
  return false;
}

$('level-form').addEventListener('submit', e => {
  e.preventDefault();
  $('l-err').textContent = '';
  levelOverlay.querySelectorAll('.submit-field').forEach(i => i.classList.remove('bad'));

  const name = $('l-name').value.trim();
  const creator = $('l-creator').value.trim();
  const idRaw = $('l-id').value.trim();
  const percent = Number($('l-percent').value);
  const verifier = $('l-verifier').value.trim();
  const video = $('l-video').value.trim();
  const posRaw = $('l-pos').value.trim();
  const notes = $('l-notes').value.trim();

  if (!name) return lfail($('l-name'), 'Please enter the level name.');
  if (!creator) return lfail($('l-creator'), 'Please enter the creator.');
  if (idRaw && (!/^\d+$/.test(idRaw) || Number(idRaw) < 1)) return lfail($('l-id'), 'Level ID must be a positive whole number, or leave it empty.');
  if (!Number.isInteger(percent) || percent < 1 || percent > 100) return lfail($('l-percent'), 'Qualify percent must be a whole number from 1 to 100.');
  if (posRaw && (!/^\d+$/.test(posRaw) || Number(posRaw) < 1 || Number(posRaw) > 150)) return lfail($('l-pos'), 'Suggested position must be between 1 and 150, or leave it empty.');
  if (!/^https?:\/\//.test(video)) return lfail($('l-video'), 'Please paste a full video link starting with https://');

  if ($('l-website').value) return lfail($('l-name'), 'Submission blocked.');

  let last = 0;
  try { last = Number(localStorage.getItem('fl-last-submit') || 0); } catch (_) {}
  if (Date.now() - last < 60000) return lfail($('l-go'), 'Please wait a minute before submitting another entry.');

  const safe = v => String(v ?? '').replace(/[@`]/g, m => m === '@' ? '@\u200b' : "'").slice(0, 1000);
  const fields = [
    { name: 'Level', value: safe(name), inline: true },
    { name: 'Creator', value: safe(creator), inline: true },
    { name: 'Level ID', value: idRaw || 'not given', inline: true },
    { name: 'Qualify at', value: percent + '%', inline: true },
    { name: 'Verifier', value: verifier ? safe(verifier) : 'not given', inline: true },
    { name: 'Suggested position', value: posRaw ? '#' + posRaw : 'not given', inline: true },
    { name: 'Verification video', value: video.slice(0, 1000), inline: false }
  ];
  if (notes) fields.push({ name: 'Notes', value: safe(notes), inline: false });

  // build the new level file and the updated list order
  const ORDER = DATA.order.slice();
  const base = slugify(name);
  let slug = base, n = 2;
  while (ORDER.includes(slug)) slug = base + '-' + (n++);
  const pos = posRaw ? Math.min(Math.max(Number(posRaw), 1), ORDER.length + 1) : ORDER.length + 1;
  const newOrder = ORDER.slice();
  newOrder.splice(pos - 1, 0, slug);
  const newLevel = {
    id: idRaw ? Number(idRaw) : '',
    name: name,
    author: creator,
    creators: [],
    verifier: verifier,
    verification: video,
    percentToQualify: percent,
    password: '',
    records: []
  };
  const levelText = JSON.stringify(newLevel, null, 4) + '\n';
  const listText = JSON.stringify(newOrder, null, 4) + '\n';
  $('l-download').onclick = () => { downloadText(slug + '.json', levelText); downloadText('_list.json', listText); };

  const showDone = () => {
    $('level-form').style.display = 'none';
    $('level-done').classList.add('show');
  };
  const fieldsOut = fields.concat([{ name: 'Attached', value: 'Add ' + slug + '.json to data/, and replace data/_list.json with the attached list (new position #' + pos + ').', inline: false }]);
  if (!DISCORD_WEBHOOK) { downloadText(slug + '.json', levelText); downloadText('_list.json', listText); showDone(); return; }
  postToDiscord({ title: 'New level suggestion: ' + safe(name), fields: fieldsOut }, showDone,
    msg => { $('l-err').textContent = msg; },
    [{ name: slug + '.json', text: levelText }, { name: '_list.json', text: listText }]);
  if (!DISCORD_WEBHOOK) { /* without a webhook, the files still download for the submitter */ }
});
$('l-again').addEventListener('click', openLevel);

/* ---------- ROUTING & VIEWS ---------- */
function showView(name) {
  ['list', 'detail', 'leaderboard', 'player', 'roulette'].forEach(v => {
    const el = $('view-' + v);
    if (el) el.classList.toggle('hidden', v !== name);
  });
  // restart entrance animation on the newly shown view
  const el = $('view-' + name);
  el.classList.remove('view'); void el.offsetWidth; el.classList.add('view');
  const tab = name === 'detail' ? 'list' : name === 'player' ? 'leaderboard' : name;
  document.querySelectorAll('.tab-link').forEach(a => a.classList.toggle('active', a.dataset.tab === tab));
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function route() {
  const h = location.hash.replace(/^#/, '') || 'list';
  const [head, arg] = h.split('/');
  if (head === 'level') return renderLevel(Number(arg));
  if (head === 'player') return renderPlayer(arg || '');
  if (head === 'leaderboard') { renderLeaderboard(); return showView('leaderboard'); }
  if (head === 'roulette') return showView('roulette');
  renderList($('search').value);
  showView('list');
}

$('search').addEventListener('input', e => renderList(e.target.value));
window.addEventListener('hashchange', route);

/* ---------- sidebar ---------- */
function renderSidebar() {
  const totalRecords = LEVELS.reduce((s, l) => s + l.records.length, 0);
  const top = PLAYERS[0];
  $('side-stats-body').innerHTML = `
    <p>${plural(LEVELS.length, 'level')} on the list</p>
    <p>${plural(totalRecords, 'record')} submitted</p>
    <p>${plural(PLAYERS.length, 'player')}</p>
    ${top ? `<p>Top player: <a href="#player/${encodeURIComponent(top.name)}"><b>${esc(top.name)}</b></a> (${top.total} pts)</p>` : ''}`;
  $('editors').innerHTML = EDITORS.map((e, i) =>
    `<li style="padding:6px 0; transition: transform .25s, color .25s; cursor:default; animation: rowIn .45s ${i*0.05}s both" onmouseover="this.style.transform='translateX(4px)';this.style.color='#0881c6'" onmouseout="this.style.transform='';this.style.color=''">
       <b style="text-transform:capitalize">${esc(e.role)}</b> &middot; ${esc(e.name)}</li>`).join('');
}

renderSidebar();
route();
</script>
</body>
</html>
'''

discord_btn = ('<a class="nav-item nav-button hover white" href="%s" target="_blank" rel="noopener" aria-label="Discord"><i class="fab fa-discord"></i></a>' % DISCORD_URL) if DISCORD_URL else ''
out = HTML.replace('const DATA = __DATA__;', 'const DATA = __DATA__;\nconst PLAYER_FLAGS = ' + json.dumps(PLAYER_FLAGS) + ';\nconst DISCORD_WEBHOOK = ' + json.dumps(DISCORD_WEBHOOK) + ';\nconst STAFF_ROLE_ID = ' + json.dumps(STAFF_ROLE_ID) + ';', 1)
out = out.replace('__DATA__', DATA).replace('__GITHUB_REPO__', GITHUB_REPO).replace('__DISCORD__', discord_btn)
out = out.replace('__GITHUB_REPO__', GITHUB_REPO).replace('__DISCORD__', discord_btn)
if MODE == 'ratedplus':
    out = out.replace('</style>', open(os.path.join(HERE, 'dark_theme.css')).read() + '\n</style>', 1)
    out = out.replace('<title>FlamewallDL</title>', '<title>Rated+ · FlamewallDL</title>', 1)
    out = out.replace('aria-label="Home">FlamewallDL</a>', 'aria-label="Home">Rated+</a>', 1)
    extra = '<a href="index.html" class="nav-item hover white">Main list</a>'
else:
    extra = '<a href="ratedplus.html" class="nav-item hover white">Rated+</a>'
out = out.replace('__EXTRA_NAV__', extra)
open(os.path.join(HERE, OUT_NAME), 'w', encoding='utf-8').write(out)
print('levels:', len(levels), 'bytes:', len(out))
