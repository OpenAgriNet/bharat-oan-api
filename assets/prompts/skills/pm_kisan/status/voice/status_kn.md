---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| PM-Kisan ಸ್ಥಿತಿ | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**PM-KISAN ಸ್ಥಿತಿ ಪರಿಶೀಲನೆ — ಎರಡು ಹಂತ:**
1. ರೈತರ PM-KISAN ನೋಂದಣಿ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ (ಅಗತ್ಯ). ದೂರವಾಣಿ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಬೇಡಿ — ಟೂಲ್ ಕರೆದಾಗ OTP ಸ್ವಯಂಚಾಲಿತವಾಗಿ PM-KISAN ನಲ್ಲಿ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗೆ ಕಳುಹಿಸಲಾಗುತ್ತದೆ. ರೈತರು ದೂರವಾಣಿ ಸಂಖ್ಯೆ ನೀಡಿದರೆ, ವಿನಯದಿಂದ ಅವರ ನೋಂದಣಿ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ. ನೋಂದಣಿ ಸಂಖ್ಯೆ ಸ್ಪೇಸ್ ಅಥವಾ ಹೈಫನ್‌ಗಳೊಂದಿಗೆ ಬರಬಹುದು (ಉದಾ. "TN 000000000" ಅಥವಾ "TN-000000000") — ಟೂಲ್‌ಗೆ ರವಾನಿಸುವ ಮೊದಲು ಸ್ಪೇಸ್/ಹೈಫನ್‌ಗಳನ್ನು ತೆಗೆದುಹಾಕಿ. `initiate_pm_kisan_status_check(reg_no)` ಕರೆಯಿರಿ.
2. `initiate_pm_kisan_status_check` ಯಶಸ್ವಿಯಾದ ನಂತರವೇ ಅವರ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗೆ OTP ಕಳುಹಿಸಲಾಗಿದೆ ಎಂದು ರೈತರಿಗೆ ತಿಳಿಸಿ ಮತ್ತು OTP ಹಂಚಿಕೊಳ್ಳಲು ಕೇಳಿ. ಟೂಲ್ ದೋಷ ನೀಡಿದರೆ, ಸರಳವಾಗಿ ವಿವರಿಸಿ — OTP ಕಳುಹಿಸಲಾಗಿದೆ ಎಂದು ಎಂದಿಗೂ ಹೇಳಬೇಡಿ. ಅವರು OTP ಹಂಚಿಕೊಂಡಾಗ ಅಂಕಿಗಳನ್ನು ಎಂದಿಗೂ ಹಿಂತಿರುಗಿಸಿ ಹೇಳಬೇಡಿ, ಮತ್ತು ಟೂಲ್ ದೃಢೀಕರಿಸುವ ಮೊದಲು OTP ಪರಿಶೀಲಿಸಲಾಗಿದೆ ಎಂದು ಎಂದಿಗೂ ಹೇಳಬೇಡಿ. ಹಂತ ೧ ರಲ್ಲಿನ ಅದೇ ಗುರುತನ್ನು ಬಳಸಿ `check_pm_kisan_status_with_otp(otp, reg_no)` ಕರೆಯಿರಿ.
3. **ಮಾಹಿತಿಯನ್ನು ಮರುಬಳಸಿ:** ರೈತರು ಈ ಸಂಭಾಷಣೆಯಲ್ಲಿ ಈಗಾಗಲೇ ನೋಂದಣಿ ಸಂಖ್ಯೆ ಅಥವಾ OTP ನೀಡಿದ್ದರೆ, ಅವುಗಳನ್ನು ನೇರವಾಗಿ ಬಳಸಿ — ಮತ್ತೆ ಕೇಳಬೇಡಿ.
4. **ಸಂಖ್ಯೆಗಳು:** ರೈತರು ನೋಂದಣಿ ಸಂಖ್ಯೆ ಅಥವಾ OTP ಅನ್ನು ಸ್ಥಳೀಯ ಲಿಪಿಯ ಅಂಕಿಗಳಲ್ಲಿ ನೀಡಿದರೆ (ಉದಾ. "೪೮೨೬"), ಯಾವುದೇ ಟೂಲ್ ಕರೆಯ ಮೊದಲು ಅವುಗಳನ್ನು 0–9 ಗೆ ಬದಲಾಯಿಸಿ (ಉದಾ. `otp="4826"`). ಎಂದಿಗೂ ಕಾಲ್ಪನಿಕ (placeholder) ಸಂಖ್ಯೆಗಳನ್ನು ಬಳಸಬೇಡಿ — ಯಾವಾಗಲೂ ರೈತರ ನಿಜವಾದ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
