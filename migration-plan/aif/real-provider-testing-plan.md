# AIF and KCC end to end against the real providers, locally

## How the switch from mock to real actually happens

This was the thing worth finding out, and it is simpler than expected.

A provider's base URL is **not** in its OpenAPI -- every spec carries
`https://provider.example.invalid` with the note *"configure the provider
service base URL"*. It is **not** in the adapter YAML either. It lives in the
Sunbird registry, read back by `providerrecord.go:344` as `owner.BaseURL` with a
per-binding override.

What writes that record is `helmcharts/quick-start/bin/setup.py`, which declares
per provider what it reads from the environment:

```
"aif": { "needs": ["AIF_BASE_URL", "AIF_API_KEY"] }
"kcc": { "needs": ["KCC_BASE_URL", "KCC_TOKEN_URL", "KCC_ENTITY_TYPE",
                   "KCC_USER_ID", "KCC_PASSWORD", "KCC_ENCRYPTION_KEY"] }
```

So pointing the stack at a real provider is: export the real values, re-run
`setup.py`, done. **No file is edited and no code changes.** The API key is not
even registered -- the adapter reads it straight from the environment through
`headerValueEnv: AIF_API_KEY`.

That also means the mock containers do not have to be stopped. They simply stop
being addressed, because the registry now names a different host.

## Credentials

Source: `/Users/manju/Documents/Projects/OpenAgriNet/credentials/`, holding
`AIF/.env`, `KCC/.env` and `dev-bv-credentials.md`.

**Handling, no exceptions.** Values are loaded into the environment of the
process that needs them and nowhere else. They are never written into a repo
file, never printed to a terminal, never put in a commit, an issue or a chat
reply. The credentials directory is outside every repo and stays there. Before
any commit, the diff is scanned for the values and for the hosts.

### AIF -- complete

| Variable | Status |
|---|---|
| `AIF_BASE_URL` | present (host held in the credentials file, not repeated here) |
| `AIF_API_KEY` | present |

Both of `needs` are satisfied. AIF can be registered as-is.

### KCC -- three gaps, all in naming

| setup.py needs | Credentials file has | Gap |
|---|---|---|
| `KCC_BASE_URL` | `KCC_BASE_URL` | none |
| `KCC_ENTITY_TYPE` | `KCC_ENTITY_TYPE` | none |
| `KCC_USER_ID` | `KCC_USER_ID` | none |
| `KCC_PASSWORD` | `KCC_PASSWORD` | none |
| `KCC_ENCRYPTION_KEY` | `KCC_SECRET_KEY` | **renamed on load** |
| `KCC_TOKEN_URL` | `KCC_TOKEN_URL ` | **trailing space in the key, will not load** |
| `KCC_ENCRYPTION_IV` | `KCC_IV` | **renamed on load.** Resolved 2026-12-01: the IV is configurable and required. Without `envelopeIvEnv` naming it the adapter falls back to the key's first block and KCC answers "Unable to decrypting payload" |

The `KCC_TOKEN_URL` value is 26 characters, the exact length of
`/kccintegration/auth/token`. If it is a path rather than an absolute URL,
`setup.py` needs the absolute form. Verify before running, not during.

The arrival of a 32-character key and a 16-character IV closes what the KCC plan
called its **one remaining blocker** -- the AES key and its IV rule.

## Safety, and what needs a decision

**KCC's base URL is production.** the KCC plan records the host and says so in as many words. Running the KCC scenarios means logging
in to a live government system with real credentials and **sending a real SMS to
a real mobile**. Nothing is sent there without an explicit go-ahead naming KCC.

**AIF's host is a third-party integrator domain**, and whether it is their
UAT or their production is not something the credentials file states.
Confirm before the first call.

**The OTP is the blocking constraint for both.** AIF and KCC both deliver a
single-use OTP by SMS to the farmer's registered mobile. Neither can be driven
unattended: the run pauses and someone has to read the code off the handset and
supply it inside the window -- 10 minutes for AIF, 5 for KCC.

## Execution

### Phase 0 -- fix the naming, verify nothing

Build the environment from the credential files with the two renames applied,
confirm every name in `needs` is populated, and confirm the token URL is
absolute. No network call. This phase fails loudly rather than registering a
half-configured provider.

### Phase 1 -- stack up on mocks, unchanged

`docker compose -f docker-compose.yml -f docker-compose.pilot.yml up -d` from
`bharat-oan-api`. Never `--remove-orphans`. Confirm `/api/token` answers and one
mock AIF question completes, so that a later failure is attributable to the
switch and not to the stack.

### Phase 2 -- register the real providers

Re-run `bin/setup.py` with the real environment. Then **prove the switch took
effect before trusting any result**: read the registry record back and confirm
the AIF base URL is the real provider host and not the mock.

### Phase 3 -- AIF, attended

Read-only throughout; AIF publishes no call that writes.

| # | Scenario | Expected |
|---|---|---|
| A1 | OTP to the real beneficiary | `challenge.issued`, 10-minute `expiresAt`, status `DRAFT` |
| A2 | Verify with the OTP read off the handset | `applicant.name`, status `ACTIVE`, session captured in Redis |
| A3 | Loan status for the real application | a bare JSON string, e.g. `"Disbursed"` |
| A4 | Grievance status, same conversation | answered from the same session via `sessionBindingKey`, no second OTP |
| A5 | Wrong OTP | clean refusal, no session |
| A6 | Status with no session | "session expired", not a 500 |
| A7 | Status for a different beneficiary than the session holds | refused by `sessionBindAt` |

A4 is the one worth watching: it is the only place a session crosses from
`SchemeApplication` to `Grievance`, and it has only ever run against a mock.

### Phase 4 -- KCC, attended, and only on an explicit go-ahead

| # | Scenario | Expected |
|---|---|---|
| K1 | OTP request | `requestID`, `expiresIn` as the string `"300"` |
| K2 | Status with the OTP | both known applications returned |
| K3 | Ask about one application | answered from cache, **zero** upstream calls |
| K4 | The rejected application | upstream says `DRAFT`; the tool must still say rejected, on `rejectionReason` |
| K5 | A different mobile at the status call than at OTP request | refused before it reaches KCC |
| K6 | OTP older than five minutes | expired, and our own ticket expired with it |

K4 is the real test. The mock returns `REJECTED` outright, so the `DRAFT` plus
`rejectionReason` path that production actually takes has never once been
exercised. K3 matters for the same reason: it is the claim that `select` makes
no call, and only a real upstream can falsify it.

### Phase 5 -- the UI

`OAN-UI`, branch `bh-dev`, run against the local API. This corrects an earlier
finding in this migration that there is no local chat frontend -- there is, it
is just a separate repository. Re-run A1 to A4 through it, because the chat
layer has its own routing faults that the tool layer does not show.

## What would make a result untrustworthy

- A scenario that passes without Phase 2 being proven. Confirm the registry
  first; a mock answering a question looks identical to a provider answering it.
- An OTP reused across scenarios. Both providers spend it once.
- A green run on AIF read as covering KCC. They share no code path, no auth
  model and no response shape.

## Run of 2026-12-01 -- what the real provider changed

Local stack, AIF registered at its real base URL. The registry row moved from
`http://mock-aif:9103` to the real host and `mock-aif`'s log stops at the
pre-switch baseline, so every result below came from the provider.

Eight of nine scenarios verified. Two defects found, both invisible against the
mock, both the same root cause.

| Scenario | Result |
|---|---|
| A1 OTP send, tool layer | passes; the masked mobile is one only the provider knows |
| A1 OTP send, local UI | passes; the whole chain, rendered in Hindi |
| A5 wrong OTP | **was broken**, now "AIF did not accept that OTP." |
| N1 unknown beneficiary | **was broken**, now "AIF holds no beneficiary with that id." |
| N2 non-numeric id, N3 empty id, N4 malformed OTP | refused at the tool layer, no call spent |
| A6 status with no session | clean NACK, not a 500 |
| A4 grievance with no session | the `sessionBindingKey` miss is handled |

### The defect

AIF states a refusal in the **status line**, not only in the body: a wrong OTP
is `400` and an unknown beneficiary is `404`, each carrying its reason in
`Message`. The binding declared no `answerStatuses`, so the adapter never handed
either body to the mapping. It reported a provider that had answered as an
unreachable one, and the farmer was told to try again later instead of being
told what was actually wrong -- a wrong code, or an id AIF does not hold.

`init.yaml` already had both answers written and waiting; they were simply never
reached. The fix is one line on the AIF provider block,
`answerStatuses: "400,404"`, which is the same reasoning KHC's block already
carries. `401` is deliberately excluded: that is our own apiKey being refused,
which is an outage and not the farmer's answer.

The mock returns `200` with `Success: false` on both paths, which is why neither
defect could appear before this run. That is the general lesson: a mock that
answers `200` for every refusal cannot exercise status-line handling at all.

## Parked

Three scenarios need a live session, which needs an OTP read off the handset
inside its ten-minute window:

- **A2** verify the OTP
- **A3** loan status -- also needs a loan application number, which
  `dev-bv-credentials.md` does not carry
- **A7** status for a different beneficiary than the session holds, the check
  `sessionBindAt` exists for

The KCC phase is parked with them. Its three naming gaps are known --
`KCC_SECRET_KEY` against the expected `KCC_ENCRYPTION_KEY`, `KCC_IV` against
`KCC_ENCRYPTION_IV`, and a `KCC_TOKEN_URL` recorded as the note
`KCC_BASE_URL + /auth/token` rather than a resolved URL -- and the loader
already applies all three. What is not settled is that KCC's base URL is
production infrastructure, so that phase needs its own go-ahead.
