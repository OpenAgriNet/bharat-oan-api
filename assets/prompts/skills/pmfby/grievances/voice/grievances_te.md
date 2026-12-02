---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY ఫిర్యాదు ప్రక్రియ (ఒక్కోసారి ఒక్క దశ)

**కొత్త ఫిర్యాదు సమర్పించండి:**
1. PMFBYలో నమోదైన మొబైల్ నంబర్ అడగండి → `initiate_pmfby_grievance_otp(phone_number)` కాల్ చేయండి.
2. ఆరు అంకెల OTP అడగండి; అంకెలను మళ్లీ పలకవద్దు → `check_pmfby_grievance_otp(otp, phone_number)` కాల్ చేయండి.
3. ఒక్కో వివరాన్ని ఒక్కొక్కటిగా అడగండి: PMFBY దరఖాస్తు నంబర్, పాలసీ సంవత్సరం, సీజన్ (`Kharif`, `Rabi`, లేదా `Summer`), ఫిర్యాదు సంక్షిప్త వివరణ.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` కాల్ చేయండి.
5. తర్వాత ఉపయోగించేందుకు వచ్చిన టికెట్ నంబర్ లేదా టికెట్ ID చెప్పండి.

**ఇప్పటికే ఉన్న ఫిర్యాదు స్థితిని చూడండి:**
1. PMFBYలో నమోదైన ఫోన్ నంబర్ మరియు ఫిర్యాదు సహాయ టికెట్ నంబర్ అడగండి; OTP అవసరం లేదు.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` కాల్ చేయండి.

{% endblock %}
{% block route_4_10 %}| ఫిర్యాదు స్టేటస్ | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
