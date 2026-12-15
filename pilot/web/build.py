"""Build the Paper2Cost web version into one Cloudflare Worker file. Agent code (Claude), 2026-12-15.

Usage (from the repo folder):
    python3 -I pilot/web/build_data.py      data.json from the frozen outputs
    python3 -I pilot/web/build.py           dist/worker.js (paste into Cloudflare), dist/index.html (local test)
    python3 -I pilot/web/build.py --mock cao2022a   also dist/mock_response.json: the frozen agent's swap table of
                                            that paper in the web output format, to test the page and the engine
                                            with no API call (open dist/index.html?mock=1 through a local server)
"""
import csv
import json
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent
PILOT = WEB.parent
DIST = WEB / "dist"

NUL = lambda t: {"anyOf": [{"type": t}, {"type": "null"}]}  # noqa: E731
OBJ = lambda props: {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}  # noqa: E731
EVIDENCE = {"type": "array", "items": OBJ({"page": {"type": "integer"}, "quote": {"type": "string"}})}
SCHEMA = OBJ({
    "is_device_paper": {"type": "boolean"},
    "refuse_reason": {"type": "string"},
    "paper": OBJ({"title": {"type": "string"}, "first_author": {"type": "string"}, "year": NUL("integer")}),
    "layers": {"type": "array", "items": OBJ({
        "position": {"type": "integer"}, "role": {"type": "string"}, "material": {"type": "string"},
        "page": {"type": "integer"}, "quote": {"type": "string"}})},
    "cases": {"type": "array", "items": OBJ({"name": {"type": "string"}, "description": {"type": "string"}})},
    "rows": {"type": "array", "items": OBJ({
        "case": {"type": "string"},
        "action": {"type": "string", "enum": ["remove_step", "remove_item", "replace_item", "add_line", "add_step", "note"]},
        "step": {"type": "string"}, "item": {"type": "string"}, "new_step": {"type": "string"},
        "new_tool": {"type": "string"}, "new_item": {"type": "string"}, "lib_id": NUL("string"),
        "why": {"type": "string"}, "needs_human_check": {"type": "boolean"}, "check_reason": {"type": "string"},
        "evidence": EVIDENCE})},
    "summary": {"type": "string"},
})


def system_prompt(data):
    lib = [{k: x[k] for k in ("lib_id", "item", "step_used_in", "usage", "usage_unit", "price", "price_unit",
                              "price_year", "flags", "price_source", "usage_source", "first_used_for")}
           | {"why": x["why"][:240]} for x in data["library"]]
    inputs = {
        "chang_lines": [{k: x[k] for k in ("step", "item", "usage", "usage_unit", "price", "price_unit")}
                        for x in data["chang_lines"]],
        "chang_steps": data["chang_steps"] + [["FTO Glass Receipt", "(no tool: the bought FTO glass)"]],
        "tools": sorted(data["equipment"]),
        "layer_map": [{k: x[k] for k in ("layer_role", "position_rule", "chang2017_step", "action", "note")}
                      for x in data["layer_map"]],
        "library": lib,
    }
    prompt = (WEB / "prompt_web_v1.md").read_text(encoding="utf-8")
    return prompt + "\n\n## Input data (JSON)\n\n```json\n" + json.dumps(inputs, ensure_ascii=False) + "\n```\n"


def page(data):
    scripts = "\n".join([(WEB / "engine.js").read_text(encoding="utf-8"),
                         "const DATA = " + json.dumps(data, ensure_ascii=False) + ";",
                         (WEB / "app.js").read_text(encoding="utf-8")]).replace("</", "<\\/")
    return (WEB / "page.html").read_text(encoding="utf-8").replace("/*__SCRIPTS__*/", scripts)


def mock(study):
    """The frozen swap_v4 table of one paper in the web output format (test only: checks engine = Python)."""
    data = json.loads((WEB / "data.json").read_text(encoding="utf-8"))
    key = {(x["item"].lower(), tuple(x["usage"]), x["price_year"]): x["lib_id"] for x in data["library"]}
    rows, cases = [], set()
    with open(PILOT / "out" / f"{study}_swap_v4.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["action"] in ("source_only", "context"):
                continue
            num = lambda k: float(r[k]) if r[k] else None  # noqa: E731
            lib_id = None
            if r["action"] in ("replace_item", "add_line") and r["new_usage_nominal"] and r["new_price_nominal"]:
                lib_id = key.get((r["new_item"].lower(), (num("new_usage_nominal"), num("new_usage_low"),
                                  num("new_usage_high")), int(r["new_price_year"])))
            ev = [{"page": int(r["source_page"]), "quote": r["source_quote"]}] if r["source_study"] == study else []
            if r["case"] != "both":
                cases.add(r["case"])
            rows.append({"case": r["case"], "action": r["action"], "step": r["step"], "item": r["item"],
                         "new_step": r["new_step"], "new_tool": r["new_tool"], "new_item": r["new_item"],
                         "lib_id": lib_id, "why": r["why"], "needs_human_check": r["needs_human_check"] == "True",
                         "check_reason": r["check_reason"], "evidence": ev})
    return {"is_device_paper": True, "refuse_reason": "", "paper": {"title": f"MOCK: frozen swap_v4 table of {study}",
            "first_author": "", "year": None}, "layers": [], "cases": [{"name": c, "description": ""} for c in sorted(cases)],
            "rows": rows, "summary": "Test answer built from the saved offline run; no API call was made."}


def main(argv):
    data = json.loads((WEB / "data.json").read_text(encoding="utf-8"))
    DIST.mkdir(exist_ok=True)
    html = page(data)
    (DIST / "index.html").write_text(html, encoding="utf-8")
    worker = (WEB / "worker_template.js").read_text(encoding="utf-8")
    worker = (worker.replace("__PAGE__", json.dumps(html, ensure_ascii=False))
              .replace("__SYSTEM__", json.dumps(system_prompt(data), ensure_ascii=False))
              .replace("__SCHEMA__", json.dumps(SCHEMA)))
    (DIST / "worker.js").write_text(worker, encoding="utf-8")
    print(f"dist/worker.js {len(worker.encode()) / 1e3:.0f} kB; system prompt {len(system_prompt(data)) / 1e3:.0f} kB")
    if "--mock" in argv:
        study = argv[argv.index("--mock") + 1]
        (DIST / "mock_response.json").write_text(json.dumps(mock(study), indent=1), encoding="utf-8")
        print(f"dist/mock_response.json from {study}")


if __name__ == "__main__":
    main(sys.argv)
