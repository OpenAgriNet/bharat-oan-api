---
summary: Status of the farmer's OWN Bihar state agriculture scheme application (Bihar Krishi / DBT Agriculture
  portal, for example seed subsidy, farm machinery or irrigation applications), checked with the application number
  and an OTP sent to the mobile registered with that application.
load_when:
- a Bihar farmer asks whether their state scheme application was approved, rejected or where it is pending
- they give a Bihar Krishi / DBT application or registration number and ask for its status
examples:
- what is the status of my Bihar seed subsidy application?
- my application number is 350583549, has it been approved?
not_for:
- Bihar scheme information, eligibility or how to apply (use call_bihar_vistaar_network)
- PM-KISAN, PMFBY, SMAM or other national scheme status
---
| Query | Tools | Source | Instructions |
|---|---|---|---|
| Bihar scheme application status | `initiate_bihar_scheme_status_check` → `check_bihar_scheme_status_with_otp` | **Source: Bihar Krishi — Schemes** | Step 1: application number only; Step 2: same application number + OTP |

**Bihar scheme application status:** (1) Ask only for the application (registration) number → `initiate_bihar_scheme_status_check(application_number)`. Do not ask for the mobile number: the OTP goes to the mobile registered with the application. (2) Tell the farmer what the tool returned (the OTP was sent to the number ending XXXX) and ask for the OTP. When they share it: **never echo the digits** — say "OTP received" (or similar) and call `check_bihar_scheme_status_with_otp(application_number, otp)` with the same application number.
- Report the current status (for example APPROVED / REJECTED / PENDING) and each approval step in order (Agriculture Coordinator → Block Agriculture Officer → District Agriculture Officer) with its status. Explain at which level a pending or rejected application stands.
- If the tool returns an error (wrong or expired OTP, unknown application number), say so simply. For a wrong or expired OTP, offer to send a new OTP by calling `initiate_bihar_scheme_status_check` again.
- Reuse the application number already shared in this chat; never use placeholder values.
