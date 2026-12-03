# Personal Agent Implementation Plan (high level)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An `assistant` profile on the voice surface: Bharati persona and advisory skills without call behaviour, plus an assistant-only mock transaction lookup.

**Architecture:** New manifest agent reusing voice's skill texts and slot layout, with its own global prompts (7 languages + common fallback). A request header picks the agent; the voice agent object, streaming and output format are unchanged.

**Tech Stack:** Python, FastAPI, pydantic-ai, Jinja2 prompt assets, pytest.

**Spec:** `docs/superpowers/specs/2026-12-03-personal-agent-design.md`

## Global Constraints

- `voice` agent prompt output for every language must stay byte-identical to `main`/`bh-dev`.
- Assistant prompts: no call wording (call, caller, helpline, hold, feedback, goodbye ritual, end the call); never sets `end_interaction`.
- Own prompts for exactly: en, hi, ta, kn, mr, te, ml. Common prompt for bn, gu, pa, od.
- `transaction.lookup` and `mock_transaction_lookup` enabled only for `assistant`.
- Commits: no Claude `Co-Authored-By` / attribution lines.
- Test command base: `python -m pytest -q`.

## Review Focus

- Unknown `X-Call-Type` value (e.g. `Assistant ` with case/space, `foo`) → case/space normalised; truly unknown → 400, not silent voice.
- ID spoken loosely ("ab 12-34", lowercase) → normalised lookup still finds `AB1234`.
- Caller language with no own prompt (bn) → common prompt renders, contains reply language name "Bengali".
- Same `X-Session-ID` switching call type between turns → loaded skills restricted to the new agent's permitted set (no `transaction.lookup` leak into voice).
- "Thanks" / "bye" in assistant → reply without end-session wording; `end_interaction` stays false.

---

### Task 1: Common-prompt fallback in the catalog

**Files:**
- Modify: `agents/skill_catalog.py` (`AgentConfig`, `global_path`, `front_matter`, `_validate_language_assets`)
- Test: `tests/test_assistant_profile.py` (new)

**Interfaces:**
- Produces: `AgentConfig.common_prompt: str | None = None`; `SkillCatalog.global_path(language, agent) -> str` returns `{prompt_dir}/{stem}_{language}.md` if present, else `{prompt_dir}/{stem}_{common_prompt}.md` when set. Same rule for skill documents.

- [ ] Write failing tests on a temp prompt tree: `test_common_fallback_global`, `test_common_fallback_skill`, `test_no_fallback_without_common_prompt` (still raises `Missing global prompt`).
- [ ] Run, expect FAIL.
- [ ] Implement fallback; validation accepts missing per-language file only when the common file exists.
- [ ] Run new tests + `tests/test_skills.py tests/test_prompt_structure.py tests/test_prompt_language_contract.py`, expect PASS.
- [ ] Commit `feat(catalog): common prompt fallback for agents`.

### Task 2: Mock transaction tool and skill

**Files:**
- Create: `agents/tools/mock_transaction.py`, `assets/mocks/transactions.json`
- Create: `assets/prompts/skills/transaction/lookup/voice/lookup_en.md`, `.../voice/lookup_common.md` (front matter `summary`; blocks `route` and `workflow`)
- Modify: `agents/tools/__init__.py` (register in `TOOLS`), `assets/prompts/manifest.yaml` (skill `transaction.lookup`, `tools: [mock_transaction_lookup]`)
- Test: `tests/test_mock_transaction.py` (new)

**Interfaces:**
- Produces: `async def mock_transaction_lookup(ctx: RunContext[FarmerContext], transaction_id: str) -> dict` — found: `{"status": "found", "record": {id, type, status, amount, date, next_step}}`; else `{"status": "not_found", "transaction_id": <normalised>}`. Registered `Tool(..., takes_ctx=True, strict=False)`.

- [ ] Failing tests: `test_lookup_known_id`, `test_lookup_normalises_id` (`"ab 12-34"` → `AB1234`), `test_lookup_unknown_id`, `test_not_enabled_for_chat_or_voice`.
- [ ] Run, expect FAIL.
- [ ] Implement tool (fixture loaded once), skill texts (ask for ID if missing; read back status, amount, next step; never invent), manifest entry, registration.
- [ ] Run tests + skills suite, expect PASS.
- [ ] Commit `feat(tools): mock transaction lookup skill`.

### Task 3: Assistant agent and prompts

**Files:**
- Modify: `assets/prompts/manifest.yaml` (agent `assistant`, per spec Decisions; `common_prompt: common`)
- Create: `assets/prompts/assistant/assistant_{en,hi,ta,kn,mr,te,ml}.md`, `assets/prompts/assistant/assistant_common.md`
- Test: `tests/test_assistant_profile.py`

**Interfaces:**
- Consumes: Task 1 fallback, Task 2 skill blocks `route`/`workflow` (each assistant prompt places both via `skill_part('transaction.lookup', ...)`).
- Produces: agent id `assistant`; prompts read context var `reply_language` (English language name).

- [ ] Failing tests: `test_assistant_renders_all_languages` (11 codes), `test_assistant_prompt_has_no_call_wording` (regex over rendered en/hi/common for call|caller|helpline|feedback|end the call, plus the hi equivalents present in `voice_hi.md`), `test_assistant_excludes_feedback`, `test_common_prompt_uses_reply_language`.
- [ ] Run, expect FAIL.
- [ ] Derive each language prompt from its `voice_{lang}.md` with the spec's cuts; write common from en with `Reply in {{reply_language}}`.
- [ ] Run tests + skills suite, expect PASS.
- [ ] Commit `feat(prompts): assistant profile prompts`.

### Task 4: Pick the profile per request

**Files:**
- Modify: `app/voice/router.py` (header), `app/voice/completions.py` (pass through), `app/voice/service.py:181` (`SkillState(agent=...)`), `agents/voice.py` (`get_voice_system_prompt` adds `reply_language`), `app/voice/languages.py`
- Test: `tests/test_voice_surface.py`, `tests/test_assistant_profile.py`

**Interfaces:**
- Produces: header `X-Call-Type` (optional, default `voice`, values `voice|assistant`, stripped + lower-cased; else 400); `reply_language_name(code: str) -> str` in `app/voice/languages.py` (11 codes, `od` → `Odia`); `call_type: str = "voice"` kwarg threaded router → completions → service.

- [ ] Failing tests: `test_call_type_default_voice`, `test_call_type_assistant_selects_agent`, `test_call_type_invalid_400`, `test_voice_prompt_unchanged` (snapshot of voice render vs pre-change), `test_switching_call_type_drops_assistant_skills`, `test_assistant_never_ends_interaction`.
- [ ] Run, expect FAIL.
- [ ] Implement threading and `reply_language` context.
- [ ] Run full voice + skills suites, expect PASS.
- [ ] Commit `feat(voice): X-Call-Type selects assistant profile`.

### Task 5: Docs and live probe

**Files:**
- Modify: `docs/skills.md` (assistant agent, common fallback, `X-Call-Type`)
- Handbook (outside repo): `DPG_Docs/engineering-handbook/008-bharti-voice-assistant/` note, state what was not verified.

- [ ] Update docs.
- [ ] Live probe via `backend-dev/backend.sh bh`: one en and one hi assistant turn with a fixture ID, one "thanks"; quote output.
- [ ] Commit `docs: assistant profile`.
