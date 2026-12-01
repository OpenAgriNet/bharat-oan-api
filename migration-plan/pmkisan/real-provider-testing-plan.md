# PM-KISAN application status against the real provider, locally

The method is the one AIF and KCC were taken through: point the local stack at
the real provider by moving the registry row, keep every credential in the
environment of the process that needs it, and drive the tool layer, the
api-collection and the chat UI in turn. What follows is only what differs.

## What makes PM-KISAN different

**The OTP is re-presented, not exchanged for a session.** AIF buys a token on
verify and spends it on status; KCC answers the OTP and the status in one call.
PM-KISAN does neither -- the OTP travels on every call, so there is no session
to expire, no `sessionCaptureOn`, and no cross-capability binding. A whole class
of failure the other two have simply does not exist here.

**Both capabilities share an endpoint.** `init` is `/ChatbotOTP` for application
status *and* for grievance; only the status call differs
(`/ChatbotUserDetails` against `/GrievanceStatusCheck`). The two are told apart
by the binding, not the path.

**Two different ciphers, and the status one is novel.** Grievance seals with
`aesGcm` under a fixed key. Application status seals with `aesCbcKeyInBand` --
the key travels inside the request rather than being shared out of band. No
capability tested so far uses that envelope, which makes it the least exercised
code path in this exercise and the first place to look when something fails.
KCC's IV bug was exactly this kind of defect, and it was invisible until a real
provider refused to decrypt.

**Neither action is retried.** `retryMax` is 0 on both, because a retried
`/ChatbotOTP` sends the farmer a second SMS.

## Credentials

`credentials/PMKINSA_APPLICATION_STATUS/`, holding `prod/.env` and
`sandbox/.env` with the same seven variables. Values are loaded into the
environment of the process that needs them and nowhere else: never written into
a repo file, never printed, never committed. The directory sits outside every
repository and stays there.

Seven names, and **not one matches what the stack reads.** The same class of
gap that AIF and KCC both had, and it has to be resolved before anything runs:

| The file says | The stack reads | Read by |
|---|---|---|
| `PM_KISAN_BASE_URL` | `PMKISAN_BASE_URL` | setup.py, registry |
| `PM_KISAN_BASE_OTP_URL` | `PMKISAN_CHATBOT_BASE_URL` | setup.py, registry |
| `GRIEVANCE_KEY_1` (64 chars) | `PMKISAN_GRIEVANCE_KEY` | adapter, `envelopeKeyEnv` |
| `GRIEVANCE_KEY_2` (32 chars) | `PMKISAN_GRIEVANCE_IV` | adapter, `envelopeNonceEnv` |
| `PM_KISSAN_TOKEN` | `PMKISAN_OTP_TOKEN` | adapter, both capabilities |
| `PMKISAN_GRIEVANCE_TOKEN` | `PMKISAN_SERVICE_TOKEN` | adapter, grievance only |
| `PMKISAN_GRIEVANCE_BASE_URL` | the grievance binding's base URL | setup.py |

**The last two rows are inference, not fact.** Both tokens are 23 characters in
prod, so length cannot tell them apart, and the pairing of `PM_KISSAN_TOKEN`
with `PMKISAN_OTP_TOKEN` rests on nothing but the names. If the first call is
refused for a credential reason, swapping these two is the first thing to try.

The key lengths do corroborate their rows: 64 and 32 characters read as a
32-byte key and a 16-byte IV in hex, which is what `aesGcm` wants.

## prod or sandbox

Start on **sandbox**. The URLs differ in length between the two files, so they
are genuinely different hosts rather than one host with a flag, and nothing
about this exercise needs production. The guess that they behave identically is
worth testing rather than relying on -- if sandbox passes and prod does not,
that difference is itself the finding. Prod stays available for a second pass
once the flow is known to work.

## Execution

**Phase 0** -- build the environment with the seven renames applied and assert
every name the stack reads is populated. No network call.

**Phase 1** -- confirm the stack answers on mocks, so a later failure is
attributable to the switch.

**Phase 2** -- `register-provider pmkisan --update` with the real environment,
then read the registry row back and confirm the base URL moved. A mock
answering looks identical to a provider answering.

**Phase 3** -- the tool layer, attended, because the OTP arrives by SMS.

| # | Scenario | Expected |
|---|---|---|
| P1 | OTP for a registered identifier | OTP sent, masked mobile returned |
| P2 | Status with the OTP | instalments, eKYC and any payment block |
| P3 | A second status call, same OTP | answered -- the OTP is not spent |
| N1 | An identifier PM-KISAN does not hold | a readable refusal, not an outage |
| N2 | Wrong OTP | names the OTP, not a downstream failure |
| N3 | Malformed registration number | refused at the tool layer, no call |
| N4 | Status with no OTP at all | refused before the provider is dialled |

P3 is the one worth watching: it is the claim that PM-KISAN re-presents rather
than spends, and only a real provider can confirm it.

**Phase 4** -- the `Application status` folder of the api-collection, then the
chat UI. Both have already been proven as methods on AIF, so a failure there is
about PM-KISAN rather than about the harness.

## What a failure most likely means

In order of likelihood, from what the other two taught us:

1. **The envelope.** `aesCbcKeyInBand` is untested. KCC's "Unable to decrypting
   payload" came from an IV the config never named; expect the same shape of
   message if the key handling here is wrong.
2. **The two tokens swapped.** See above -- the mapping is inferred.
3. **A refusal read as an outage.** Three of the five defects found so far were
   a mapping reading a field the provider does not populate. Any
   `NET_DOWNSTREAM_UNAVAILABLE` for something a farmer could fix is this.

## What is needed before Phase 3

A registered identifier and a phone whose SMS can be read.
`dev-bv-credentials.md` carries a PM-KISAN registration number and a mobile,
but whether either is registered on sandbox is unknown -- KCC's applications
turned out not to be reachable from the number we had.
