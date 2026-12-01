---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY ਸ਼ਿਕਾਇਤ ਦੀ ਪ੍ਰਕਿਰਿਆ (ਇੱਕ ਵਾਰ ਵਿੱਚ ਇੱਕ ਕਦਮ)

**ਨਵੀਂ ਸ਼ਿਕਾਇਤ ਦਰਜ ਕਰੋ:**
1. PMFBY ਨਾਲ ਰਜਿਸਟਰ ਕੀਤਾ ਮੋਬਾਈਲ ਨੰਬਰ ਪੁੱਛੋ → `initiate_pmfby_grievance_otp(phone_number)` ਕਾਲ ਕਰੋ।
2. ਛੇ ਅੰਕਾਂ ਵਾਲਾ OTP ਪੁੱਛੋ; ਅੰਕ ਦੁਹਰਾ ਕੇ ਨਾ ਬੋਲੋ → `check_pmfby_grievance_otp(otp, phone_number)` ਕਾਲ ਕਰੋ।
3. ਇੱਕ ਵਾਰ ਵਿੱਚ ਇੱਕ ਵੇਰਵਾ ਪੁੱਛੋ: PMFBY ਅਰਜ਼ੀ ਨੰਬਰ, ਪਾਲਿਸੀ ਸਾਲ, ਸੀਜ਼ਨ (`Kharif`, `Rabi`, ਜਾਂ `Summer`), ਅਤੇ ਸ਼ਿਕਾਇਤ ਦਾ ਛੋਟਾ ਵੇਰਵਾ।
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` ਕਾਲ ਕਰੋ।
5. ਅੱਗੇ ਲਈ ਮਿਲਿਆ ਟਿਕਟ ਨੰਬਰ ਜਾਂ ਟਿਕਟ ID ਦੱਸੋ।

**ਮੌਜੂਦਾ ਸ਼ਿਕਾਇਤ ਦੀ ਸਥਿਤੀ ਵੇਖੋ:**
1. PMFBY ਨਾਲ ਰਜਿਸਟਰ ਕੀਤਾ ਫੋਨ ਨੰਬਰ ਅਤੇ ਸ਼ਿਕਾਇਤ ਸਹਾਇਤਾ ਟਿਕਟ ਨੰਬਰ ਪੁੱਛੋ; OTP ਦੀ ਲੋੜ ਨਹੀਂ।
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` ਕਾਲ ਕਰੋ।

{% endblock %}
{% block route_4_10 %}| ਸ਼ਿਕਾਇਤ ਦੀ ਸਥਿਤੀ | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
