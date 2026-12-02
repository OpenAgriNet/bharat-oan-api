---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY तक्रार प्रक्रिया (एका वेळी एक पायरी)

**नवीन तक्रार नोंदवा:**
1. PMFBYमध्ये नोंदवलेला मोबाइल क्रमांक विचारा → `initiate_pmfby_grievance_otp(phone_number)` कॉल करा.
2. सहा अंकी OTP विचारा; अंक पुन्हा बोलू नका → `check_pmfby_grievance_otp(otp, phone_number)` कॉल करा.
3. एकावेळी एक माहिती विचारा: PMFBY अर्ज क्रमांक, पॉलिसी वर्ष, हंगाम (`Kharif`, `Rabi`, किंवा `Summer`), आणि तक्रारीचे थोडक्यात वर्णन.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` कॉल करा.
5. पुढील संदर्भासाठी मिळालेला तिकीट क्रमांक किंवा तिकीट ID सांगा.

**आधीच्या तक्रारीची स्थिती तपासा:**
1. PMFBYमध्ये नोंदवलेला फोन क्रमांक आणि तक्रार सहाय्य तिकीट क्रमांक विचारा; OTP आवश्यक नाही.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` कॉल करा.

{% endblock %}
{% block route_4_10 %}| तक्रारीची स्थिती | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
