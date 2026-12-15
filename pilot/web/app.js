// Paper2Cost web version: page logic. Agent code (Claude), 2026-12-15; the student reviews it.
// Flow: read the PDF's page texts in the browser (pdf.js) -> upload the PDF -> the Worker asks Claude (prompt
// web_v1) and streams the answer -> code runs the gates and the cost engine (engine.js) -> show the report.
(() => {
  const $ = id => document.getElementById(id);
  const MOCK = new URLSearchParams(location.search).has("mock");   // local test: saved answer, no API call
  pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
  let file = null, busy = false, needsCode = false;
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const fmt = (x, d = 0) => x == null || isNaN(x) ? "–" : x.toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d });
  const sig = x => x == null ? "–" : (Math.abs(x) >= 100 ? fmt(x, 0) : Math.abs(x) >= 1 ? fmt(x, 2) : x.toPrecision(3));

  // ---------- composer
  const setFile = f => {
    if (f && f.type !== "application/pdf" && !/\.pdf$/i.test(f.name)) { alert("Please choose a PDF file."); return; }
    file = f || null;
    $("chips").innerHTML = file ? `<span class="chip">📄 ${esc(file.name)} · ${(file.size / 1e6).toFixed(1)} MB <button id="rm" aria-label="Remove">×</button></span>` : "";
    if (file) $("rm").onclick = () => setFile(null);
    $("send").disabled = !file || busy;
  };
  $("attach").onclick = () => $("file").click();
  $("file").onchange = e => setFile(e.target.files[0]);
  $("drop").ondragover = e => { e.preventDefault(); };
  $("drop").ondrop = e => { e.preventDefault(); if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]); };
  $("q").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); if (!$("send").disabled) run(); else if (!file) $("attach").click(); } };
  $("send").onclick = () => run();
  $("code").value = localStorage.getItem("tc_code") || "";
  if (!MOCK) fetch("/api/config").then(r => r.json()).then(c => {
    needsCode = c.needs_code; if (needsCode) $("codebox").style.display = "inline-block";
    if (!c.ready) $("hint").textContent = "The site has no API key yet: the owner must add it.";
  }).catch(() => {});

  // ---------- PDF page texts (page 1 = first page of the file), for the quote gate
  async function pageTexts(f) {
    const pdf = await pdfjsLib.getDocument({ data: await f.arrayBuffer() }).promise, pages = [];
    for (let i = 1; i <= pdf.numPages; i++) {
      const c = await (await pdf.getPage(i)).getTextContent();
      pages.push(c.items.map(it => it.str + (it.hasEOL ? "\n" : " ")).join(""));
    }
    return pages;
  }

  // ---------- the Claude stream (Server-Sent Events, passed through by the Worker)
  async function streamAgent(fileId, note, onThink) {
    const r = await fetch("/api/run", { method: "POST", headers: { "content-type": "application/json", "x-access-code": $("code").value.trim() },
      body: JSON.stringify({ file_id: fileId, question: note }) });
    if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || `server error ${r.status}`);
    const reader = r.body.getReader(), dec = new TextDecoder();
    let buf = "", text = "", think = "", stop = null, err = null, usage = {}, model = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let k;
      while ((k = buf.indexOf("\n\n")) >= 0) {
        const chunk = buf.slice(0, k); buf = buf.slice(k + 2);
        const data = chunk.split("\n").filter(l => l.startsWith("data:")).map(l => l.slice(5).trim()).join("");
        if (!data) continue;
        let ev; try { ev = JSON.parse(data); } catch { continue; }
        if (ev.type === "message_start") { model = ev.message.model; usage = ev.message.usage || {}; }
        if (ev.type === "content_block_delta") {
          if (ev.delta.type === "text_delta") text += ev.delta.text;
          if (ev.delta.type === "thinking_delta") { think += ev.delta.thinking; onThink(think); }
        }
        if (ev.type === "message_delta") { stop = ev.delta.stop_reason; Object.assign(usage, ev.usage || {}); }
        if (ev.type === "error") err = ev.error?.message || "stream error";
      }
    }
    if (err) throw new Error(err);
    if (stop === "refusal") throw new Error("The model declined this request.");
    if (stop === "max_tokens") throw new Error("The answer was cut off (too long). Try again.");
    try { return { out: JSON.parse(text), usage, model }; } catch { throw new Error("The answer was not valid JSON."); }
  }

  // ---------- gates (code decides) and cost
  function check(out, pages) {
    const lib = Object.fromEntries(DATA.library.map(x => [x.lib_id, x]));
    const layers = (out.layers || []).map(L => ({ ...L, gate: TC.quoteOnPage(L.quote, pages, L.page) }));
    const caseNames = (out.cases || []).map(c => c.name).filter(n => n && n !== "both");
    const cases = caseNames.length ? caseNames : ["main"];
    const rows = (out.rows || []).map(r => ({ ...r }));
    const built = cases.map(c => TC.buildCase(DATA, rows, c));
    for (const r of rows) {
      const g = {};
      const res = built.map(b => b.rowResult.get(r)).filter(Boolean);
      const bad = res.find(x => !x.startsWith("ok"));
      g.names = bad ? { ok: false, why: bad } : { ok: true, why: res[0] || "ok" };
      const ev = r.evidence || [];
      if (!ev.length) g.quote = r.action === "note" ? { ok: true, why: "keep (no change)" } : { ok: false, why: "no quote from the paper" };
      else { const gs = ev.map(e => TC.quoteOnPage(e.quote, pages, e.page)); const f = gs.find(x => !x.ok); g.quote = f || { ok: true, why: gs.map(x => x.why).join("; ") }; }
      if (["replace_item", "add_line"].includes(r.action)) {
        const L = lib[r.lib_id];
        if (!r.lib_id) g.lookup = { ok: false, why: "no sourced price in the library: not costed (lower bound)" };
        else if (!L) g.lookup = { ok: false, why: `library line ${r.lib_id} does not exist` };
        else if (L.price_unit.split("/")[1] !== L.usage_unit) g.lookup = { ok: false, why: `units differ: ${L.usage_unit} vs ${L.price_unit}` };
        else g.lookup = { ok: true, why: `${L.lib_id}: ${L.item}` };
      }
      if (r.action === "add_step") g.tool = DATA.equipment[r.new_tool] ? { ok: true, why: r.new_tool } : { ok: false, why: `"${r.new_tool}" is not a reference-factory tool: step not costed` };
      r.gates = g;
      r.flagged = !!r.needs_human_check || Object.values(g).some(x => !x.ok);
    }
    const costs = built.map(b => ({ b, c: TC.costCase(DATA, b) }));
    return { layers, rows, costs, lib };
  }

  // ---------- report
  const ACTION = { remove_step: "Remove step", remove_item: "Remove material", replace_item: "Replace material",
    add_line: "Add material", add_step: "Add step", note: "Keep" };
  const gateCell = g => Object.entries(g).map(([k, v]) => `<span class="${v.ok ? "ok" : "no"}" title="${esc(v.why)}">${v.ok ? "✓" : "✗"} ${k}</span>`).join("<br>");
  function report(out, R, meta) {
    const p = out.paper || {};
    const nFlag = R.rows.filter(r => r.flagged).length;
    let h = `<div class="card"><div class="sub">Paper</div><b>${esc(p.title || "(title not given)")}</b><div class="sub">${esc([p.first_author, p.year].filter(Boolean).join(", "))}</div>
      <p>${esc(out.summary || "")}</p></div>`;
    h += `<div class="cases">` + R.costs.map(({ b, c }) => {
      const lower = b.notCosted.length > 0;
      return `<div class="case"><div class="sub">${R.costs.length > 1 ? "Device: " + esc(b.caseName) : "Factory cost"}${lower ? '<span class="badge b-sun">LOWER BOUND</span>' : ""}</div>
        <div class="sub">Most likely</div>
        <div class="big">${fmt(c.most_likely)} <span style="font-size:18px;font-weight:600">USD / m²</span></div>
        <div class="stats"><span><b>Average</b> ${fmt(c.mean)}</span><span><b>Range</b> ${fmt(c.p10)}–${fmt(c.p90)} <span class="sub">(8 in 10 runs)</span></span><span><b>Median</b> ${fmt(c.median)}</span></div>
        <div class="sub">2025 USD per m² of module, from ${fmt(c.n)} random runs · all inputs at their middle value: ${fmt(c.nominal)}</div>
        <div style="margin-top:6px"><b>${c.per_W(c.most_likely).toFixed(2)} USD / W</b> <span class="sub">most likely, at 12 % module efficiency</span></div></div>`;
    }).join("") + `</div>`;
    h += `<p class="note">Factory-gate cost to make one square metre of module in 2025 US dollars, in a 100 MW per year factory
      (the reference factory of Chang et al. 2017, <a href="https://doi.org/10.1002/pip.2871" target="_blank">10.1002/pip.2871</a>), changed layer by layer to this paper's cell.
      <b>${R.rows.length - nFlag} of ${R.rows.length}</b> rows passed every check; <b>${nFlag}</b> are flagged for a person.</p>`;
    const nc = [...new Set(R.costs.flatMap(({ b }) => b.notCosted))];
    if (nc.length) h += `<div class="card" style="background:var(--sun-bg);border-color:#F1DE9A"><b>Not costed, so the cost is a lower bound</b><ul>${nc.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>`;
    h += `<h3>What the agent read: the cell's layers</h3><table><tr><th>#</th><th>Layer</th><th>Quote from the paper</th><th>Check</th></tr>` +
      R.layers.map(L => `<tr><td>${esc(L.position)}</td><td><b>${esc(L.material)}</b><br><span class="sub">${esc(L.role)}</span></td><td class="q">“${esc(L.quote)}” <span class="sub">p. ${esc(L.page)}</span></td><td class="${L.gate.ok ? "ok" : "no"}" title="${esc(L.gate.why)}">${L.gate.ok ? "✓ quote on page" : "✗ " + esc(L.gate.why)}</td></tr>`).join("") + `</table>`;
    h += `<h3>How the reference factory was changed</h3><table><tr><th>Change</th><th>New material and its numbers</th><th>Why (agent) and quote</th><th>Code checks</th></tr>` +
      R.rows.map(r => {
        const L = R.lib[r.lib_id];
        const nums = L ? `<b>${esc(L.item)}</b><br>${sig(L.usage[0])} ${esc(L.usage_unit)}/m² × ${sig(L.price[0])} ${esc(L.price_unit)} (${L.price_year})<br><span class="sub">range ${sig(L.usage[1])}–${sig(L.usage[2])} × ${sig(L.price[1])}–${sig(L.price[2])}</span><br><span class="sub">source: ${Object.entries(L.doi).map(([s, d]) => `<a href="https://doi.org/${esc(d)}" target="_blank">${esc(s)}</a>`).join(", ") || esc(L.price_source)}, p. ${esc(L.quote_page)}: <span class="q">“${esc(L.quote.slice(0, 160))}”</span></span>` + (L.flags ? `<br><span class="sub">flags: ${esc(L.flags)}</span>` : "")
          : (["replace_item", "add_line"].includes(r.action) ? `<span class="no">no sourced price</span>` : `<span class="sub">${esc(r.new_step ? r.new_step + (r.new_tool ? " (" + r.new_tool + ")" : "") : "")}</span>`);
        const ev = (r.evidence || []).map(e => `<span class="q">“${esc(e.quote)}”</span> <span class="sub">p. ${esc(e.page)}</span>`).join("<br>");
        return `<tr><td><b>${ACTION[r.action] || esc(r.action)}</b>${r.flagged ? '<span class="badge b-red">PERSON</span>' : ""}<br><span class="sub">${esc(r.step || r.new_step || "")}${r.item ? " · " + esc(r.item) : ""}${r.case && r.case !== "both" ? " · case " + esc(r.case) : ""}</span></td>
          <td>${nums}</td><td>${esc(r.why)}${ev ? "<br>" + ev : ""}${r.needs_human_check ? `<br><span class="sub">agent: ${esc(r.check_reason)}</span>` : ""}</td><td>${gateCell(r.gates)}</td></tr>`;
      }).join("") + `</table>`;
    h += R.costs.map(({ b, c }) => `<details><summary>Cost breakdown${R.costs.length > 1 ? ": " + esc(b.caseName) : ""} (middle values, 2025 USD per m²)</summary>
      <table><tr><th>Material line</th><th>Step</th><th>USD/m²</th><th>Source</th></tr>${c.perLine.sort((a, b2) => b2.cost - a.cost).map(x => `<tr><td>${esc(x.item)}</td><td>${esc(x.step)}</td><td>${sig(x.cost)}</td><td class="sub">${esc(x.source)}</td></tr>`).join("")}
      <tr><td colspan="2"><b>Materials</b></td><td><b>${sig(c.materials_nominal)}</b></td><td></td></tr></table>
      <table><tr><th>Process step (equipment, building, labour, power)</th><th>Tool</th><th>USD/m²</th></tr>${c.perStep.map(x => `<tr><td>${esc(x.step)}</td><td>${esc(x.tool)}</td><td>${sig(x.cost)}</td></tr>`).join("")}
      <tr><td colspan="2"><b>Non-material</b></td><td><b>${sig(c.non_material_nominal)}</b></td></tr></table>
      <p class="note">${esc(b.log.join(" · "))}</p></details>`).join("");
    h += `<p class="note">Web version of Paper2Cost (prompt web_v1, ${esc(meta.model || "claude-opus-5-5")}). It reads the paper directly and takes prices only from a library
      of ${DATA.library.length} lines that the offline agent found in factory-scale cost papers (each quote checked on its page). The accuracy reported in the pitch
      (98.0 % of rows correct on 3 unseen papers) was measured on the offline frozen agent (prompt_swap_v4), not on this web version. Rows marked PERSON
      must be checked by a person before the number is used. Cost model: Chang et al. 2017 Seq C, Monte Carlo as in that paper; prices converted to 2025 USD with US CPI-U.</p>
      <button class="iconbtn" style="width:auto;border-radius:10px;padding:0 12px" id="dl">Download the full result (JSON)</button>`;
    return h;
  }

  // ---------- run
  async function run() {
    if (!file || busy) return;
    if (needsCode && !$("code").value.trim()) { $("code").focus(); alert("Please enter the access code."); return; }
    localStorage.setItem("tc_code", $("code").value.trim());
    busy = true; $("send").disabled = true; document.body.classList.add("started");
    const f = file, note = $("q").value.trim(); setFile(null); $("q").value = ""; busy = true; $("send").disabled = true;
    const box = document.createElement("div");
    box.innerHTML = `<div class="msg user"><div class="bubble">📄 ${esc(f.name)}${note ? "<br>" + esc(note) : ""}</div></div>
      <div class="msg agent"><div class="status"></div><div class="think" style="display:none"></div><div class="result"></div></div>`;
    $("log").appendChild(box);
    const st = box.querySelector(".status"), th = box.querySelector(".think"), res = box.querySelector(".result");
    const t0 = Date.now(); let phase = "Reading the PDF";
    const tick = setInterval(() => { st.textContent = `${phase} · ${Math.round((Date.now() - t0) / 1000)} s`; }, 1000);
    try {
      const pagesP = pageTexts(f);
      let out, meta = {};
      if (MOCK) { phase = "Mock run (saved answer)"; out = await (await fetch("mock_response.json")).json(); }
      else {
        phase = "Uploading";
        const fd = new FormData(); fd.append("file", f, f.name);
        const up = await fetch("/api/upload", { method: "POST", body: fd, headers: { "x-access-code": $("code").value.trim() } });
        const uj = await up.json().catch(() => ({}));
        if (!up.ok || !uj.id) throw new Error(uj.error?.message || uj.error || `upload failed (${up.status})`);
        phase = "The AI agent is reading the paper";
        const r = await streamAgent(uj.id, note, t => { th.style.display = "block"; th.textContent = "…" + t.slice(-500); th.scrollTop = 1e9; });
        out = r.out; meta = r;
      }
      phase = "Code is checking every row";
      const pages = await pagesP;
      if (out.is_device_paper === false) { res.innerHTML = `<div class="card">This does not look like a perovskite solar-cell device paper: ${esc(out.refuse_reason)}</div>`; return; }
      const R = check(out, pages);
      res.innerHTML = report(out, R, meta); th.style.display = "none";
      res.querySelector("#dl").onclick = () => {
        const blob = new Blob([JSON.stringify({ file: f.name, agent_output: out, rows_checked: R.rows, costs: R.costs.map(({ b, c }) => ({ case: b.caseName, nominal: c.nominal, most_likely: c.most_likely, mean: c.mean, p10: c.p10, median: c.median, p90: c.p90, not_costed: b.notCosted, log: b.log })), usage: meta.usage, model: meta.model, prompt: "web_v1", data: DATA.version }, null, 1)], { type: "application/json" });
        const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = f.name.replace(/\.pdf$/i, "") + "_tracecost.json"; a.click();
      };
      st.textContent = `Done in ${Math.round((Date.now() - t0) / 1000)} s`;
    } catch (e) { res.innerHTML = `<div class="err">${esc(e.message)}</div>`; st.textContent = "Stopped"; }
    finally { clearInterval(tick); busy = false; setFile(file); if (st.textContent.includes("·")) st.textContent = st.textContent.split("·")[0]; }
  }
})();
