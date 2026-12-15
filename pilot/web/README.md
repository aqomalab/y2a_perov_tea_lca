# Paper2Cost web version (for the judges)

Agent code (Claude), 2026-12-15, at the supervisor's suggestion in the meeting of 2026-12-15 (a website with one
input box, on Cloudflare, with an API key from his group). The student reviews it.

- `build_data.py` reads the frozen agent's data (Chang 2017 Seq C, tools, CPI, layer map, and 54 price lines that
  the frozen agent wrote and that passed the quote gate) into `data.json`. Only short quotes; no full texts.
- `prompt_web_v1.md` is the web prompt (adapted from `prompt_swap_v4`; numbers only by library `lib_id`).
- `engine.js` ports the cost engine (model.py, chang_coo.py, run_swap.py) and the quote gate. Check 2026-12-15:
  the cao2022a frozen swap table gives nominal 397.58 / 397.52 / 395.52 USD2025/m2 in JavaScript, the same as
  Python (out/cao2022a_swap_v4_cost.csv); Monte Carlo differs only by sampling noise.
- `build.py` makes `dist/worker.js` (one file for Cloudflare) and `dist/index.html` (local test with `?mock=1`).

Deploy (the owner of the Cloudflare account does this; nobody pastes the key into chat or code):
1. dash.cloudflare.com -> Workers & Pages -> Create -> Worker -> name `tracecost` -> Deploy.
2. Edit code -> select all -> paste `dist/worker.js` -> Deploy.
3. Settings -> Variables and Secrets -> Add -> type Secret: `ANTHROPIC_API_KEY` (from Havid) and `ACCESS_CODE`
   (any word; give it to the judges). Deploy.
4. Open `https://paper2cost.pages.dev`, upload one paper, and check the result.

Limits: not evaluated like the frozen agent (the 98.0 % is for prompt_swap_v4 offline); prices only from the
54-line library, so a material that is not in it is not costed and the cost is a lower bound; new tool types are
not costed.
