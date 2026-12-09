"""Build the page where the student checks every full-text decision of the agent.

Usage (from the repo folder), after fulltext_gates.py:
    python3 -I pilot/tools/make_fulltext_check_page.py pilot/fulltext_screening/fulltext_v1.csv
Writes pilot/fulltext_screening/check_page_v1.html. For each paper it shows the agent's decision, reason and quotes,
each with a link that opens the PDF on that page, and the gate results. The student marks the decision correct or
wrong; if wrong, the student gives the right decision and code. Export CSV writes fulltext_check_<version>.csv.
This check is not blind (the student sees the agent's answer); that is said in the method. Answers stay in the
browser (localStorage) until exported.
"""
import csv
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import make_screen_check_page as check  # noqa: E402

PILOT = TOOLS.parent
STYLE = re.search(r"<style>.*?</style>", check.PAGE, re.S).group(0)

CRITERIA = """
<h2>Include 纳入（INC）</h2>
<p>论文<b>自己算出</b>了钙钛矿电池或组件的<b>制造成本数字</b>，带单位（例如 $/m2、$/W），可以是成本模型、材料和工艺成本、
最低可持续价格等。单结或含钙钛矿的叠层都算。</p>
<h2>Exclude 排除</h2>
<ul>
<li><b>E1</b> 不是钙钛矿光伏</li>
<li><b>E2</b> 是钙钛矿光伏，但没有自己算的制造成本数字（只说 low cost、只有 LCA、器件或材料研究）</li>
<li><b>E3</b> 综述，只汇总别人的成本</li>
<li><b>E4</b> 只有 LCOE、系统或项目成本，组件成本引用别人的</li>
<li><b>E5</b> 和另一篇是同一套成本数据（保留更完整的那篇）</li>
<li><b>E8</b> 不是论文</li>
</ul>
<p class="warn">我们算的是<b>出厂成本</b>，不是 LCOE。LCOE 论文只有自己建了组件成本模型才纳入。<br>
UNC（待定）= agent 判断不了，由你决定。</p>
"""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Full-text check __VERSION__</title>
__STYLE__
<style>
.box { background:var(--chip); border-radius:8px; padding:10px 12px; margin:10px 0; font-size:15px; }
.box b { display:block; }
.q { font-style:italic; }
.fail { color:var(--n); font-weight:650; }
.ok { color:var(--y); }
select { font:inherit; padding:6px; border-radius:8px; border:1px solid var(--line); background:var(--card); color:var(--text); }
#fix { display:none; margin:8px 0; gap:10px; flex-wrap:wrap; align-items:center; }
#fix.show { display:flex; }
</style>
</head>
<body>
<header>
  <h1>Full-text check &middot; prompt __VERSION__</h1>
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
    <p><a id="pdf" target="_blank">打开 PDF（第 1 页）</a></p>
    <div class="box"><b>Agent 的判断</b><span id="decision"></span></div>
    <div class="box"><b>理由和引用</b><span id="why"></span></div>
    <div class="box"><b>成本证据（点页码打开 PDF 那一页）</b><span id="evidence"></span></div>
    <div class="box"><b>关卡（代码检查）</b><span id="gates"></span></div>
    <p><b>Agent 的判断对吗？</b>（打开 PDF 核对后再选）</p>
    <div class="choices">
      <button class="y" data-v="correct">Y &middot; 对 correct</button>
      <button class="n" data-v="wrong">N &middot; 错 wrong</button>
    </div>
    <div id="fix">正确的应该是：
      <select id="final">
        <option value="">选择</option>
        <option>INC</option><option>E1</option><option>E2</option><option>E3</option>
        <option>E4</option><option>E5</option><option>E8</option>
      </select>
    </div>
    <textarea id="note" placeholder="Why (optional) 理由（可不填；判错时请写）"></textarea>
    <div class="nav">
      <button id="prev">&larr; Previous</button>
      <button id="next">Next &rarr;</button>
    </div>
  </div>
</main>
<footer><kbd>Y</kbd> correct &nbsp; <kbd>N</kbd> wrong &nbsp; <kbd>&larr;</kbd> <kbd>&rarr;</kbd> move.
  Answers stay in this browser until you export.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const ITEMS = JSON.parse(document.getElementById("data").textContent);
const VERSION = "__VERSION__", KEY = "fulltext-check-" + VERSION;
let answers = {};
try { answers = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { answers = {}; }
let i = 0;
const $ = id => document.getElementById(id);
function save() { try { localStorage.setItem(KEY, JSON.stringify(answers)); } catch (e) {} }
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
function pg(r, p) { return `<a target="_blank" href="${esc(r.pdf)}#page=${p}">PDF 第 ${p} 页</a>`; }
function done() { return ITEMS.filter(r => (answers[r.study_id] || {}).verdict).length; }
function show() {
  const r = ITEMS[i], a = answers[r.study_id] || {};
  $("meta").textContent = `Paper ${i + 1} of ${ITEMS.length} · ${r.study_id} · ${r.record_id} · ${r.doi}`;
  $("title").textContent = r.short_title;
  $("pdf").href = r.pdf + "#page=1";
  $("decision").innerHTML = `${esc(r.decision)} · <b style="display:inline">${esc(r.reason_code)}</b> · 基准 ${esc(r.cost_basis)} · 规模 ${esc(r.scale)} · 器件 ${esc(r.device)}`;
  $("why").innerHTML = `${esc(r.note)}<br>引用（${pg(r, r.page)}）：<span class="q">${esc(r.quote)}</span>`;
  $("evidence").innerHTML = r.cost_evidence.length ? r.cost_evidence.map((e, n) =>
    `${n + 1}. ${esc(e.what)}（${pg(r, e.page)}）<br><span class="q">${esc(e.quote)}</span>`).join("<br>") : "无（不是纳入）";
  $("gates").innerHTML = r.gate_notes ? `<span class="fail">没通过：${esc(r.gate_notes)}</span>` : '<span class="ok">全部通过</span>';
  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", b.dataset.v === a.verdict));
  $("fix").classList.toggle("show", a.verdict === "wrong");
  $("final").value = a.final_code || "";
  $("note").value = a.note || "";
  $("count").textContent = `${done()}/${ITEMS.length}`;
  $("bar").style.width = (100 * done() / ITEMS.length) + "%";
}
function setField(k, v) { const id = ITEMS[i].study_id; answers[id] = { ...(answers[id] || {}), [k]: v, at: new Date().toISOString() }; save(); }
document.querySelectorAll(".choices button").forEach(b => b.onclick = () => { setField("verdict", b.dataset.v); show(); });
$("final").onchange = e => setField("final_code", e.target.value);
$("note").oninput = e => setField("note", e.target.value);
$("prev").onclick = () => { if (i > 0) { i--; show(); } };
$("next").onclick = () => { if (i < ITEMS.length - 1) { i++; show(); } };
$("btn-criteria").onclick = () => $("criteria").classList.toggle("show");
document.addEventListener("keydown", e => {
  if (["TEXTAREA", "INPUT", "SELECT"].includes(e.target.tagName)) return;
  const k = e.key.toLowerCase();
  if (k === "y") { setField("verdict", "correct"); show(); } else if (k === "n") { setField("verdict", "wrong"); show(); }
  else if (e.key === "ArrowRight") $("next").click(); else if (e.key === "ArrowLeft") $("prev").click();
});
function cell(s) { s = String(s == null ? "" : s); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
$("btn-export").onclick = () => {
  const missing = ITEMS.length - done();
  if (missing && !confirm(`${missing} are not checked yet. Export anyway?`)) return;
  const bad = ITEMS.filter(r => (answers[r.study_id] || {}).verdict === "wrong" && !(answers[r.study_id] || {}).final_code);
  if (bad.length && !confirm(`${bad.map(r => r.study_id).join(", ")}: marked wrong without the right code. Export anyway?`)) return;
  const lines = ["study_id,record_id,agent_code,verdict,final_code,note,checked_at"];
  ITEMS.forEach(r => { const a = answers[r.study_id] || {};
    const final = a.verdict === "correct" ? r.reason_code : (a.final_code || "");
    lines.push([r.study_id, r.record_id, r.reason_code, a.verdict || "", final, a.note || "", a.at || ""].map(cell).join(",")); });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], { type: "text/csv" }));
  link.download = `fulltext_check_${VERSION}.csv`; document.body.appendChild(link); link.click(); link.remove();
};
show();
</script>
</body>
</html>
"""


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    gated = Path(argv[1])
    version = gated.stem.removeprefix("fulltext_")   # "v1", or "v1_batch2" for a second batch
    papers = {r["study_id"]: r for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    items = []
    for r in csv.DictReader(open(gated, encoding="utf-8")):
        raw = json.loads((gated.parent / f"agent_{version}" / f"{r['study_id']}.json").read_text(encoding="utf-8"))
        p = papers[r["study_id"]]
        items.append({**{k: r[k] for k in ["study_id", "record_id", "decision", "reason_code", "quote", "page",
                                            "note", "cost_basis", "scale", "device", "gate_notes"]},
                      "doi": p["doi"], "short_title": p["short_title"],
                      "pdf": "../" + p["fulltext_file"], "cost_evidence": raw.get("cost_evidence") or []})
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = (PAGE.replace("__STYLE__", STYLE).replace("__CRITERIA__", CRITERIA)
            .replace("__VERSION__", version).replace("__DATA__", data))
    out = gated.parent / f"check_page_{version}.html"
    out.write_text(page, encoding="utf-8")
    print(f"{len(items)} papers -> {out}")


if __name__ == "__main__":
    main(sys.argv)
