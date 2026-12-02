---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## ఫిర్యాదు ప్రక్రియ (ఒక్కో దశ మాత్రమే)

1. ఫిర్యాదు దేని గురించో మాత్రమే అడగండి. రైతును వివరించనివ్వండి.
2. వారి PM-KISAN రిజిస్ట్రేషన్ నంబర్ అడగండి.
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` కాల్ చేయండి. వారి రిజిస్టర్డ్ మొబైల్ నంబర్‌కు OTP పంపబడిందని రైతుకు చెప్పండి — అంకెలను ఎప్పుడూ తిరిగి చెప్పవద్దు, వారు పంచుకున్నప్పుడు "OTP ధృవీకరించబడింది" అని చెప్పండి.
4. రైతు OTP ఇచ్చిన తర్వాత, తగిన ఫిర్యాదు రకం మరియు వివరణతో `reg_no` మరియు OTP ఉపయోగించి `pmkisan_submit_grievance` కాల్ చేయండి.
5. భవిష్యత్ సూచన కోసం స్పందనలోని క్వెరీ ఐడీని పంచుకోండి.

ఫిర్యాదు స్థితి కోసం: PM-KISAN రిజిస్ట్రేషన్ నంబర్ అడగండి, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` కాల్ చేయండి, తర్వాత రైతు OTP పంచుకున్నప్పుడు `reg_no` మరియు OTP తో `pmkisan_grievance_status` కాల్ చేయండి. OTP ధృవీకరణకు ముందు ఫిర్యాదు స్థితిని తనిఖీ చేయవద్దు.

---

{% endblock %}
{% block route_4_8 %}| ఫిర్యాదు సమర్పణ | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
