# Deploying the real-provider integrations

What a cluster needs that a repository cannot carry. No value appears here, and
none should: this is names, order and gotchas.

## The renames

Not one credential file names its variables the way the stack reads them. The
local runner applies these on load; a cluster has no such runner, so whoever
writes the secrets applies them by hand. This is the single most likely thing
to go wrong, because every symptom of getting it wrong looks like something
else -- a decryption failure, an outage, a provider that holds no record.

| Provider | The file says | The stack reads |
|---|---|---|
| KCC | `KCC_SECRET_KEY` | `KCC_ENCRYPTION_KEY` |
| KCC | `KCC_IV` | `KCC_ENCRYPTION_IV` |
| KCC | `KCC_TOKEN_URL` (a note, `KCC_BASE_URL + /auth/token`) | `KCC_TOKEN_URL`, resolved to an absolute URL |
| PM-KISAN | `PM_KISAN_BASE_URL` | `PMKISAN_BASE_URL` |
| PM-KISAN | `PM_KISAN_BASE_OTP_URL` | `PMKISAN_CHATBOT_BASE_URL` |
| PM-KISAN | `GRIEVANCE_KEY_1` | `PMKISAN_GRIEVANCE_KEY` |
| PM-KISAN | `GRIEVANCE_KEY_2` | `PMKISAN_GRIEVANCE_IV` |
| PM-KISAN | `PM_KISSAN_TOKEN` | `PMKISAN_OTP_TOKEN` |
| PM-KISAN | `PMKISAN_GRIEVANCE_TOKEN` | `PMKISAN_SERVICE_TOKEN` |
| PMFBY | `PMFBY_APP_ACCESS_UID` | `PMFBY_ACCESS_UID` |
| PMFBY | `PMFBY_APP_ACCESS_PWD` | `PMFBY_ACCESS_PWD` |
| PMFBY | -- (no token URL in the file) | `PMFBY_TOKEN_URL` = `PMFBY_BASE_URL` + `/krphapi/FGMS/NICUsersLogin` |
| PMFBY | -- (no token URL in the file) | `PMFBY_NIC_TOKEN_URL` = `PMFBY_BASE_URL` + `/api/v2/external/service/login` |
| PMFBY | `PMFBY_MOBILE`, `PMFBY_PASSWORD`, `PMFBY_OTP_PASSWORD` | same names, but see the warning below |
| AIF | -- | `AIF_API_KEY`, `AIF_BASE_URL` (already match) |

AIF is the only one whose file matches.

**PMFBY needs two logins, and its `.env` looks like it needs one.** The
`ACCESS_UID`/`ACCESS_PWD` pair is the FGMS login and serves grievance
`support` and `status`. Everything under `/api/v1/services/nic/*` — every OTP,
and policy and claim — takes the other login instead, and answers `403
unauthorised request` to the first one. Both token URLs have to be derived;
neither is in the file.

**`PMFBY_MOBILE` is the service account, not the farmer.** It authenticates
the NIC login. The farmer whose policy is read is a different person, supplied
per request. Wiring the two together sends the farmer's OTP to the service
account, and PMFBY answers 200 either way, so nothing surfaces the mistake.

## What each side needs

**The adapter reads from its environment**, at request time:

- AIF: `AIF_API_KEY`
- KCC: `KCC_ENCRYPTION_KEY`, `KCC_ENCRYPTION_IV`, `KCC_USER_ID`, `KCC_PASSWORD`
- PM-KISAN: `PMKISAN_GRIEVANCE_KEY`, `PMKISAN_GRIEVANCE_IV`, `PMKISAN_OTP_TOKEN`, `PMKISAN_SERVICE_TOKEN`
- PMFBY: `PMFBY_ACCESS_UID`, `PMFBY_ACCESS_PWD` (FGMS) and `PMFBY_MOBILE`,
  `PMFBY_PASSWORD`, `PMFBY_OTP_PASSWORD` (NIC). All five, or half of PMFBY
  answers 403

`KCC_ENCRYPTION_IV` is new as of 2026-12-01 and is the fix for KCC's sealed
bodies. A deployment that omits it fails every KCC call with "Unable to
decrypting payload", which the farmer sees as an outage.

**`register-provider` reads at registration time**, and writes the base URL
into the registry rather than any file: `*_BASE_URL`, `KCC_TOKEN_URL`,
`KCC_ENTITY_TYPE`, `PMKISAN_CHATBOT_BASE_URL`, `PMKISAN_GRIEVANCE_BASE_URL`,
`PMFBY_TOKEN_URL`, `PMFBY_NIC_TOKEN_URL`.

## Order

1. **Secrets first**, with the renames applied.
2. **Rebuild the adapter image.** The GET-sends-a-body change is Go, not
   config, and AIF's loan status and ticket list cannot work without it.
3. **Deploy the adapter config.** Check first which config the chart actually
   serves: `templates/configmap.yaml` takes `.Values.config` and falls back to
   `config/single-adapter/network-adapter-config.yaml`, and that bundled file
   carries five providers where quick-start renders thirteen -- no AIF, KCC,
   KHC, SATHI, SHC, SMAM, GFR or Vistaar. A cluster on the bundled file cannot
   serve those at all, whatever the secrets say.
4. **`register-provider <name> --update`** per provider against that cluster's
   registry, with the base URLs set. Until this runs the registry still names
   the mocks, and a mock answering looks exactly like a provider answering.
5. **Read the registry row back** before believing any test result.

Mappings need no deployment step: the adapter fetches them from
`network-specs` at request time, so a merged mapping fix is live without a
restart. The cost is a GitHub CDN cache of a few minutes, which is worth
knowing when a fix appears not to have taken.

## What a wrong rename looks like

Each of these was observed, and none of them names the real cause:

- `KCC_ENCRYPTION_IV` missing -> "Unable to decrypting payload", reported to
  the farmer as an outage.
- PM-KISAN token names swapped -> the call is refused for a credential reason
  that reads as a business refusal.
- A `*_BASE_URL` left unset -> `register-provider` leaves the mock in place and
  everything passes while proving nothing.
