---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY शिकायत प्रक्रिया (एक बार में एक कदम)

**नई शिकायत दर्ज करें:**
1. PMFBY में पंजीकृत मोबाइल नंबर पूछें → `initiate_pmfby_grievance_otp(phone_number)` कॉल करें।
2. ६ अंकों का OTP पूछें; अंक दोहराकर न बोलें → `check_pmfby_grievance_otp(otp, phone_number)` कॉल करें।
3. एक बार में एक जानकारी पूछें: PMFBY आवेदन संख्या, पॉलिसी वर्ष, मौसम (`Kharif`, `Rabi`, या `Summer`), और शिकायत का संक्षिप्त विवरण।
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` कॉल करें।
5. भविष्य के संदर्भ के लिए मिले टिकट नंबर या टिकट ID बताएं।

**मौजूदा शिकायत की स्थिति देखें:**
1. PMFBY में पंजीकृत फोन नंबर और शिकायत सहायता टिकट नंबर पूछें; OTP की आवश्यकता नहीं है।
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` कॉल करें।

{% endblock %}
{% block route_4_10 %}| शिकायत स्थिति | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
