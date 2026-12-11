"""Code gates for the TEA extraction agent (CLAUDE.md section 1.8).

"Code, not the model, decides whether an agent output may be used."
Every row the agent extracts goes through three gates:

  Gate 1  DOI    The DOI is found in OpenAlex (works/doi:<DOI>) and matches pilot/papers.csv.
  Gate 2  quote  The verbatim quote is found in the paper's text on the PDF page the agent
                 gave (a quote may run onto the next page), and every number the agent wrote
                 (value, value_low, value_high) is written in the quote.
  Gate 3  unit   Numbers: the unit is on the allowed list (pilot/agent/units.csv) and the value
                 is inside the plausible range there. Categories and lists: every value is on
                 the allowed list (pilot/agent/fields.csv).

  Gate 4  meaning  (added 2026-12-10, from the errors found in the student's checks of test sets 1 and 2)
                 A module_cost row with a value is failed when its quote, case or source names a price
                 (MSP, selling or market price) instead of a manufacturing cost, names a materials cost
                 (it may be a materials subtotal, not the whole module), or has a unit with no basis
                 (no per m2, per W, per cell) or a per-energy unit (an LCOE). It is also failed when the
                 same number is printed anywhere in the paper in a pure price context (a price word and no cost word before it). These checks read only the
                 paper's words, so they work even when the agent does not flag the row itself.

A row that fails any gate gets check_status = needs_human_check, with the reasons in gate_notes.
Rows the code cannot verify also go to needs_human_check: evidence = inferred (a judgement)
and evidence = figure_label (a number inside a figure image).
A row that passes stays agent_only: the student still checks it (CLAUDE.md 1.4.2).
The gates never change or delete a value; they only add columns.

Usage (from the repo folder):
    python3 -I pilot/tools/gates.py pilot/out/chang2017a_v1.csv
This writes pilot/out/chang2017a_v1_gated.csv and prints a summary.
"""
import csv
import json
import re
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PILOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))  # lets "import pdftext" work when run with python3 -I
import pdftext  # noqa: E402

FIELDS_CSV = PILOT / "agent" / "fields.csv"
UNITS_CSV = PILOT / "agent" / "units.csv"
PAPERS_CSV = PILOT / "papers.csv"
OPENALEX_CACHE = PILOT / "cache" / "openalex"

EVIDENCE_TYPES = {"quoted", "inferred", "figure_label", "not_reported"}
MIN_QUOTE_CHARS = 15   # shorter quotes (counted without spaces) could match almost anywhere
MAX_QUOTE_CHARS = 400  # the prompt asks for at most 300; some slack for spaces and line breaks
GATE_COLUMNS = ["gate_doi", "gate_quote", "gate_unit", "gate_meaning", "quote_found_page", "gate_notes"]

# Gate 4 word lists (added 2026-12-10). Each comes from an error the student found:
# MSP read as a module cost (kajal2021a, bhati2025b), a materials subtotal read as a module cost (chen2021a,
# sharifi2016a), a cost per module with no area (pourjafari2022a), an LCOE in EUR per kWh (luu2025a).
PRICE_WORDS = re.compile(r"\bMSPs?\b|minimum\s+sustainabl\w*\s+(?:selling\s+)?price|selling\s+price|sales?\s+price"
                         r"|market\s+price|module\s+price", re.I)
MATERIAL_WORDS = re.compile(r"materials?\s+costs?|costs?\s+of\s+(?:the\s+)?(?:raw\s+)?materials?|raw\s+materials?"
                            r"|materials?\s+only|bill\s+of\s+materials?|\bBOM\b", re.I)
PER_ENERGY = re.compile(r"[kmg]wh", re.I)

# ------------------------------------------------------------------ text helpers

# Characters that look different in a PDF but mean the same thing.
SAME_CHARS = str.maketrans({
    "­": "",                                  # soft hyphen
    "‐": "-", "‑": "-", "‒": "-",   # hyphens
    "–": "-", "—": "-", "−": "-",   # en dash, em dash, minus sign
    "‘": "'", "’": "'",                  # curly single quotes
    "“": '"', "”": '"',                  # curly double quotes
})


def normalise(text):
    """Lower case, plain characters, single spaces.

    NFKC turns ligatures (the one-character "fi") and superscripts (m² -> m2) into plain text.
    """
    text = unicodedata.normalize("NFKC", text).translate(SAME_CHARS)
    return re.sub(r"\s+", " ", text).strip().lower()


def compact(text):
    """normalise(), then drop all spaces and hyphens.

    PDF text breaks lines and words in odd places ("com-\\nmercial", "US$41/m2is"), so quotes
    are compared without spaces and hyphens. Every other character must still match.
    """
    return re.sub(r"[\s\-]", "", normalise(text))


NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?|\.\d+")


def numbers_in(text):
    """All numbers written in a text, as floats ("830,000" -> 830000.0)."""
    found = []
    for match in NUMBER.finditer(normalise(text)):
        digits = match.group().replace(",", "")
        try:
            found.append(float(digits))
        except ValueError:
            pass
    return found


def number_in_text(value, text):
    """True if the number `value` (a string such as "107" or "0.70") is written in `text`."""
    target = float(value)
    return any(abs(n - target) <= 1e-9 * max(1.0, abs(target)) for n in numbers_in(text))


def is_number(text):
    """A plain number as the prompt asks for: digits, optional decimal point, no commas."""
    return re.fullmatch(r"\d+(\.\d+)?", text) is not None


def to_int(text):
    text = (text or "").strip()
    return int(text) if text.isdigit() else None


def clean_doi(doi):
    """Lower-case DOI without the https://doi.org/ prefix."""
    doi = (doi or "").strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if doi.startswith(prefix):
            doi = doi[len(prefix):]
    return doi


# ------------------------------------------------------------------ gate 2: quote

def quote_problem(quote):
    """Return why a quote cannot be used at all, or "" if its form is fine."""
    if not quote:
        return "quote is empty"
    if "..." in quote or "…" in quote:
        return "quote contains '...': it must be one continuous piece of text"
    n = len(compact(quote))
    if n < MIN_QUOTE_CHARS:
        return f"quote is too short ({n} characters without spaces; at least {MIN_QUOTE_CHARS})"
    if len(quote) > MAX_QUOTE_CHARS:
        return f"quote is too long ({len(quote)} characters; at most {MAX_QUOTE_CHARS})"
    return ""


def find_quote(quote, pages, pdf_page):
    """Where is the quote in the paper?

    pages: list of page texts (item 0 = PDF page 1). pdf_page: the page the agent gave.
    Returns (status, page, best_match):
      status      "on_page"    on pdf_page (it may start on the page before or end on the next)
                  "other_page" in the paper, but on another page
                  "not_found"  not in the paper text
      page        PDF page where it was found, or None
      best_match  share of the quote found as one continuous piece (1.0 = all of it)
    """
    q = compact(quote)
    cpages = [compact(p) for p in pages]

    def is_on(page):  # page is 1-based
        i = page - 1
        if not 0 <= i < len(cpages):
            return False
        if q in cpages[i]:
            return True
        if i + 1 < len(cpages):  # starts on this page, ends on the next one
            k = (cpages[i] + cpages[i + 1]).find(q)
            if k != -1 and k < len(cpages[i]):
                return True
        if i >= 1:  # starts on the page before, ends on this one
            k = (cpages[i - 1] + cpages[i]).find(q)
            if k != -1 and k + len(q) > len(cpages[i - 1]):
                return True
        return False

    if pdf_page is not None and is_on(pdf_page):
        return "on_page", pdf_page, 1.0
    for page in range(1, len(cpages) + 1):
        if is_on(page):
            return "other_page", page, 1.0
    whole = "".join(cpages)
    match = SequenceMatcher(None, q, whole, autojunk=False).find_longest_match(0, len(q), 0, len(whole))
    return "not_found", None, (match.size / len(q) if q else 0.0)


# ------------------------------------------------------------------ gate 3: unit and allowed values

def check_number(row, allowed_units):
    """Gate 3 for numbers. Returns ("pass" or "fail", list of problems)."""
    problems = []
    values = {}
    for col in ("value", "value_low", "value_high"):
        v = row.get(col, "").strip()
        if not v:
            continue
        if is_number(v):
            values[col] = float(v)
        else:
            problems.append(f"{col} '{v}' is not a plain number")
    if not row.get("value", "").strip():
        problems.append("value is empty")
    unit = row.get("unit", "").strip()
    if unit not in allowed_units:
        problems.append(f"unit '{unit}' is not on the allowed list in units.csv")
    elif "value" in values:
        low, high = allowed_units[unit]
        if not low <= values["value"] <= high:
            problems.append(f"value {row['value']} {unit} is outside the plausible range {low:g} to {high:g} [A]")
    if "value" in values and values.get("value_low", values["value"]) > values["value"]:
        problems.append("value_low is larger than value")
    if "value" in values and values.get("value_high", values["value"]) < values["value"]:
        problems.append("value_high is smaller than value")
    return ("fail" if problems else "pass"), problems


def check_category(value, spec):
    """Gate 3 for categories and lists. Returns ("pass" or "fail", list of problems)."""
    if not value:
        return "fail", ["value is empty"]
    allowed = {a.strip().lower() for a in spec["allowed_values"].split("|")}
    items = [x.strip().lower() for x in value.split(";")] if spec["kind"] == "list" else [value.lower()]
    bad = [x for x in items if x not in allowed]
    if bad:
        return "fail", [f"value {bad} is not on the allowed list for {spec['field']}"]
    return "pass", []


# ------------------------------------------------------------------ one row, all gates

PRICE_WINDOW = 150  # characters before the value in which the nearest cost or price label is looked for
COST_WORDS = re.compile(r"manufacturing\s+costs?|production\s+costs?|module\s+costs?|direct\s+costs?|\bMC\b"
                        r"|cost\s+of\s+ownership", re.I)


LABELS = (("price", PRICE_WORDS), ("materials", MATERIAL_WORDS), ("cost", COST_WORDS))


def number_pattern(value):
    return re.compile(r"(?<![\d.])" + re.escape(value.strip()) + r"(?![\d])")


def label_near(text, start, end):
    """The kind of the cost or price label nearest to the number at text[start:end].

    The last label before the number wins; if there is none before it, the first label after it.
    Returns "price", "materials", "cost" or None.
    """
    before = [(m.end(), kind) for kind, rx in LABELS for m in rx.finditer(text[:start])]
    if before:
        return max(before)[1]
    after = [(m.start(), kind) for kind, rx in LABELS for m in rx.finditer(text[end:])]
    return min(after)[1] if after else None


def value_called_a_price(value, pages):
    """PDF pages (1-based) where the same number is printed in a pure price context.

    Pure price context: in the PRICE_WINDOW characters before the number there is a price word and no cost or
    materials word at all. So "an MSP of US$ 0.21" counts, "manufacturing cost ($31.7 per m2) and the MSP" does
    not, and a table that has both "Manufacturing cost" and "MSP" columns does not (the quote check and the
    agent's own flag deal with tables).
    """
    if not value or not is_number(value) or not pages:
        return []
    hits = []
    for n, text in enumerate(pages, start=1):
        for m in number_pattern(value).finditer(text):
            before = text[max(0, m.start() - PRICE_WINDOW): m.start()]
            if PRICE_WORDS.search(before) and not COST_WORDS.search(before) and not MATERIAL_WORDS.search(before):
                hits.append(n)
                break
    return hits


def meaning_problems(row, pages=None):
    """Gate 4: problems with what a module_cost value means, read from the paper's words.

    Returns None when the gate does not apply (not a module_cost row with a value), else a list (empty = pass).
    In the quote, the label nearest to the number decides (price, materials or cost), so a sentence that names
    a materials cost and then the whole module cost is not failed. If the number is not found in the quote, any
    label in the quote counts. The case name is read too. The agent's own note is never read.
    """
    if (row.get("field", "").strip() != "module_cost" or row.get("evidence", "").strip() == "not_reported"
            or not row.get("value", "").strip()):
        return None
    quote, case, value = row.get("quote", ""), row.get("case", ""), row.get("value", "").strip()
    unit = row.get("unit", "").strip()
    m = number_pattern(value).search(quote) if is_number(value) else None
    if m:
        kinds = {label_near(quote, m.start(), m.end())}
    else:
        kinds = {kind for kind, rx in LABELS if rx.search(quote)}
    kinds |= {kind for kind, rx in LABELS[:2] if rx.search(case)}
    problems = []
    if "price" in kinds:
        problems.append("module_cost quote or case labels the number as a price (MSP, selling or market price), "
                        "not a manufacturing cost")
    else:
        hits = value_called_a_price(value, pages)
        if hits:
            problems.append(f"the same number is called a price (MSP, selling or market price) on PDF page(s) "
                            f"{', '.join(map(str, hits))}: check it is a manufacturing cost")
    if "materials" in kinds:
        problems.append("module_cost quote or case labels the number as a materials cost: check it is the whole "
                        "module cost, not a materials subtotal")
    if unit and "/" not in unit and " per " not in f" {unit.lower()} ":
        problems.append(f"module_cost unit '{unit}' has no basis (per m2, per W or per cell)")
    if PER_ENERGY.search(unit):
        problems.append(f"module_cost unit '{unit}' is per unit of energy (an LCOE), not a manufacturing cost")
    return problems


def check_row(row, fields, units, pages, doi_info, expected_doi):
    """Run the three gates on one extracted row. Returns the new columns as a dict.

    fields: rows of fields.csv by field name. units: {field: {unit: (min, max)}}.
    pages: page texts of the paper, or None. doi_info: {doi: {"found": bool, ...}}.
    expected_doi: the study's DOI in papers.csv, or None if the study is not there.
    """
    notes = []
    field = row.get("field", "").strip()
    spec = fields.get(field)
    kind = spec["kind"] if spec else ""
    evidence = row.get("evidence", "").strip()
    quote = row.get("quote", "").strip()
    value = row.get("value", "").strip()

    # Gate 1: DOI
    doi = clean_doi(row.get("doi", ""))
    info = doi_info.get(doi, {})
    if not info.get("found"):
        gate_doi = "fail"
        notes.append(f"DOI not found in OpenAlex ({info.get('error', 'no lookup')})")
    elif expected_doi is None:
        gate_doi = "fail"
        notes.append("study_id is not in pilot/papers.csv")
    elif doi != clean_doi(expected_doi):
        gate_doi = "fail"
        notes.append(f"DOI differs from pilot/papers.csv ({expected_doi})")
    else:
        gate_doi = "pass"

    # Gate 2: quote
    found_page = ""
    if evidence not in EVIDENCE_TYPES:
        gate_quote = "fail"
        notes.append(f"evidence '{evidence}' is not one of {sorted(EVIDENCE_TYPES)}")
    elif evidence == "not_reported":
        gate_quote = "skip"
        if quote:
            gate_quote = "fail"
            notes.append("a not_reported row must have an empty quote")
    elif quote_problem(quote):
        gate_quote = "fail"
        notes.append(quote_problem(quote))
    elif pages is None:
        gate_quote = "fail"
        notes.append("no saved full text for this study, so the quote cannot be checked")
    else:
        status, at_page, best = find_quote(quote, pages, to_int(row.get("pdf_page")))
        found_page = at_page or ""
        if status == "on_page":
            gate_quote = "pass"
        elif status == "other_page":
            gate_quote = "fail"
            notes.append(f"quote is on PDF page {at_page}, not on page {row.get('pdf_page', '')}")
        else:
            gate_quote = "fail"
            notes.append(f"quote not found in the paper text (longest matching piece: {best:.0%} of the quote)")
        if gate_quote == "pass" and evidence == "quoted" and kind == "number":
            for col in ("value", "value_low", "value_high"):
                v = row.get(col, "").strip()
                if v and is_number(v) and not number_in_text(v, quote):
                    gate_quote = "fail"
                    notes.append(f"{col} {v} is not written in the quote")

    # Gate 3: unit and allowed values
    if spec is None:
        gate_unit = "fail"
        notes.append(f"field '{field}' is not in pilot/agent/fields.csv")
    elif evidence == "not_reported":
        gate_unit = "skip"
        if kind == "number" and value:
            gate_unit = "fail"
            notes.append("a not_reported number must have an empty value")
        elif kind != "number" and value.lower() not in ("", "not stated"):
            gate_unit = "fail"
            notes.append("a not_reported category must be empty or 'not stated'")
    elif kind == "number":
        gate_unit, problems = check_number(row, units.get(field, {}))
        notes += problems
    elif kind in ("category", "list"):
        gate_unit, problems = check_category(value, spec)
        notes += problems
    else:  # free text
        gate_unit = "pass" if value else "fail"
        if not value:
            notes.append("value is empty")

    # Gate 4: meaning of a module_cost value
    meaning = meaning_problems(row, pages)
    gate_meaning = "skip" if meaning is None else ("fail" if meaning else "pass")
    notes += meaning or []

    # Rows the code cannot verify always go to a person.
    if evidence == "inferred":
        notes.append("inferred value: a person must confirm it")
    if evidence == "figure_label":
        notes.append("number read from a figure image: code cannot check it")
    agent_flag = row.get("check_status", "").strip() == "needs_human_check"
    if agent_flag:
        notes.append("the agent flagged this row itself (see note)")

    failed = "fail" in (gate_doi, gate_quote, gate_unit, gate_meaning)
    needs_human = failed or agent_flag or evidence in ("inferred", "figure_label")
    return {
        "gate_doi": gate_doi,
        "gate_quote": gate_quote,
        "gate_unit": gate_unit,
        "gate_meaning": gate_meaning,
        "quote_found_page": found_page,
        "gate_notes": "; ".join(notes),
        "check_status": "needs_human_check" if needs_human else "agent_only",
    }


# ------------------------------------------------------------------ gate 1: OpenAlex lookup

MACOS_CERTS = Path("/etc/ssl/cert.pem")


def https_context():
    """An HTTPS context that checks server certificates.

    The python.org Python on macOS has no certificate list of its own until its
    "Install Certificates" step runs, and that step installs a package (not allowed without
    Havid). So we also load the certificate list that ships with macOS. Checking stays on.
    """
    context = ssl.create_default_context()
    if MACOS_CERTS.exists():
        context.load_verify_locations(cafile=str(MACOS_CERTS))
    return context


def openalex_lookup(doi):
    """Look the DOI up in OpenAlex once and keep the reply in pilot/cache/openalex/.

    No API key is used, so this never touches .env.
    """
    OPENALEX_CACHE.mkdir(parents=True, exist_ok=True)
    cache_file = OPENALEX_CACHE / (re.sub(r"[^a-z0-9._-]", "_", doi) + ".json")
    if cache_file.exists():
        work = json.loads(cache_file.read_text(encoding="utf-8"))
    else:
        url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="/")
        try:
            with urllib.request.urlopen(url, timeout=30, context=https_context()) as reply:
                work = json.loads(reply.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return {"found": False, "error": "not in OpenAlex" if err.code == 404 else f"HTTP {err.code}"}
        except (urllib.error.URLError, TimeoutError) as err:
            return {"found": False, "error": f"OpenAlex not reachable: {err}"}
        cache_file.write_text(json.dumps(work, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"found": True, "openalex_id": work.get("id"), "title": work.get("title"),
            "year": work.get("publication_year")}


# ------------------------------------------------------------------ run on a file

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_rules(fields_csv=FIELDS_CSV, units_csv=UNITS_CSV):
    """Rules of the extraction gates; stack_gates.py passes the device-stack rule files instead."""
    fields = {r["field"]: r for r in read_csv(fields_csv)}
    units = {}
    for r in read_csv(units_csv):
        units.setdefault(r["field"], {})[r["unit"]] = (float(r["min"]), float(r["max"]))
    papers = {r["study_id"]: r for r in read_csv(PAPERS_CSV)}
    return fields, units, papers


def print_summary(rows, out_path):
    print(f"{len(rows)} rows -> {out_path}")
    for gate in ("gate_doi", "gate_quote", "gate_unit"):
        counts = {}
        for r in rows:
            counts[r[gate]] = counts.get(r[gate], 0) + 1
        print(f"  {gate:<10} " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    flagged = [r for r in rows if r["check_status"] == "needs_human_check"]
    print(f"  needs_human_check: {len(flagged)} of {len(rows)}; "
          f"agent_only (passed, student still checks): {len(rows) - len(flagged)}")
    for r in flagged:
        print(f"    - {r['field']} [{r['case']}]: {r['gate_notes']}")


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python3 -I pilot/tools/gates.py pilot/out/<study_id>_v1.csv")
    in_path = Path(argv[1])
    rows = read_csv(in_path)
    fields, units, papers = load_rules()

    dois = sorted({clean_doi(r.get("doi", "")) for r in rows} - {""})
    doi_info = {doi: openalex_lookup(doi) for doi in dois}
    pages_by_study = {}
    for study_id in sorted({r["study_id"] for r in rows}):
        paper = papers.get(study_id, {})
        pdf = PILOT / paper["fulltext_file"] if paper.get("fulltext_file") else None
        pages_by_study[study_id] = pdftext.load_pages_with_si(pdf) if pdf and pdf.exists() else None

    out_rows = []
    for row in rows:
        expected = papers[row["study_id"]]["doi"] if row["study_id"] in papers else None
        result = check_row(row, fields, units, pages_by_study.get(row["study_id"]), doi_info, expected)
        out_rows.append({**row, **result})

    out_path = in_path.with_name(in_path.stem + "_gated.csv")
    columns = list(rows[0].keys()) + [c for c in GATE_COLUMNS if c not in rows[0]]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(out_rows)
    print_summary(out_rows, out_path)


if __name__ == "__main__":
    main(sys.argv)
