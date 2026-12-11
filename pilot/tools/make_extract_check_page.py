"""Build the page where the student checks every row the extraction agent wrote.

Usage (from the repo folder), after gates.py has run on each paper:
    python3 -I pilot/tools/make_extract_check_page.py v2
    python3 -I pilot/tools/make_extract_check_page.py v2_set2    a later test set (studies listed in pilot/eval/extract_v2_set2_studies.txt)
    python3 -I pilot/tools/make_extract_check_page.py v3_set3_rest   the rows of that set NOT in its committed sample
The "_rest" page (added 2026-12-10) completes a test set so that every extracted field of its studies is checked
(CLAUDE.md 1.8): it shows every row that is not in extract_sample_<label>_seed*.csv, and its answers are kept apart
(own browser key, own export extract_check_<label>_rest.csv).
Reads every pilot/out/<study_id>_<version>_gated.csv and writes pilot/out/extract_check_page_<version>.html.
If pilot/eval/extract_sample_<version>_seed<seed>.csv exists (draw_extract_sample.py), only the sampled rows are
to be checked: they are shown first and counted; the export holds the sampled rows and any other row judged.

One row at a time: the agent's value, unit, case, page (a link opens the PDF on that page), quote, evidence,
note and gate results. The student gives one verdict from the list in make_check_sheet.py (the same list that
evaluate.py counts), the right value if it is wrong, and a note ("Rule gap: ..." marks a gap in the rules,
student's decision 2026-11-30). Items the agent missed completely are added per paper with "+ 漏掉的项".
Export CSV writes extract_check_<version>.csv; then import_extract_check.py turns it into the check sheets
pilot/eval/<study_id>_<version>_check.csv that evaluate.py reads. Not blind: the student sees the agent's
answer. Answers stay in the browser (localStorage) until exported.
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
SHOW = ["field", "case", "value", "value_low", "value_high", "unit_printed", "unit", "pdf_page", "source_loc",
        "quote", "evidence", "check_status", "gate_notes", "note"]

VERDICTS = [
    ("correct", "Y · 对", "数值（或类别）、单位、情景、页码都对"),
    ("wrong_value", "数值错", "数字或类别错了"),
    ("wrong_unit", "单位错", "单位错了"),
    ("wrong_case", "情景错", "数是对的，但属于另一个情景或方案"),
    ("wrong_location", "位置错", "数对，但页码或表格写错了"),
    ("not_supported", "引用不支持", "引用的原话不能支持这个值（inferred 行：推断错了）"),
    ("should_be_not_reported", "应为未报告", "论文没给这个值，agent 应该写 not_reported"),
    ("should_be_reported", "其实有报告", "agent 写了 not_reported，但论文里有"),
]

GUIDE = """
<h2>怎么判</h2>
<ul>
__VERDICTS__
</ul>
<p>按<b>生成这一行的 prompt 版本</b>（这里是 __VERSION__，见 <code>pilot/agent/prompt_extract___VERSION__.md</code>）的规则判断。
规则没写清楚、agent 的选择也说得通：照常给判断，在备注里写 <b>Rule gap:</b> 加上缺口。规则写了但 agent 没做到，仍然算错。</p>
<p>判错时，在"正确的值"里写原文真正的值和位置（例如 <i>63.01 USD/m2, p. 6 Table 4</i>）。</p>
<p>agent <b>完全漏掉</b>的项（比如漏了一个情景的成本）：点 <b>+ 漏掉的项</b>，填字段、情景和正确的值。</p>
<p class="warn">module_cost 只算<b>出厂制造成本</b>；MSP、售价、系统成本、LCOE 都不算。只算论文<b>自己</b>的值。</p>
"""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Extraction check __VERSION__</title>
__STYLE__
<style>
.box { background:var(--chip); border-radius:8px; padding:10px 12px; margin:10px 0; font-size:15px; }
.box b { display:block; }
.q { font-style:italic; }
.fail { color:var(--n); font-weight:650; }
.ok { color:var(--y); }
.big { font-size:20px; font-weight:650; }
.vgrid { display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px; margin:8px 0; }
.vgrid button { padding:10px 8px; border-radius:10px; border:1px solid var(--line); background:var(--card); color:var(--text); font:inherit; cursor:pointer; }
.vgrid button.on { background:var(--n); color:#fff; border-color:var(--n); }
.vgrid button.on[data-v="correct"] { background:var(--y); border-color:var(--y); }
input[type=text], select { font:inherit; padding:6px 8px; border-radius:8px; border:1px solid var(--line); background:var(--card); color:var(--text); width:100%; box-sizing:border-box; }
#fix { display:none; margin:8px 0; }
#fix.show { display:block; }
#missed-form { display:none; margin:8px 0; gap:8px; }
#missed-form.show { display:grid; }
.missed-list { font-size:14px; color:var(--muted); }
</style>
</head>
<body>
<header>
  <h1>Extraction check &middot; prompt __VERSION__</h1>
  <div class="bar"><div id="bar"></div></div>
  <span id="count">0/0</span>
  <select id="filter" style="width:auto"><option value="sample">要检查的行（抽样）</option><option value="all">全部行</option><option value="module_cost">只看 module_cost</option><option value="hc">只看需人工检查</option><option value="todo">只看还没判的</option></select>
  <select id="jump" style="width:auto"></select>
  <button id="btn-criteria">怎么判</button>
  <button id="btn-export">Export CSV</button>
</header>
<main>
  <section class="criteria" id="criteria">__GUIDE__</section>
  <div class="card">
    <div class="meta" id="meta"></div>
    <p class="title" id="title"></p>
    <div class="box"><b>字段 · 情景</b><span id="fieldcase"></span></div>
    <div class="box"><b>Agent 提取的值</b><span class="big" id="value"></span></div>
    <div class="box"><b>位置和引用</b><span id="where"></span></div>
    <div class="box"><b>Agent 备注</b><span id="note-agent"></span></div>
    <div class="box"><b>关卡（代码检查）</b><span id="gates"></span></div>
    <p><b>这一行对吗？</b>（打开 PDF 核对后再选）</p>
    <div class="vgrid" id="verdicts"></div>
    <div id="fix">正确的值（和位置）：<input type="text" id="correct" placeholder="例如 63.01 USD/m2, p. 6 Table 4"></div>
    <textarea id="snote" placeholder="备注（可不填）；规则缺口写 Rule gap: ..."></textarea>
    <div class="nav">
      <button id="prev">&larr; Previous</button>
      <button id="add-missed">+ 漏掉的项</button>
      <button id="next">Next &rarr;</button>
    </div>
    <div id="missed-form">
      <select id="m-field"></select>
      <input type="text" id="m-case" placeholder="情景 case（例如 Seq E, median）">
      <input type="text" id="m-value" placeholder="正确的值、单位和位置（例如 37 USD/m2, p. 6 Table 4）">
      <button id="m-save">保存漏掉的项</button>
    </div>
    <div class="missed-list" id="missed-list"></div>
  </div>
</main>
<footer><kbd>Y</kbd> correct &nbsp; <kbd>&larr;</kbd> <kbd>&rarr;</kbd> move. Answers stay in this browser until you export.</footer>
<script id="data" type="application/json">__DATA__</script>
<script id="verdict-data" type="application/json">__VERDICT_DATA__</script>
<script id="field-data" type="application/json">__FIELD_DATA__</script>
<script>
const ROWS = JSON.parse(document.getElementById("data").textContent);
const VERDICTS = JSON.parse(document.getElementById("verdict-data").textContent);
const FIELDS = JSON.parse(document.getElementById("field-data").textContent);
const VERSION = "__VERSION__", KEY = "extract-check-" + VERSION;
let store = { rows: {}, missed: {} };
try { store = Object.assign(store, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}
let i = 0, view = ROWS.map((_, n) => n).filter(n => ROWS[n].in_sample);
const $ = id => document.getElementById(id);
function save() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} }
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
function key(r) { return r.study_id + "#" + r.row_id; }
const TODO = ROWS.filter(r => r.in_sample);
function done() { return TODO.filter(r => (store.rows[key(r)] || {}).verdict).length; }
VERDICTS.forEach(([v, label, help]) => {
  const b = document.createElement("button"); b.dataset.v = v; b.title = help; b.textContent = label;
  b.onclick = () => { setField("verdict", v); show(); }; $("verdicts").appendChild(b); });
FIELDS.forEach(f => { const o = document.createElement("option"); o.value = o.textContent = f; $("m-field").appendChild(o); });
const studies = [...new Set(ROWS.map(r => r.study_id))];
studies.forEach(s => { const o = document.createElement("option"); o.value = s; o.textContent = "跳到 " + s; $("jump").appendChild(o); });
function applyFilter() {
  const f = $("filter").value, cur = ROWS[view[i]];
  view = ROWS.map((_, n) => n).filter(n => { const r = ROWS[n];
    return (f === "sample" && r.in_sample) || f === "all" || (f === "module_cost" && r.field === "module_cost") || (f === "hc" && r.check_status === "needs_human_check")
      || (f === "todo" && r.in_sample && !(store.rows[key(r)] || {}).verdict); });
  if (!view.length) { alert("没有符合的行"); $("filter").value = "all"; return applyFilter(); }
  const k = view.indexOf(ROWS.indexOf(cur)); i = k >= 0 ? k : 0; show(); }
$("filter").onchange = applyFilter;
$("jump").onchange = e => { const k = view.findIndex(n => ROWS[n].study_id === e.target.value); if (k >= 0) { i = k; show(); } else alert("这个筛选下没有这篇的行"); };
function show() {
  const r = ROWS[view[i]], a = store.rows[key(r)] || {};
  const n = ROWS.filter(x => x.study_id === r.study_id), k = n.indexOf(r) + 1;
  $("meta").textContent = `${r.in_sample ? "" : "（不在抽样里）"}Row ${i + 1} of ${view.length} (筛选) · ${r.study_id} row ${k} of ${n.length} · ${r.doi}`;
  $("title").textContent = r.short_title;
  $("jump").value = r.study_id;
  $("fieldcase").innerHTML = `<b style="display:inline">${esc(r.field)}</b> · ${esc(r.case)}`;
  let v = r.value === "" ? "(空)" : r.value;
  if (r.value_low || r.value_high) v += `  [${r.value_low} – ${r.value_high}]`;
  $("value").textContent = v + (r.unit ? "  " + r.unit : "") + (r.unit_printed && r.unit_printed !== r.unit ? `  (印的是 ${r.unit_printed})` : "");
  const link = r.pdf_page ? `<a target="_blank" href="${esc(r.pdf)}#page=${esc(r.pdf_page)}">PDF 第 ${esc(r.pdf_page)} 页</a>` : "无页码";
  $("where").innerHTML = `${link} · ${esc(r.source_loc)} · evidence: ${esc(r.evidence)}<br><span class="q">${esc(r.quote) || "(无引用)"}</span>`;
  $("note-agent").textContent = r.note || "—";
  $("gates").innerHTML = r.check_status === "needs_human_check"
    ? `<span class="fail">需要人工检查：${esc(r.gate_notes) || "agent 自己标的（见备注）"}</span>` : '<span class="ok">全部通过</span>';
  document.querySelectorAll("#verdicts button").forEach(b => b.classList.toggle("on", b.dataset.v === a.verdict));
  $("fix").classList.toggle("show", !!a.verdict && a.verdict !== "correct");
  $("correct").value = a.correct_value || "";
  $("snote").value = a.note || "";
  const m = store.missed[r.study_id] || [];
  $("missed-list").innerHTML = m.length ? `${esc(r.study_id)} 漏掉的项：` + m.map((x, j) =>
    `<br>${j + 1}. ${esc(x.field)} · ${esc(x.case)} · ${esc(x.correct_value)} <a href="#" data-j="${j}">删除</a>`).join("") : "";
  $("missed-list").querySelectorAll("a").forEach(el => el.onclick = e => { e.preventDefault();
    store.missed[r.study_id].splice(+el.dataset.j, 1); save(); show(); });
  $("count").textContent = `${done()}/${TODO.length}`;
  $("bar").style.width = (100 * done() / TODO.length) + "%";
}
function setField(k, v) { const id = key(ROWS[view[i]]); store.rows[id] = { ...(store.rows[id] || {}), [k]: v, at: new Date().toISOString() }; save(); }
$("correct").oninput = e => setField("correct_value", e.target.value);
$("snote").oninput = e => setField("note", e.target.value);
$("prev").onclick = () => { if (i > 0) { i--; show(); } };
$("next").onclick = () => { if (i < view.length - 1) { i++; show(); } };
$("btn-criteria").onclick = () => $("criteria").classList.toggle("show");
$("add-missed").onclick = () => $("missed-form").classList.toggle("show");
$("m-save").onclick = () => {
  const s = ROWS[view[i]].study_id, x = { field: $("m-field").value, case: $("m-case").value.trim(), correct_value: $("m-value").value.trim() };
  if (!x.correct_value) { alert("请填正确的值"); return; }
  (store.missed[s] = store.missed[s] || []).push(x); save();
  $("m-case").value = ""; $("m-value").value = ""; $("missed-form").classList.remove("show"); show(); };
document.addEventListener("keydown", e => {
  if (["TEXTAREA", "INPUT", "SELECT"].includes(e.target.tagName)) return;
  if (e.key.toLowerCase() === "y") { setField("verdict", "correct"); show(); }
  else if (e.key === "ArrowRight") $("next").click(); else if (e.key === "ArrowLeft") $("prev").click();
});
function cell(s) { s = String(s == null ? "" : s); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
$("btn-export").onclick = () => {
  const missing = TODO.length - done();
  if (missing && !confirm(`${missing} rows are not checked yet. Export anyway?`)) return;
  const bad = ROWS.filter(r => { const a = store.rows[key(r)] || {}; return a.verdict && a.verdict !== "correct" && !a.correct_value; });
  if (bad.length && !confirm(`${bad.length} rows are marked wrong without the right value. Export anyway?`)) return;
  const cols = ["row_id", "study_id", "field", "case", "value", "value_low", "value_high", "unit", "pdf_page",
                "source_loc", "quote", "evidence", "check_status", "gate_notes", "student_verdict", "correct_value",
                "student_note", "checked_at"];
  const lines = [cols.join(",")];
  ROWS.forEach(r => { const a = store.rows[key(r)] || {};
    if (!r.in_sample && !a.verdict) return;
    lines.push(cols.map(c => c === "student_verdict" ? a.verdict || "" : c === "correct_value" ? a.correct_value || ""
      : c === "student_note" ? a.note || "" : c === "checked_at" ? a.at || "" : r[c]).map(cell).join(",")); });
  studies.forEach(s => (store.missed[s] || []).forEach((x, j) => {
    const row = { row_id: "missed-" + (j + 1), study_id: s, field: x.field, case: x.case, student_verdict: "missed", correct_value: x.correct_value };
    lines.push(cols.map(c => row[c] || "").map(cell).join(",")); }));
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], { type: "text/csv" }));
  link.download = `extract_check_${VERSION}.csv`; document.body.appendChild(link); link.click(); link.remove();
};
show();
</script>
</body>
</html>
"""


def build_rows(label):
    rest = label.endswith("_rest")
    base = label[: -len("_rest")] if rest else label
    version = base.split("_set")[0]
    studies = None
    if "_set" in base:
        studies = {x.strip() for x in open(PILOT / "eval" / f"extract_{base}_studies.txt", encoding="utf-8") if x.strip()}
    sample = None
    found = sorted((PILOT / "eval").glob(f"extract_sample_{base}_seed*.csv"))
    if found:
        sample = {(r["study_id"], int(r["row_id"])) for r in csv.DictReader(open(found[-1], encoding="utf-8"))}
    elif rest:
        sys.exit(f"no committed sample for {base}: nothing to complete")
    papers = {r["study_id"]: r for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    rows = []
    for gated in sorted(g for g in (PILOT / "out").glob(f"*_{version}_gated.csv")
                        if version.startswith("stack_") or "_stack_" not in g.name):  # keep stack rows apart
        if studies is not None and gated.name[: -len(f"_{version}_gated.csv")] not in studies:
            continue
        for n, r in enumerate(csv.DictReader(open(gated, encoding="utf-8")), start=1):
            p = papers[r["study_id"]]
            rows.append({"row_id": n, "in_sample": sample is None or (((r["study_id"], n) in sample) != rest), "study_id": r["study_id"], "doi": p["doi"], "short_title": p["short_title"],
                         "pdf": "../" + p["fulltext_file"], **{k: r.get(k, "") for k in SHOW}})
    return rows


def main(argv):
    if len(argv) != 2 or not re.fullmatch(r"(stack_)?v\d+(_set\d+(_rest)?)?", argv[1]):
        sys.exit(__doc__)
    version = argv[1]  # the label; the prompt version is the part before "_set"
    rows = build_rows(version)
    if not rows:
        sys.exit(f"no pilot/out/*_{version}_gated.csv found")
    stack = version.startswith("stack_")   # device-stack rows (prompt_stack_v1.md), added 2026-12-11
    fields_csv = PILOT / "agent" / ("stack_fields.csv" if stack else "fields.csv")
    fields = [r["field"] for r in csv.DictReader(open(fields_csv, encoding="utf-8"))]
    prompt_name = f"prompt_{version.split('_set')[0]}.md" if stack else f"prompt_extract_{version.split('_set')[0]}.md"
    guide = (GUIDE.replace("prompt_extract___VERSION__.md", prompt_name)
             .replace("__VERDICTS__", "\n".join(f"<li><b>{label}</b>（{v}）：{help}</li>" for v, label, help in VERDICTS))
             .replace("__VERSION__", version))
    dump = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    page = (PAGE.replace("__STYLE__", STYLE).replace("__GUIDE__", guide).replace("__VERSION__", version)
            .replace("__DATA__", dump(rows)).replace("__VERDICT_DATA__", dump(VERDICTS))
            .replace("__FIELD_DATA__", dump(fields)))
    out = PILOT / "out" / f"extract_check_page_{version}.html"
    out.write_text(page, encoding="utf-8")
    print(f"{len(rows)} rows from {len({r['study_id'] for r in rows})} papers -> {out}")


if __name__ == "__main__":
    main(sys.argv)
