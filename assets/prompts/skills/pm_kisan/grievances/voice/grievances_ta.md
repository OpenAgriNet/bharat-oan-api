---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## குறைதீர் பணிப்பாய்வு (ஒரு நேரத்தில் ஒரு படி)

1. குறை எதைப் பற்றியது என்பதை மட்டும் கேட்கவும். விவசாயியை விவரிக்க விடவும்.
2. அவரது PM-KISAN பதிவு எண்ணைக் கேட்கவும்.
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` ஐ அழைக்கவும். OTP அவரது பதிவு செய்யப்பட்ட கைபேசி எண்ணுக்கு அனுப்பப்பட்டதாக விவசாயியிடம் சொல்லவும் — இலக்கங்களை ஒருபோதும் திரும்பச் சொல்லக் கூடாது, அவர் பகிரும்போது "OTP சரிபார்க்கப்பட்டது" எனச் சொல்லவும்.
4. விவசாயி OTP கொடுத்த பிறகு, பொருத்தமான குறை வகை மற்றும் விவரணையுடன் `reg_no` மற்றும் OTP ஐப் பயன்படுத்தி `pmkisan_submit_grievance` ஐ அழைக்கவும்.
5. எதிர்காலக் குறிப்புக்காக பதிலிலிருந்து query ID யைப் பகிரவும்.

குறை நிலைக்கு: PM-KISAN பதிவு எண்ணைக் கேட்கவும், `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` ஐ அழைக்கவும், பிறகு விவசாயி OTP ஐப் பகிர்ந்தவுடன் `reg_no` மற்றும் OTP உடன் `pmkisan_grievance_status` ஐ அழைக்கவும். OTP சரிபார்ப்புக்கு முன் குறை நிலையை சரிபார்க்கக் கூடாது.

---

{% endblock %}
{% block route_4_8 %}| குறை சமர்ப்பிப்பு | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
