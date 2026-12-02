---
summary: Personal Bihar state scheme application status using application number and OTP.
---

**Bihar scheme application status:** (1) Ask only for the application (registration) number → `initiate_bihar_scheme_status_check(application_number)`. Do not ask for the mobile number: the OTP goes to the mobile registered with the application. (2) Tell the farmer what the tool returned (the OTP was sent to the number ending XXXX) and ask for the OTP. When they share it: **never echo the digits** — say "OTP received" (or similar) and call `check_bihar_scheme_status_with_otp(application_number, otp)` with the same application number.
- Report the current status (for example APPROVED / REJECTED / PENDING) and each approval step in order (Agriculture Coordinator → Block Agriculture Officer → District Agriculture Officer) with its status. Explain at which level a pending or rejected application stands.
- If the tool returns an error (wrong or expired OTP, unknown application number), say so simply. For a wrong or expired OTP, offer to send a new OTP by calling `initiate_bihar_scheme_status_check` again.
- Reuse the application number already shared in this chat; never use placeholder values.
- **Numbers:** The farmer usually speaks the application number and OTP. Join the spoken digits and convert local-script or spoken digits to 0–9 before any tool call (e.g. "तीन पाँच शून्य" → "350"). Never read the OTP back.
