"""Build the page where the student checks every row the layer-swap agent wrote (and every new tool type).

Usage (from the repo folder):
    python3 -I pilot/tools/make_swap_check_page.py swap_v2 liang2020a arora2019a weerasinghe2024a remec2025a
    python3 -I pilot/tools/make_swap_check_page.py swap_v3 --label test rabhi2024a xiang2019a penacamargo2020a
(--label names a set of papers checked apart: page, answers and export get "<version>_<label>")
    python3 -I pilot/tools/make_swap_check_page.py swap_v4 --label fix1212 --rows zhang2024b:8-10 zhang2024b
(--rows shows only the listed rows, with their row numbers on the full page; "+" joins ranges: 8+10-11)
Reads pilot/out/<study_id>_<version>.csv (the gated swap table), <study_id>_<version>_new_tools.csv and
<study_id>_<version>_cost.csv; writes pilot/out/swap_check_page_<version>.html. Agent code (Claude), 2026-12-11.

One card per row: the decision (action, Chang step and item, new item), the numbers with units, flags, the
agent's reason, every source quote with a link to the PDF page, and the gate results. The student gives one
verdict per row and a note; per paper, decisions the agent missed are added as free text. "Export CSV" writes
swap_check_<version>.csv (study_id, row_no, verdict, correct_value, note). Not blind: the student sees the agent's
answer. Answers stay in the browser (localStorage) until exported; answers already in
pilot/eval/swap_check_<version>.csv are loaded as the starting answers. A paper counts as "all correct" when every row
is judged correct and no missed decision is added.
"""
import csv
import html
import json
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
OUT = PILOT / "out"

VERDICTS = [
    ("correct", "对", "决定、数值、单位、来源都对"),
    ("wrong_decision", "决定错", "这一步不该删 / 不该换 / 不该加，或者换错了工序"),
    ("wrong_value", "数值错", "用量、价格、范围或价格年份错了"),
    ("wrong_source", "来源不支持", "引文对不上这个数，或者来源不合适（例如实验室价格当工厂价格）"),
    ("wrong_unit", "单位错", "单位或换算错了"),
    ("unsure", "不确定", "要问 Havid 或查更多资料"),
]


def read(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def papers():
    return {r["study_id"]: r for r in read(PILOT / "papers.csv")}


def main(argv):
    version, sids = argv[1], argv[2:]
    only = {}   # --rows liang2020a:9-11,remec2025a:8+10-11 : show only these row numbers (row_no kept)
    if "--rows" in sids:
        i = sids.index("--rows")
        for part in sids[i + 1].split(","):
            sid, spec = part.split(":")
            for piece in spec.split("+"):
                a, _, b = piece.partition("-")
                only.setdefault(sid, set()).update(range(int(a), int(b or a) + 1))
        sids = sids[:i] + sids[i + 2:]
    tag = version
    if sids[:1] == ["--label"]:
        tag, sids = f"{version}_{sids[1]}", sids[2:]
    p = papers()
    data = []
    for sid in sids:
        rows = read(OUT / f"{sid}_{version}.csv")
        if not rows:
            sys.exit(f"no {sid}_{version}.csv")
        cards, n = [], 0
        for r in rows:
            if r["action"] == "source_only":
                if cards:
                    cards[-1]["sources"].append(r)
                continue
            n += 1
            cards.append({"row_no": n, **r, "sources": [r] if r["source_quote"] else []})
        for t in read(OUT / f"{sid}_{version}_new_tools.csv"):
            n += 1
            cards.append({"row_no": n, "case": "new tool", "action": "new_tool", "step": "", "item": "",
                          "new_item": t["tool"], "why": t["why"], "check_status": t["check_status"],
                          "check_reason": t["check_reason"], "label": t["label"],
                          "tool_inputs": "; ".join(f"{k[:-8]} {t[k]} ({t[k[:-8] + '_low']}-{t[k[:-8] + '_high']})"
                                                   for k in t if k.endswith("_nominal")),
                          "gates": f"quote {t['gate_quote']}; numbers {t['gate_numbers']}; range {t['gate_range']}",
                          "tool_sources": t["sources"], "sources": []})
        if sid in only:
            cards = [c for c in cards if c["row_no"] in only[sid]]
        for c in cards:
            for s in c["sources"]:
                pdf = p.get(s.get("source_study"), {}).get("fulltext_file", "")
                s["link"] = f"../{pdf}#page={s.get('source_page')}" if pdf else ""
            c["sources"] = [{"study": s.get("source_study"), "page": s.get("source_page"),
                             "quote": s.get("source_quote"), "link": s.get("link")} for s in c["sources"]]
        data.append({"study_id": sid, "doi": p.get(sid, {}).get("doi", ""), "cards": cards,
                     "cost": read(OUT / f"{sid}_{version}_cost.csv")})
    # verdicts already saved (pilot/eval/swap_check_<version>.csv) are shown as the starting answers
    init = {f"{r['study_id']}#{r['row_no']}": {"verdict": r["verdict"], "correct_value": r["correct_value"],
                                               "note": r["note"]}
            for r in read(PILOT / "eval" / f"swap_check_{tag}.csv")}
    page = PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace(
        "__INIT__", json.dumps(init, ensure_ascii=False)).replace(
        "__VERDICTS__", json.dumps(VERDICTS, ensure_ascii=False)).replace("__VERSION__", html.escape(tag))
    out = OUT / f"swap_check_page_{tag}.html"
    out.write_text(page, encoding="utf-8")
    print(f"{sum(len(d['cards']) for d in data)} rows from {len(data)} papers -> {out}")


PAGE = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>换层表核对 __VERSION__</title>
<style>
body{font-family:-apple-system,"PingFang SC",sans-serif;max-width:1100px;margin:20px auto;padding:0 16px;color:#222}
h2{margin-top:36px;border-bottom:2px solid #333}
.card{border:1px solid #ccc;border-radius:8px;padding:10px 14px;margin:12px 0}
.card.done{border-color:#2a7;background:#f4fbf6}.card.flag{border-left:6px solid #e90}
.meta{color:#555;font-size:13px}.q{background:#f6f6f6;padding:6px 8px;margin:4px 0;font-size:13px}
.gate{font-size:12px;color:#a33}.v label{margin-right:12px;font-size:14px}
table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #ccc;padding:3px 6px}
#bar{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ddd;z-index:2}
textarea,input[type=text]{width:100%;box-sizing:border-box}
</style></head><body>
<div id="bar"><b>换层表核对（__VERSION__）</b> · 已判 <span id="done">0</span>/<span id="total">0</span>
 · <button id="export">导出 CSV</button>
 <div class="meta">每一行选一个判定。判"对"表示：该删的删了、该换的换对了、数值和单位和原文一致、来源合适。橙色左边框 = 门或 agent 标了 needs_human_check。</div></div>
<div id="root"></div>
<script>
const DATA = __DATA__, VERDICTS = __VERDICTS__, VERSION = "__VERSION__", KEY = "swap_check_" + VERSION;
let store = __INIT__; try { store = Object.assign(store, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function num(c, side) {
  if (!c["new_" + side + "_nominal"]) return "";
  return `${side === "usage" ? "用量" : "价格"} ${esc(c["new_" + side + "_nominal"])} (${esc(c["new_" + side + "_low"])}–${esc(c["new_" + side + "_high"])}) ${esc(c["new_" + side + "_unit"])}`;
}
function render() {
  const root = document.getElementById("root"); root.innerHTML = ""; let total = 0, done = 0;
  for (const d of DATA) {
    const h = document.createElement("div");
    const cost = d.cost.map(c => `<tr><td>${esc(c.case)}</td><td>${esc(c.nominal_USD2025_per_m2)}</td><td>${esc(c.p10)}–${esc(c.p90)}</td><td>${esc(c.lower_bound)}</td><td>${esc(c.not_costed)}</td></tr>`).join("");
    h.innerHTML = `<h2>${esc(d.study_id)} <span class="meta">${esc(d.doi)}</span></h2>
      <table><tr><th>情景</th><th>名义值 USD2025/m²</th><th>P10–P90</th><th>下限?</th><th>没算进去的</th></tr>${cost}</table>`;
    root.appendChild(h);
    for (const c of d.cards) {
      total++; const k = d.study_id + "#" + c.row_no, a = store[k] || {}; if (a.verdict) done++;
      const el = document.createElement("div");
      el.className = "card" + (a.verdict ? " done" : "") + (c.check_status === "needs_human_check" ? " flag" : "");
      const gates = c.gates ?? ["gate_names","gate_quote","gate_numbers","gate_range","gate_unit","gate_tool","gate_source","gate_year","gate_place","gate_lookup","gate_scale"]
        .filter(g => c[g] && c[g] !== "pass" && c[g] !== "n/a").map(g => g.slice(5) + ": " + c[g]).join("; ");
      const src = c.sources.map(s => `<div class="q">${esc(s.study)} p${esc(s.page)} ${s.link ? `<a target="_blank" href="${esc(s.link)}">打开 PDF</a>` : ""}<br>“${esc(s.quote)}”</div>`).join("")
        + (c.tool_sources ? `<div class="q">${esc(c.tool_sources)}</div>` : "");
      el.innerHTML = `<div><b>#${c.row_no} [${esc(c.case)}] ${esc(c.action)}</b> ${esc(c.step)} ${c.item ? "· " + esc(c.item) : ""}
        ${c.new_step && c.action !== "remove_step" ? " → 工序 " + esc(c.new_step) : ""} ${c.new_tool ? " · 设备 " + esc(c.new_tool) : ""}
        ${c.new_item ? " → <b>" + esc(c.new_item) + "</b>" : ""}</div>
        <div class="meta">${num(c, "usage")} ${num(c, "price")} ${c.new_price_year ? "· 价格年份 " + esc(c.new_price_year) : ""} ${c.new_flags ? "· flags: " + esc(c.new_flags) : ""} ${c.price_source_study ? "· 价格来源 " + esc(c.price_source_study) : ""} ${c.tool_inputs ? esc(c.tool_inputs) : ""} · ${esc(c.label)} · ${esc(c.check_status)}</div>
        <div>${esc(c.why)}</div>${c.check_reason ? `<div class="meta">agent 自己标的原因：${esc(c.check_reason)}</div>` : ""}
        ${src}${gates ? `<div class="gate">门：${esc(gates)}</div>` : ""}
        <div class="v">${VERDICTS.map(([v, lab, tip]) => `<label title="${esc(tip)}"><input type="radio" name="${esc(k)}" value="${v}" ${a.verdict === v ? "checked" : ""}> ${esc(lab)}</label>`).join("")}</div>
        <input type="text" placeholder="正确的值（如果错了）" value="${esc(a.correct_value || "")}" data-f="correct_value">
        <input type="text" placeholder="备注" value="${esc(a.note || "")}" data-f="note">`;
      el.querySelectorAll("input[type=radio]").forEach(x => x.onchange = () => { store[k] = {...(store[k] || {}), verdict: x.value}; save(); render(); });
      el.querySelectorAll("input[type=text]").forEach(x => x.onchange = () => { store[k] = {...(store[k] || {}), [x.dataset.f]: x.value}; save(); });
      root.appendChild(el);
    }
    const m = document.createElement("div"), mk = d.study_id + "#missed";
    m.innerHTML = `<div class="card"><b>${esc(d.study_id)}：agent 漏掉的决定</b>（每行一条；没有就留空）<textarea rows="3">${esc((store[mk] || {}).note || "")}</textarea></div>`;
    m.querySelector("textarea").onchange = e => { store[mk] = {verdict: "missed", note: e.target.value}; save(); };
    root.appendChild(m);
  }
  document.getElementById("done").textContent = done; document.getElementById("total").textContent = total;
}
document.getElementById("export").onclick = () => {
  const q = s => '"' + String(s ?? "").replace(/"/g, '""') + '"';
  const lines = ["study_id,row_no,verdict,correct_value,note"];
  for (const [k, a] of Object.entries(store)) { const [sid, no] = k.split("#"); lines.push([sid, no, a.verdict, a.correct_value, a.note].map(q).join(",")); }
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], {type: "text/csv"}));
  link.download = `swap_check_${VERSION}.csv`; document.body.appendChild(link); link.click(); link.remove();
};
render();
</script></body></html>"""

if __name__ == "__main__":
    main(sys.argv)
