# Personal agent (Bharati assistant profile) — design

Status: approved in conversation 2026-12-03. Branch `feat/personal-agent`.

## Intent

Reuse the voice surface (`POST /v1/chat/completions`) for a personal-assistant flow. Bharati keeps her persona and all
advisory skills, but the session must not behave or sound like a phone call: no greeting/closing ritual, no feedback
ask, no "end the call", never sets `end_interaction`. Adds a mock transaction skill (ID-based lookup) available only
to this profile, for demos and tests before a real transaction backend exists.

## Goals

- New manifest agent `assistant`, selected per request; existing `voice` behaviour byte-identical.
- Global prompt in 7 languages: en, hi, ta, kn, mr, te, ml. The other voice languages (bn, gu, pa, od) get the English
  prompt with their language name written in (no render-time variable).
- Skill `transaction.lookup` with a deterministic mock tool; never visible to `chat` or `voice`.

## Non-goals

- No new endpoint, no new agent module, no change to Sarvam's `{audio, end_interaction, language}` output.
- No real transaction backend; no writes (lookup only).

## Anti-goals

- Assistant replies that mention calls, helplines, hold, feedback or ending the session.
- Invented transaction records for unknown IDs.

## Approaches considered

1. **Assistant profile in the manifest, same voice code (chosen).** Prompt + manifest entry + ~15 lines to pick the
   agent from a header. Reuses voice skill texts (they carry no call wording; all call behaviour is in the global
   prompt and `feedback.collect`).
2. Wrapper proxy outside the API. Rejected: the router keeps only the last user message, so a wrapper cannot replace
   the system prompt; the Bharati call prompt keeps running; the mock skill cannot be attached.
3. Separate agent module and route. Rejected for now: ~150 copied lines that drift from voice; only needed if output
   format must differ from Sarvam's.

## Decisions

- Selection: optional header `X-Call-Type: voice|assistant`, default `voice`; unknown value → HTTP 400.
- Assistant agent: `prompt_dir: assistant`, `prompt_stem: assistant`, `skill_variant: voice`, `layout: slots`,
  `languages` = voice's 11, `enabled_skills` = voice's list minus `feedback.collect`, plus `transaction.lookup`;
  `preloaded_skills: all`; same `skill_bindings` as voice.
- Minimal change (user, 2026-12-03): do not disturb the voice agent. No catalog code change: the mock skill is one English
  file with symlinks for the other languages. bn, gu, pa, od are
  plain copies of the English prompt with the language name written in (`assistant_{lang}.md`).
  Voice prompts, voice skill texts and `voice_agent` untouched.
- Per-language assistant prompts are derived from the existing translated `voice_{lang}.md` with the same cuts
  (feedback slots, End Interaction protocol, helpline/calling lines, "end the call" disambiguation, phone hold
  wording, language lock) — not fresh translations.
- Mock data (Claude's call, generic until the user names the transaction): record fields
  `id, type, status, amount, date, next_step` in `assets/mocks/transactions.json`; lookup normalises the ID
  (upper-case, strip spaces/hyphens); unknown → `{"status": "not_found"}`.

## Left to the builder

Exact prompt wording within the cuts above; fixture contents (5–10 records); test fixture style.

## Not verified

Reply quality for bn/gu/pa/od callers on the English common prompt; Gemma's adherence to "no call wording".
