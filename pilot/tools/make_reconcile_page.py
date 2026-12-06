"""Build the page where the student settles each disagreement of the blind screening check.

Usage (from the repo folder), after screen_agreement.py:
    python3 -I pilot/tools/make_reconcile_page.py pilot/eval/screening_agreement_seed20261202.csv
Writes pilot/screening/reconcile_page_seed<seed>.html. For every record where the agent and the student
disagreed it shows the title and abstract, the agent's decision with its quote (marked in the abstract) and
reason, and the student's blind answer. The student picks the final decision (Y/N/U), ticks "the rule was
unclear" if so, and exports reconcile_seed<seed>.csv. The check is no longer blind here, on purpose.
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

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Screening Disagreements</title>
__STYLE__
<style>
.who { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:14px 0; }
.who div { background:var(--chip); border-radius:8px; padding:10px 12px; font-size:15px; }
.who b { display:block; }
mark { background:#ffe58a; color:#1d1d1f; border-radius:3px; }
label.rule { display:flex; gap:8px; align-items:center; margin:8px 0; }
</style>
</head>
<body>
<header>
  <h1>Screening disagreements &middot; seed __SEED__</h1>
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
    <div class="who">
      <div><b>Agent 的判断</b><span id="agent"></span></div>
      <div><b>你盲判时的判断</b><span id="student"></span></div>
    </div>
    <p><b>最终决定</b>（看完两边的理由后，由你定）：</p>
    <div class="choices">
      <button class="y" data-v="include">Y &middot; include 纳入</button>
      <button class="n" data-v="exclude">N &middot; exclude 排除</button>
      <button class="u" data-v="unclear">U &middot; unclear 待定</button>
    </div>
    <label class="rule"><input type="checkbox" id="rule"> 标准本身没写清楚（rule unclear）</label>
    <textarea id="note" placeholder="Why (optional) 理由（可不填）"></textarea>
    <div class="nav">
      <button id="prev">&larr; Previous</button>
      <button id="next">Next &rarr;</button>
    </div>
  </div>
</main>
<footer><kbd>Y</kbd> <kbd>N</kbd> <kbd>U</kbd> final decision &nbsp; <kbd>&larr;</kbd> <kbd>&rarr;</kbd> move.
  Answers stay in this browser until you export.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const ITEMS = JSON.parse(document.getElementById("data").textContent);
const SEED = "__SEED__", KEY = "screen-reconcile-" + SEED;
const NAMES = { include: "纳入 include", unclear: "待定 unclear", exclude: "排除 exclude" };
let answers = {};
try { answers = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { answers = {}; }
let i = 0;
const $ = id => document.getElementById(id);
function save() { try { localStorage.setItem(KEY, JSON.stringify(answers)); } catch (e) {} }
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
function marked(text, quote) {
  const t = esc(text), q = esc((quote || "").trim());
  const k = q ? t.toLowerCase().indexOf(q.toLowerCase()) : -1;
  return k < 0 ? t : t.slice(0, k) + "<mark>" + t.slice(k, k + q.length) + "</mark>" + t.slice(k + q.length);
}
function done() { return ITEMS.filter(r => answers[r.record_id] && answers[r.record_id].decision).length; }
function show() {
  const r = ITEMS[i], a = answers[r.record_id] || {};
  $("meta").textContent = `Disagreement ${i + 1} of ${ITEMS.length} · ${r.record_id} · ${r.year} · ${r.type}`;
  $("title").innerHTML = marked(r.title, r.agent_quote);
  const ab = $("abstract");
  if (r.abstract) { ab.className = "abstract"; ab.innerHTML = marked(r.abstract, r.agent_quote); }
  else { ab.className = "none"; ab.textContent = "No abstract (only the title)."; }
  $("agent").innerHTML = `${NAMES[r.agent_decision]} · ${esc(r.agent_code)}<br>理由：${esc(r.agent_note)}<br>引用：<i>${esc(r.agent_quote)}</i>`;
  $("student").textContent = NAMES[r.student_decision];
  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", b.dataset.v === a.decision));
  $("rule").checked = !!a.rule_unclear;
  $("note").value = a.note || "";
  $("count").textContent = `${done()}/${ITEMS.length}`;
  $("bar").style.width = (100 * done() / ITEMS.length) + "%";
}
function setField(k, v) { const id = ITEMS[i].record_id; answers[id] = { ...(answers[id] || {}), [k]: v, at: new Date().toISOString() }; save(); }
document.querySelectorAll(".choices button").forEach(b => b.onclick = () => { setField("decision", b.dataset.v); show(); });
$("rule").onchange = e => setField("rule_unclear", e.target.checked);
$("note").oninput = e => setField("note", e.target.value);
$("prev").onclick = () => { if (i > 0) { i--; show(); } };
$("next").onclick = () => { if (i < ITEMS.length - 1) { i++; show(); } };
$("btn-criteria").onclick = () => $("criteria").classList.toggle("show");
document.addEventListener("keydown", e => {
  if (e.target.tagName === "TEXTAREA" || e.target.tagName === "INPUT") return;
  const k = e.key.toLowerCase();
  if (k === "y") { setField("decision", "include"); show(); } else if (k === "n") { setField("decision", "exclude"); show(); }
  else if (k === "u") { setField("decision", "unclear"); show(); }
  else if (e.key === "ArrowRight") $("next").click(); else if (e.key === "ArrowLeft") $("prev").click();
});
function cell(s) { s = String(s == null ? "" : s); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
$("btn-export").onclick = () => {
  const missing = ITEMS.length - done();
  if (missing && !confirm(`${missing} are not decided yet. Export anyway?`)) return;
  const lines = ["record_id,final_decision,rule_unclear,note,decided_at"];
  ITEMS.forEach(r => { const a = answers[r.record_id] || {};
    lines.push([r.record_id, a.decision || "", a.rule_unclear ? "yes" : "", a.note || "", a.at || ""].map(cell).join(",")); });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], { type: "text/csv" }));
  link.download = `reconcile_seed${SEED}.csv`; document.body.appendChild(link); link.click(); link.remove();
};
show();
</script>
</body>
</html>
"""


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    agreement = Path(argv[1])
    seed = re.search(r"seed(\d+)", agreement.name).group(1)
    rows = [r for r in csv.DictReader(open(agreement, encoding="utf-8")) if r["same_3_class"] != "True"]
    agent = {r["record_id"]: r for r in csv.DictReader(open(PILOT / "screening" / "screening_v1.csv", encoding="utf-8"))}
    recs = {r["record_id"]: r for r in csv.DictReader(
        open(PILOT / "search" / "records_2026-12-01_2231_abstracts.csv", encoding="utf-8"))}
    items = [{"record_id": r["record_id"], "title": recs[r["record_id"]]["title"], "year": recs[r["record_id"]]["year"],
              "type": recs[r["record_id"]]["type"], "abstract": recs[r["record_id"]]["abstract"],
              "agent_decision": r["agent_decision"], "agent_code": r["agent_code"],
              "agent_quote": agent[r["record_id"]]["quote"], "agent_note": agent[r["record_id"]]["note"],
              "student_decision": r["student_decision"]} for r in rows]
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = (PAGE.replace("__STYLE__", STYLE).replace("__CRITERIA__", check.CRITERIA)
            .replace("__SEED__", seed).replace("__DATA__", data))
    out = PILOT / "screening" / f"reconcile_page_seed{seed}.html"
    out.write_text(page, encoding="utf-8")
    print(f"{len(items)} disagreements -> {out}")


if __name__ == "__main__":
    main(sys.argv)
