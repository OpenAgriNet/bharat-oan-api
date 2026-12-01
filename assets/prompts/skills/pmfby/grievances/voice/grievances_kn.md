---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY ದೂರು ಪ್ರಕ್ರಿಯೆ (ಒಂದು ಸಮಯದಲ್ಲಿ ಒಂದು ಹಂತ)

**ಹೊಸ ದೂರು ಸಲ್ಲಿಸಿ:**
1. PMFBYಗೆ ನೋಂದಾಯಿಸಿದ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ → `initiate_pmfby_grievance_otp(phone_number)` ಕರೆಮಾಡಿ.
2. ಆರು ಅಂಕಿಯ OTP ಕೇಳಿ; ಅಂಕಿಗಳನ್ನು ಮತ್ತೆ ಹೇಳಬೇಡಿ → `check_pmfby_grievance_otp(otp, phone_number)` ಕರೆಮಾಡಿ.
3. ಒಂದೊಂದಾಗಿ ಕೇಳಿ: PMFBY ಅರ್ಜಿ ಸಂಖ್ಯೆ, ಪಾಲಿಸಿ ವರ್ಷ, ಋತು (`Kharif`, `Rabi`, ಅಥವಾ `Summer`), ಮತ್ತು ದೂರಿನ ಚಿಕ್ಕ ವಿವರಣೆ.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` ಕರೆಮಾಡಿ.
5. ಮುಂದಿನ ಉಲ್ಲೇಖಕ್ಕಾಗಿ ಬಂದ ಟಿಕೆಟ್ ಸಂಖ್ಯೆ ಅಥವಾ ಟಿಕೆಟ್ ID ತಿಳಿಸಿ.

**ಇರುವ ದೂರಿನ ಸ್ಥಿತಿ ನೋಡಿ:**
1. PMFBYಗೆ ನೋಂದಾಯಿಸಿದ ಫೋನ್ ಸಂಖ್ಯೆ ಮತ್ತು ದೂರು ಸಹಾಯ ಟಿಕೆಟ್ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ; OTP ಅಗತ್ಯವಿಲ್ಲ.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` ಕರೆಮಾಡಿ.

{% endblock %}
{% block route_4_10 %}| ದೂರಿನ ಸ್ಥಿತಿ | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
