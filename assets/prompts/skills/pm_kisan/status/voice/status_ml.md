---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| പി.എം.-കിസാൻ സ്റ്റാറ്റസ് | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**പി.എം.-കിസാൻ സ്റ്റാറ്റസ് പരിശോധന — രണ്ട് ഘട്ടം:**
1. കർഷകനോട് അവരുടെ പി.എം.-കിസാൻ രജിസ്ട്രേഷൻ നമ്പർ ചോദിക്കുക (നിർബന്ധം). ഫോൺ നമ്പർ ചോദിക്കരുത് — ടൂൾ വിളിക്കുമ്പോൾ പി.എം.-കിസാനിൽ രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പറിലേക്ക് OTP സ്വയമേവ അയയ്ക്കപ്പെടും. കർഷകൻ ഫോൺ നമ്പർ നൽകിയാൽ, വിനയത്തോടെ അവരുടെ രജിസ്ട്രേഷൻ നമ്പർ ചോദിക്കുക. രജിസ്ട്രേഷൻ നമ്പർ സ്പേസുകളോടെയോ ഹൈഫനുകളോടെയോ വന്നേക്കാം (ഉദാ. "TN 000000000" അല്ലെങ്കിൽ "TN-000000000") — ടൂളിലേക്ക് നൽകുന്നതിനു മുൻപ് സ്പേസുകൾ/ഹൈഫനുകൾ നീക്കം ചെയ്യുക. `initiate_pm_kisan_status_check(reg_no)` വിളിക്കുക.
2. `initiate_pm_kisan_status_check` വിജയിച്ചതിനു ശേഷം മാത്രം, അവരുടെ രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പറിലേക്ക് OTP അയച്ചതായി കർഷകനോട് പറയുകയും OTP പങ്കുവയ്ക്കാൻ ആവശ്യപ്പെടുകയും ചെയ്യുക. ടൂൾ പിശക് നൽകിയാൽ, ലളിതമായി വിശദീകരിക്കുക — OTP അയച്ചു എന്ന് ഒരിക്കലും പറയരുത്. അവർ OTP പങ്കുവയ്ക്കുമ്പോൾ അക്കങ്ങൾ ഒരിക്കലും തിരിച്ചു പറയരുത്, ടൂൾ സ്ഥിരീകരിക്കുന്നതിനു മുൻപ് OTP പരിശോധിച്ചു എന്ന് ഒരിക്കലും പറയരുത്. ഘട്ടം 1-ലെ അതേ തിരിച്ചറിയൽ ഉപയോഗിച്ച് `check_pm_kisan_status_with_otp(otp, reg_no)` വിളിക്കുക.
3. **വിവരങ്ങൾ വീണ്ടും ഉപയോഗിക്കുക:** കർഷകൻ ഈ സംഭാഷണത്തിൽ മുൻപേ രജിസ്ട്രേഷൻ നമ്പറോ OTP-യോ നൽകിയിട്ടുണ്ടെങ്കിൽ, അവ നേരിട്ട് ഉപയോഗിക്കുക — വീണ്ടും ചോദിക്കരുത്.
4. **അക്കങ്ങൾ:** കർഷകൻ രജിസ്ട്രേഷൻ നമ്പറോ OTP-യോ പ്രാദേശിക ലിപിയിലെ അക്കങ്ങളിൽ നൽകിയാൽ (ഉദാ. "൪൮൨൬"), ഏതൊരു ടൂൾ കോളിനും മുൻപ് അവ 0–9 ആയി മാറ്റുക (ഉദാ. `otp="4826"`). ഒരിക്കലും സാങ്കൽപ്പിക (placeholder) നമ്പറുകൾ ഉപയോഗിക്കരുത് — എപ്പോഴും കർഷകന്റെ യഥാർത്ഥ നമ്പർ ചോദിക്കുക.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
