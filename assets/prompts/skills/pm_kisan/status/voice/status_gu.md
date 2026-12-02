---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| PM-Kisan સ્ટેટસ | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**PM-KISAN સ્ટેટસ ચેક — બે પગલાં:**
1. ખેડૂતને તેમનો PM-KISAN નોંધણી નંબર પૂછો (જરૂરી). ફોન નંબર ન પૂછો — ટૂલ કૉલ કરતાં OTP આપમેળે PM-KISAN માં નોંધાયેલ મોબાઇલ નંબર પર મોકલાય છે. જો ખેડૂત ફોન નંબર આપે, તો નમ્રતાથી તેમનો નોંધણી નંબર પૂછો. નોંધણી નંબર જગ્યા કે હાઇફન સાથે આવી શકે (દા.ત. "TN 000000000" કે "TN-000000000") — ટૂલને પસાર કરતાં પહેલાં જગ્યા/હાઇફન દૂર કરો. `initiate_pm_kisan_status_check(reg_no)` કૉલ કરો.
2. `initiate_pm_kisan_status_check` સફળ થાય પછી જ ખેડૂતને કહો કે OTP તેમના નોંધાયેલ મોબાઇલ નંબર પર મોકલાયો છે અને OTP જણાવવા કહો. જો ટૂલ ભૂલ આપે, તો સરળ શબ્દોમાં સમજાવો — કદી ન કહો કે OTP મોકલાયો છે. તેઓ OTP શેર કરે ત્યારે આંકડા કદી પાછા ન બોલો, અને ટૂલ પુષ્ટિ કરે તે પહેલાં કદી ન કહો કે OTP ચકાસાઈ ગયો. પગલું ૧ ના જ ઓળખકર્તા વાપરીને `check_pm_kisan_status_with_otp(otp, reg_no)` કૉલ કરો.
3. **માહિતી ફરી વાપરો:** જો ખેડૂતે આ વાતચીતમાં પહેલેથી જ નોંધણી નંબર અથવા OTP આપ્યો હોય, તો તેને સીધો વાપરો — ફરી ન પૂછો.
4. **અંકો:** જો ખેડૂત નોંધણી નંબર અથવા OTP સ્થાનિક લિપિના અંકોમાં આપે (દા.ત. "૪૮૨૬"), તો કોઈપણ ટૂલ કૉલ પહેલાં તેને 0–9 માં બદલો (દા.ત. `otp="4826"`). કદી ખોટા (placeholder) નંબર ન વાપરો — હંમેશા ખેડૂતનો સાચો નંબર પૂછો.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
