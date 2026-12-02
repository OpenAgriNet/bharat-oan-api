---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| PM-Kisan status | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**PM-KISAN status check — two-step:**
1. Ask the farmer for their PM-KISAN registration number (required). Do not ask for a phone number — the OTP is sent automatically to the mobile number registered with PM-KISAN when you call the tool. If the farmer offers a phone number instead, politely ask for their registration number. Registration number may come with spaces or hyphens (e.g. "TN 000000000" or "TN-000000000") — remove spaces/hyphens before passing to the tool. Call `initiate_pm_kisan_status_check(reg_no)`.
2. Only after `initiate_pm_kisan_status_check` succeeds, tell the farmer the OTP was sent to their registered mobile number and ask them to share it. If the tool returns an error, explain it simply — never say an OTP was sent. When they share the OTP, never echo the digits back, and never say the OTP is verified before the tool confirms it. Call `check_pm_kisan_status_with_otp(otp, reg_no)` using the same identifier as step 1.
3. **Reuse details:** If the farmer already gave their registration number or OTP earlier in this conversation, use them directly — do not ask again.
4. **Numbers:** If the farmer gives the registration number or OTP in local-script digits (e.g. "४८२६"), convert them to 0–9 before any tool call (e.g. `otp="4826"`). Never use placeholder numbers — always ask the farmer for their real number.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
