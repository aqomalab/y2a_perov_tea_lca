"""Non-material costs of a Chang 2017 sequence (equipment, building, labour, electricity, upkeep), per m2.

Agent code (Claude), 2026-12-11; the student reviews it. Inputs: chang2017_factory_agent.csv (Table 5, PDF p11) and
chang2017_equipment_agent.csv (Tables 6 and 7, PDF p11-12). Which tool each process step uses: Table 4 (PDF p10),
"Equipment" column, in SEQ_C_STEPS below.

Chang 2017 does not print its cost-of-ownership formulas (they are in the SI excel sheet, which our copy does not
have; PDF p4 says the model was checked against the Factory Commander software). The formulas below are a
reconstruction from the table headings; every choice that the paper does not state is marked [A] and is listed in
ASSUMPTIONS, so the student and Havid can see and change them. For one tool type used in one step:

  up hours per year     h_up   = HOURS x (1 - down)                                       [A] HOURS = 8760 (24/7)
  tools needed          n      = output / (throughput x h_up)  (fractional, fully used)    [A] (PDF p4: "equipment is fully utilised")
  capex per tool        K      = tool_cost x (1 + facility)
  depreciation          D      = n x K / 7 years
  building              B      = n x floor x floor_ratio x building_cost / 15 years
  spare parts           S      = n x spares x K                                            [A] spares % of tool + facility
  building+facility upkeep U   = 4 % x n x (tool_cost x facility + floor x floor_ratio x building_cost)   [A] which capex
  labour                L      = (1 + indirect) x n x (h_up x staff_op x operator_rate + HOURS x down x staff_maint x tech_rate)
  electricity           E      = n x power x h_up x (1 + services) x price                 [A] power only while running
  cost per m2 of the step = (D + B + S + U + L + E) / output     (yield 100 %, Table 5)
"""
import csv
from pathlib import Path

import numpy as np

TEA = Path(__file__).resolve().parent
HOURS = 8760
ASSUMPTIONS = [
    "[A] Factory runs 8760 h per year (not stated in the paper)",
    "[A] Fractional number of tools (each tool fully used), as in the paper's Factory Commander check (PDF p4)",
    "[A] Spare parts % applies to tool + facility capex",
    "[A] Building and facility maintenance 4 % applies to facility capex + building capex (not to the tool)",
    "[A] Tool electricity only during up time; services add 1 kWh per tool kWh (Table 5)",
    "[A] Maintenance staff work during down time only; operators during up time",
    "[A] Indirect labour = 0.1 x direct labour (Table 5 'Indirect Labour cost ratio 0.1')",
    "[A] Monte Carlo: a drawn value below 0 is set to 0; a throughput draw of 0 or less is drawn again (counted)",
    "[A] Monte Carlo: each step draws its own tool inputs, also when two steps use the same tool type",
]

# Table 4 (PDF p10), Seq C column and Equipment column, read from the page image; "FTO Glass Receipt" uses no tool
# student_checked 2026-12-11 (verdict in chat: "C1–C12 都对")
SEQ_C_STEPS = [
    ("Glass Cleaning", "Glass Washer"),
    ("TiO2 Spray Pyrolysis", "Spray Pyrolysis"),
    ("Pattern FTO and TiO2", "Laser System"),
    ("Scaffold Print", "Screen print, Sinter"),
    ("Perovskite PbI2 coat", "Blade Coater and Drier"),
    ("Laser pattern PbI2", "Laser System"),
    ("Dip coat MAI", "Dip coater"),
    ("Coat HTM", "Blade Coater and Drier"),
    ("Laser pattern HTM", "Laser System"),
    ("Evaporation of Silver contact", "Evaporator"),
    ("Ribbon and encapsulate", "Tab, Laminator, Cure"),
    ("J-box, test and package", "J-Box, Test, Pack"),
]
EQ_PARAMS = ["tool_cost_MUSD", "facility_pct_of_tool", "floor_m2", "spares_pct_capex_per_yr", "power_kW",
             "throughput_m2_per_h", "downtime_pct", "staff_operation", "staff_maintenance"]
PARTS = ["depreciation", "building", "spares", "upkeep", "labour", "electricity"]


def load_factory(path=TEA / "chang2017_factory_agent.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["parameter"]: float(r["value"]) for r in csv.DictReader(f)}


def load_equipment(path=TEA / "chang2017_equipment_agent.csv"):
    """{equipment: {param: (nominal, low, high)}}"""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["equipment"]: {p: tuple(float(r[f"{p}_{s}"]) for s in ("nominal", "low", "high")) for p in EQ_PARAMS}
                for r in csv.DictReader(f)}


def step_cost(e, fac, hours=HOURS, whole_tools=False):
    """Cost parts per m2 of one step. e: {param: value or numpy array} for one tool type. Works on arrays (Monte Carlo)."""
    out = fac["factory_throughput"]
    down = e["downtime_pct"] / 100
    h_up = hours * (1 - down)
    n = out / (e["throughput_m2_per_h"] * h_up)
    if whole_tools:
        n = np.ceil(n)
    tool = e["tool_cost_MUSD"] * 1e6
    facility = tool * e["facility_pct_of_tool"] / 100
    building = e["floor_m2"] * fac["floor_space_ratio"] * fac["building_cost"]
    parts = {
        "depreciation": n * (tool + facility) / fac["depreciation_equipment_facilities"],
        "building": n * building / fac["depreciation_building"],
        "spares": n * e["spares_pct_capex_per_yr"] / 100 * (tool + facility),
        "upkeep": n * fac["building_facility_maintenance_rate"] / 100 * (facility + building),
        "labour": (1 + fac["indirect_labour_ratio"]) * n * (
            h_up * e["staff_operation"] * fac["operator_cost"]
            + hours * down * e["staff_maintenance"] * fac["maintenance_technician_cost"]),
        "electricity": n * e["power_kW"] * h_up * (1 + fac["electricity_for_services"]) * fac["electricity_price"],
    }
    return {k: v / out / (fac["factory_yield"] / 100) for k, v in parts.items()}


def nominal(steps=SEQ_C_STEPS, fac=None, eq=None, **kw):
    """{step: {part: USD per m2}} with every input at its nominal value."""
    fac, eq = fac or load_factory(), eq or load_equipment()
    return {s: step_cost({p: eq[t][p][0] for p in EQ_PARAMS}, fac, **kw) for s, t in steps}


def monte_carlo(steps=SEQ_C_STEPS, n=5000, seed=20261211, fac=None, eq=None, **kw):
    """Total non-material cost per m2 in n scenarios. Each step draws its own tool inputs (Chang PDF p10 says each
    laser tool has identical input ranges; whether they drew them together or apart is not stated [A])."""
    from model import Z90, two_half_normal  # same distribution as the material lines
    fac, eq = fac or load_factory(), eq or load_equipment()
    rng = np.random.default_rng(seed)
    total, redrawn = np.zeros(n), 0
    for _, tool in steps:
        e = {}
        for p in EQ_PARAMS:
            nom, lo, hi = eq[tool][p]
            x = two_half_normal(nom, lo, hi, rng.standard_normal(n))
            if p == "throughput_m2_per_h":
                # [A] a throughput of 0 or less is impossible (it divides): such draws are drawn again and counted
                bad = x <= 0
                while bad.any():
                    redrawn += int(bad.sum())
                    x[bad] = two_half_normal(nom, lo, hi, rng.standard_normal(int(bad.sum())))
                    bad = x <= 0
            e[p] = np.clip(x, 0, None)
        e["downtime_pct"] = np.clip(e["downtime_pct"], 0, 99)
        total += sum(step_cost(e, fac, **kw).values())
    return total, redrawn
