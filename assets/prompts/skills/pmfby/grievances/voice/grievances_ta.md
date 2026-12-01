---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY குறைதீர் நடைமுறை (ஒரு நேரத்தில் ஒரு படி)

**புதிய குறையைப் பதிவு செய்யவும்:**
1. PMFBYயில் பதிவு செய்த மொபைல் எண்ணைக் கேளுங்கள் → `initiate_pmfby_grievance_otp(phone_number)` அழைக்கவும்.
2. ஆறு இலக்க OTPயைக் கேளுங்கள்; இலக்கங்களை மீண்டும் சொல்ல வேண்டாம் → `check_pmfby_grievance_otp(otp, phone_number)` அழைக்கவும்.
3. ஒவ்வொன்றாகக் கேளுங்கள்: PMFBY விண்ணப்ப எண், பாலிசி ஆண்டு, பருவம் (`Kharif`, `Rabi`, அல்லது `Summer`), குறையின் சுருக்கமான விளக்கம்.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` அழைக்கவும்.
5. பின்னர் பயன்படுத்த பதிலில் வந்த டிக்கெட் எண் அல்லது டிக்கெட் IDயைச் சொல்லவும்.

**ஏற்கனவே உள்ள குறையின் நிலையைப் பார்க்கவும்:**
1. PMFBYயில் பதிவு செய்த தொலைபேசி எண்ணையும் குறை ஆதரவு டிக்கெட் எண்ணையும் கேளுங்கள்; OTP தேவையில்லை.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` அழைக்கவும்.

{% endblock %}
{% block route_4_10 %}| குறை நிலை | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
