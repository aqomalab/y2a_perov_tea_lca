"""Build the student's blind screening check page from a drawn sample.

Usage (from the repo folder):
    python3 -I pilot/tools/make_screen_check_page.py pilot/screening/sample_seed20261202.csv
Writes pilot/screening/check_page_seed20261202.html: one self-contained page (no internet needed) that shows
one record at a time (title, year, type, abstract) with buttons Y (include), N (exclude), U (unclear), a note
box, the criteria, and "Export CSV". It holds no agent decisions, so the check stays blind.
Answers are kept in the browser while you work; Export CSV saves them as screen_check_seed<seed>.csv.
"""
import csv
import html
import json
import re
import sys
from pathlib import Path

CRITERIA = """
<h2>The question (CLAUDE.md A11)</h2>
<p><b>Did this paper itself calculate what it costs to make a perovskite solar cell or module (factory-gate
cost), with a number?</b><br>这篇论文有没有自己算出"做一块钙钛矿电池或组件要花多少钱"（出厂成本），并给出数字？</p>
<ol>
<li><b>Perovskite solar cells?</b> No (silicon only, perovskite LED, catalyst, detector) &rarr; <b>N</b>.
Perovskite tandems count. 不是钙钛矿光伏 &rarr; N；叠层也算。</li>
<li><b>Own study, not a review?</b> Review, perspective, book chapter &rarr; <b>N</b>. 综述 &rarr; N。</li>
<li><b>Own manufacturing cost?</b>
<ul>
<li>Own cost model, cost per m2 or per W &rarr; <b>Y</b> 自己算了成本 &rarr; Y</li>
<li>Only says a material is "low-cost" &rarr; <b>N</b> 只说便宜，没算 &rarr; N</li>
<li>Only carbon (LCA), no cost &rarr; <b>N</b> 只算碳排放 &rarr; N</li>
<li>Only system cost or LCOE, module cost taken from elsewhere &rarr; <b>N</b> 只有 LCOE，组件成本是别处拿的 &rarr; N</li>
<li>LCOE <i>and</i> its own module cost model &rarr; <b>Y</b> (we use only the factory-gate cost)</li>
<li>Cannot tell from the abstract, or no abstract and the title does not settle it &rarr; <b>U</b></li>
</ul></li>
</ol>
<p class="warn"><b>When in doubt, choose U, never N.</b> U goes on to the full-text check; N is never looked at
again. 拿不准就选 U，不要选 N。</p>
"""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Screening Check</title>
<style>
:root { --bg:#f7f7f5; --card:#ffffff; --text:#1d1d1f; --muted:#6b6b70; --line:#dcdcd8; --accent:#2f5bd3;
  --y:#1f8a4c; --n:#b3261e; --u:#9a6b00; --chip:#eef0f4; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#161618; --card:#1f1f22;
  --text:#ececef; --muted:#a0a0a8; --line:#36363b; --accent:#7aa2ff; --y:#4cc27e; --n:#ff7b72; --u:#e0b545;
  --chip:#2a2a30; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--text); font:16px/1.55 -apple-system, "Segoe UI", sans-serif; }
header { position:sticky; top:0; background:var(--card); border-bottom:1px solid var(--line); padding:10px 16px;
  display:flex; gap:12px; align-items:center; flex-wrap:wrap; z-index:2; }
header h1 { font-size:17px; margin:0; flex:1 1 auto; }
.bar { flex:1 1 160px; height:6px; background:var(--chip); border-radius:3px; overflow:hidden; }
.bar > div { height:100%; background:var(--accent); width:0; }
button { font:inherit; border:1px solid var(--line); background:var(--card); color:var(--text); border-radius:8px;
  padding:6px 12px; cursor:pointer; }
button:hover { border-color:var(--accent); }
main { max-width:860px; margin:0 auto; padding:16px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px; }
.meta { color:var(--muted); font-size:14px; margin-bottom:6px; }
.title { font-size:19px; font-weight:650; margin:0 0 10px; }
.abstract { white-space:pre-wrap; border-left:3px solid var(--line); padding-left:12px; }
.none { color:var(--muted); font-style:italic; }
.choices { display:flex; gap:10px; margin:18px 0 10px; flex-wrap:wrap; }
.choices button { flex:1 1 150px; padding:12px; font-weight:650; }
.choices button.on.y { background:var(--y); color:#fff; border-color:var(--y); }
.choices button.on.n { background:var(--n); color:#fff; border-color:var(--n); }
.choices button.on.u { background:var(--u); color:#fff; border-color:var(--u); }
textarea { width:100%; font:inherit; border:1px solid var(--line); border-radius:8px; padding:8px;
  background:var(--bg); color:var(--text); min-height:44px; }
.nav { display:flex; justify-content:space-between; margin-top:12px; gap:8px; flex-wrap:wrap; }
.criteria { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:4px 20px 12px;
  margin-bottom:14px; display:none; }
.criteria.show { display:block; }
.criteria h2 { font-size:16px; }
.warn { background:var(--chip); padding:8px 10px; border-radius:8px; }
footer { color:var(--muted); font-size:13px; text-align:center; padding:12px 16px 24px; }
kbd { background:var(--chip); border:1px solid var(--line); border-radius:4px; padding:0 5px; font-size:12px; }
</style>
</head>
<body>
<header>
  <h1>Screening check (blind) &middot; seed __SEED__</h1>
  <div class="bar"><div id="bar"></div></div>
  <span id="count">0/0</span>
  <button id="btn-criteria">Criteria 标准</button>
  <button id="btn-export">Export CSV</button>
</header>
<main>
  <section class="criteria" id="criteria">__CRITERIA__</section>
  <div class="card">
    <div class="meta" id="meta"></div>
    <p class="title" id="title"></p>
    <div id="abstract"></div>
    <div class="choices">
      <button class="y" data-v="include">Y &middot; include 纳入</button>
      <button class="n" data-v="exclude">N &middot; exclude 排除</button>
      <button class="u" data-v="unclear">U &middot; unclear 待定</button>
    </div>
    <textarea id="note" placeholder="Note (optional): why, or what made it hard 备注（可不填）"></textarea>
    <div class="nav">
      <button id="prev">&larr; Previous</button>
      <button id="next-open">First unanswered</button>
      <button id="next">Next &rarr;</button>
    </div>
  </div>
</main>
<footer><kbd>Y</kbd> include &nbsp; <kbd>N</kbd> exclude &nbsp; <kbd>U</kbd> unclear &nbsp;
  <kbd>&larr;</kbd> <kbd>&rarr;</kbd> move &nbsp; <kbd>?</kbd> criteria. Answers stay in this browser until you
  export. The agent's decisions are not in this page.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const RECORDS = JSON.parse(document.getElementById("data").textContent);
const SEED = "__SEED__";
const KEY = "screen-check-" + SEED;
let answers = {};
try { answers = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { answers = {}; }
let i = 0;
const $ = id => document.getElementById(id);
function save() { try { localStorage.setItem(KEY, JSON.stringify(answers)); } catch (e) {} }
function done() { return RECORDS.filter(r => answers[r.record_id] && answers[r.record_id].decision).length; }
function show() {
  const r = RECORDS[i], a = answers[r.record_id] || {};
  $("meta").textContent = `Record ${i + 1} of ${RECORDS.length} · ${r.record_id} · ${r.year || "year ?"} · ${r.type || ""}`;
  $("title").textContent = r.title || "(no title)";
  const ab = $("abstract");
  if (r.abstract) { ab.className = "abstract"; ab.textContent = r.abstract; }
  else { ab.className = "none"; ab.textContent = "No abstract. Judge from the title; if the title does not settle it, choose U. 没有摘要：看标题，定不了就选 U。"; }
  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", b.dataset.v === a.decision));
  $("note").value = a.note || "";
  const n = done();
  $("count").textContent = `${n}/${RECORDS.length}`;
  $("bar").style.width = (100 * n / RECORDS.length) + "%";
}
function choose(v) {
  const r = RECORDS[i];
  answers[r.record_id] = { ...(answers[r.record_id] || {}), decision: v, at: new Date().toISOString() };
  save(); show();
  const at = i;  // move on only if still on the same record (a quick double press must not skip one)
  setTimeout(() => { if (i === at && i < RECORDS.length - 1) { i++; show(); } }, 250);
}
document.querySelectorAll(".choices button").forEach(b => b.addEventListener("click", () => choose(b.dataset.v)));
$("note").addEventListener("input", e => {
  const r = RECORDS[i];
  answers[r.record_id] = { ...(answers[r.record_id] || {}), note: e.target.value }; save();
});
$("prev").onclick = () => { if (i > 0) { i--; show(); } };
$("next").onclick = () => { if (i < RECORDS.length - 1) { i++; show(); } };
$("next-open").onclick = () => {
  const k = RECORDS.findIndex(r => !(answers[r.record_id] && answers[r.record_id].decision));
  if (k >= 0) { i = k; show(); } else { alert("All records are answered. Click Export CSV."); }
};
$("btn-criteria").onclick = () => $("criteria").classList.toggle("show");
document.addEventListener("keydown", e => {
  if (e.target.tagName === "TEXTAREA") return;
  const k = e.key.toLowerCase();
  if (k === "y") choose("include"); else if (k === "n") choose("exclude"); else if (k === "u") choose("unclear");
  else if (e.key === "ArrowRight") $("next").click(); else if (e.key === "ArrowLeft") $("prev").click();
  else if (e.key === "?") $("btn-criteria").click();
});
function csvCell(s) { s = String(s == null ? "" : s); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
$("btn-export").onclick = () => {
  const missing = RECORDS.length - done();
  if (missing && !confirm(`${missing} records are not answered yet. Export anyway?`)) return;
  const lines = ["record_id,student_decision,student_note,answered_at"];
  RECORDS.forEach(r => { const a = answers[r.record_id] || {};
    lines.push([r.record_id, a.decision || "", a.note || "", a.at || ""].map(csvCell).join(",")); });
  const blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob); link.download = `screen_check_seed${SEED}.csv`;
  document.body.appendChild(link); link.click(); link.remove();
};
show();
</script>
</body>
</html>
"""


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    sample = Path(argv[1])
    m = re.search(r"seed(\d+)", sample.name)
    if not m:
        sys.exit("the sample file name must contain seed<number>")
    seed = m.group(1)
    rows = list(csv.DictReader(open(sample, encoding="utf-8")))
    keep = ["record_id", "title", "year", "type", "abstract"]
    data = json.dumps([{k: r.get(k, "") for k in keep} for r in rows], ensure_ascii=False)
    data = data.replace("</", "<\\/")  # a "</script>" inside an abstract must not end the script block
    page = PAGE.replace("__CRITERIA__", CRITERIA).replace("__SEED__", html.escape(seed)).replace("__DATA__", data)
    out = sample.with_name(f"check_page_seed{seed}.html")
    out.write_text(page, encoding="utf-8")
    print(f"{len(rows)} records -> {out}")


if __name__ == "__main__":
    main(sys.argv)
