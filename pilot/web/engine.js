// Paper2Cost web version: cost engine and gates. Agent code (Claude), 2026-12-15; the student reviews it.
// A JavaScript port of pilot/tea/model.py (cost lines, two-half-normal Monte Carlo), pilot/tea/chang_coo.py
// (non-material costs of the Chang 2017 Seq C steps) and pilot/tea/run_swap.py (cost_case), plus the quote
// normalisation of pilot/tools/gates.py. Nominal costs must equal the Python engine; Monte Carlo uses its own
// random numbers (seeded), so P10/median/P90 differ from Python by sampling noise only.
const TC = (() => {
  const Z90 = 1.2815515655446004;   // standard normal 90th percentile
  const HOURS = 8760;               // [A] chang_coo.py: factory runs all year
  const BASE_YEAR = 2025;
  const EQ_PARAMS = ["tool_cost_MUSD", "facility_pct_of_tool", "floor_m2", "spares_pct_capex_per_yr", "power_kW",
    "throughput_m2_per_h", "downtime_pct", "staff_operation", "staff_maintenance"];

  // ---- quotes (pilot/tools/gates.py: normalise, compact)
  const SAME = { "­": "", "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
    "−": "-", "‘": "'", "’": "'", "“": '"', "”": '"' };
  function normalise(t) {
    t = (t || "").normalize("NFKC").replace(/[­‐-—−‘’“”]/g, c => SAME[c]);
    return t.replace(/\s+/g, " ").trim().toLowerCase();
  }
  function compact(t) { return normalise(t).replace(/[\s-]/g, ""); }
  function quoteOnPage(quote, pages, page) {
    const p = pages[page - 1];
    if (p === undefined) return { ok: false, why: `page ${page} does not exist` };
    if (!quote || compact(quote).length < 8) return { ok: false, why: "quote missing or too short" };
    if (compact(p).includes(compact(quote))) return { ok: true, why: `on page ${page}` };
    const other = pages.findIndex(x => compact(x).includes(compact(quote)));
    if (other >= 0) return { ok: false, why: `found on page ${other + 1}, not on page ${page}` };
    return { ok: false, why: `not found on page ${page} (table text can lose its layout: check by eye)` };
  }

  // ---- money
  function cpiFactor(D, year) {
    const c = D.cpi[String(year)];
    if (!c) throw new Error(`no CPI-U value for ${year}`);
    return D.cpi[String(BASE_YEAR)] / c;
  }

  // ---- random numbers (seeded; mulberry32 + Box-Muller)
  // most likely value: peak of a Gaussian kernel density (Scott's bandwidth, as scipy gaussian_kde), on a grid
  // from the smallest run to the 99.5th percentile (same method as pilot/slides/ppt_pack/cost_stats.py)
  function mode(sorted) {
    const n = sorted.length, mean = sorted.reduce((a, b) => a + b, 0) / n;
    const sd = Math.sqrt(sorted.reduce((a, b) => a + (b - mean) ** 2, 0) / (n - 1)), h = sd * Math.pow(n, -0.2);
    if (!(h > 0)) return sorted[0];
    const lo = sorted[0], hi = percentile(sorted, 0.995), G = 1500;
    let best = lo, bestD = -1;
    for (let g = 0; g < G; g++) {
      const x = lo + (hi - lo) * g / (G - 1);
      let d = 0;
      for (let i = 0; i < n; i++) { const z = (x - sorted[i]) / h; if (z > -6 && z < 6) d += Math.exp(-0.5 * z * z); }
      if (d > bestD) { bestD = d; best = x; }
    }
    return best;
  }
  function rng(seed) {
    let a = seed >>> 0;
    return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function normal(r) { let u = 0; while (u === 0) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }
  // Chang 2017 (PDF p5): median = nominal, P10 = low, P90 = high
  function thn(nom, lo, hi, z) { return z < 0 ? nom + z * (nom - lo) / Z90 : nom + z * (hi - nom) / Z90; }
  function percentile(sorted, q) {   // numpy default (linear)
    const i = (sorted.length - 1) * q, lo = Math.floor(i), hi = Math.ceil(i);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
  }

  // ---- one process step's non-material cost per m2 (chang_coo.step_cost)
  function stepCost(e, f) {
    const out = f.factory_throughput, down = e.downtime_pct / 100, hUp = HOURS * (1 - down);
    const n = out / (e.throughput_m2_per_h * hUp);
    const tool = e.tool_cost_MUSD * 1e6, facility = tool * e.facility_pct_of_tool / 100;
    const building = e.floor_m2 * f.floor_space_ratio * f.building_cost;
    const parts = n * (tool + facility) / f.depreciation_equipment_facilities
      + n * building / f.depreciation_building
      + n * e.spares_pct_capex_per_yr / 100 * (tool + facility)
      + n * f.building_facility_maintenance_rate / 100 * (facility + building)
      + (1 + f.indirect_labour_ratio) * n * (hUp * e.staff_operation * f.operator_cost
        + HOURS * down * e.staff_maintenance * f.maintenance_technician_cost)
      + n * e.power_kW * hUp * (1 + f.electricity_for_services) * f.electricity_price;
    return parts / out / (f.factory_yield / 100);
  }

  // ---- apply the agent's rows for one case to Chang Seq C (model.apply_swaps + run_swap.cost_case)
  // Every row gets a result: ok, or the reason it could not be applied. Code decides, never the model.
  function buildCase(D, rows, caseName) {
    const lib = Object.fromEntries(D.library.map(x => [x.lib_id, x]));
    const lines = D.chang_lines.map(x => ({ ...x }));
    const lineSteps = new Set(D.chang_lines.map(x => x.step));
    const changSteps = D.chang_steps.map(s => s[0]);
    const toolOnly = new Set(changSteps.filter(s => !lineSteps.has(s)));
    let steps = D.chang_steps.map(s => [...s]);
    const added = new Set(), log = [], notCosted = [], rowResult = new Map();
    const mine = rows.filter(r => r.case === "both" || r.case === caseName);
    // add_step first, so add_line rows can name the new step
    for (const r of mine.filter(r => r.action === "add_step")) {
      if (!r.new_step) { rowResult.set(r, "add_step without a step name"); continue; }
      if (!D.equipment[r.new_tool]) {
        notCosted.push(`${r.new_step}: tool "${r.new_tool}" is not a Chang tool type, so the step is not costed`);
        added.add(r.new_step); rowResult.set(r, "tool not in the reference factory: step not costed"); continue;
      }
      steps.push([r.new_step, r.new_tool]); added.add(r.new_step);
      log.push(`added step "${r.new_step}" (tool ${r.new_tool})`); rowResult.set(r, "ok");
    }
    const newLine = (r, k) => {
      const L = lib[r.lib_id];
      return { line_id: `${r.lib_id}#${k}`, step: r.new_step || r.step, item: L.item, usage: L.usage,
        usage_unit: L.usage_unit, price: L.price, price_unit: L.price_unit, price_year: L.price_year,
        flags: L.flags, source: `library ${L.lib_id}`, lib_id: L.lib_id };
    };
    mine.forEach((r, k) => {
      if (r.action === "add_step" || r.action === "note") { if (!rowResult.has(r)) rowResult.set(r, "ok"); return; }
      if (r.action === "remove_step") {
        if (!lineSteps.has(r.step) && !toolOnly.has(r.step)) { rowResult.set(r, `"${r.step}" is not a Chang Seq C step`); return; }
        for (let i = lines.length - 1; i >= 0; i--) if (lines[i].step === r.step) lines.splice(i, 1);
        steps = steps.filter(s => s[0] !== r.step);
        log.push(`removed step "${r.step}"`); rowResult.set(r, "ok"); return;
      }
      const target = ["remove_item", "replace_item"].includes(r.action);
      let hit = -1;
      if (target) {
        const hits = lines.map((x, i) => (x.step === r.step && x.item === r.item ? i : -1)).filter(i => i >= 0);
        if (hits.length !== 1) { rowResult.set(r, `${hits.length} Chang lines match step "${r.step}" item "${r.item}"`); return; }
        hit = hits[0];
      }
      if (r.action === "remove_item") { lines.splice(hit, 1); log.push(`removed "${r.item}" from "${r.step}"`); rowResult.set(r, "ok"); return; }
      if (r.action === "add_line") {
        const st = r.new_step;
        if (!changSteps.includes(st) && !lineSteps.has(st) && !added.has(st)) { rowResult.set(r, `step "${st}" does not exist`); return; }
      }
      if (r.lib_id && !lib[r.lib_id]) { rowResult.set(r, `library line ${r.lib_id} does not exist`); return; }
      if (!r.lib_id) {   // number missing: the old line goes, the new one is not costed (lower bound)
        if (hit >= 0) lines.splice(hit, 1);
        notCosted.push(`${r.new_item || r.item} (${r.new_step || r.step}): no sourced price in the library`);
        rowResult.set(r, "ok (no number: not costed)"); return;
      }
      const nl = newLine(r, k);
      if (hit >= 0) { lines[hit] = nl; log.push(`replaced "${r.item}" in "${r.step}" by ${nl.item} (${r.lib_id})`); }
      else { lines.push(nl); log.push(`added ${nl.item} in "${nl.step}" (${r.lib_id})`); }
      rowResult.set(r, "ok");
    });
    return { caseName, lines, steps, log, notCosted, rowResult };
  }

  function costCase(D, built, n = 5000) {
    const f = D.factory, k16 = cpiFactor(D, D.chang_year);
    const eqNom = t => Object.fromEntries(EQ_PARAMS.map(p => [p, D.equipment[t][p][0]]));
    let mat = 0;
    const perLine = built.lines.map(x => {
      const c = x.usage[0] * x.price[0] * cpiFactor(D, x.price_year); mat += c; return { ...x, cost: c };
    });
    const perStep = built.steps.map(([s, t]) => ({ step: s, tool: t, cost: k16 * stepCost(eqNom(t), f) }));
    const other = perStep.reduce((a, b) => a + b.cost, 0);
    // Monte Carlo
    const r1 = rng(20261212), r2 = rng(20261211), tot = new Float64Array(n);
    for (const x of built.lines) {
      const fac = cpiFactor(D, x.price_year);
      for (let i = 0; i < n; i++) {
        const u = Math.max(0, thn(...x.usage, normal(r1))), p = Math.max(0, thn(...x.price, normal(r1)));
        tot[i] += u * p * fac;
      }
    }
    for (const [, t] of built.steps) {
      for (let i = 0; i < n; i++) {
        const e = {};
        for (const p of EQ_PARAMS) {
          const [nom, lo, hi] = D.equipment[t][p];
          let v = thn(nom, lo, hi, normal(r2));
          if (p === "throughput_m2_per_h") while (v <= 0) v = thn(nom, lo, hi, normal(r2));
          e[p] = Math.max(0, v);
        }
        e.downtime_pct = Math.min(e.downtime_pct, 99);
        tot[i] += k16 * stepCost(e, f);
      }
    }
    const s = Array.from(tot).sort((a, b) => a - b);
    const eff = D.module_efficiency_pct;
    const res = { materials_nominal: mat, non_material_nominal: other, nominal: mat + other,
      p10: percentile(s, 0.1), median: percentile(s, 0.5), p90: percentile(s, 0.9), n, perLine, perStep,
      mean: s.reduce((a, b) => a + b, 0) / n, most_likely: mode(s) };
    res.per_W = x => x / (eff / 100 * 1000);
    return res;
  }

  return { normalise, compact, quoteOnPage, buildCase, costCase, stepCost, EQ_PARAMS };
})();
if (typeof module !== "undefined") module.exports = TC;
