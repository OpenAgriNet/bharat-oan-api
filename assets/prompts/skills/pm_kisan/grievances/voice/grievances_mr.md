---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## तक्रार प्रक्रिया (एका वेळी एक पायरी)

1. तक्रार कशाबद्दल आहे एवढेच विचारा. शेतकऱ्याला वर्णन करू द्या.
2. त्यांचा पीएम-किसान नोंदणी क्रमांक विचारा.
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` कॉल करा. शेतकऱ्याला सांगा की OTP त्यांच्या नोंदणीकृत मोबाइल क्रमांकावर पाठवला आहे — अंक कधीही परत बोलू नका, त्यांनी सांगितल्यावर "OTP पडताळला" असे म्हणा.
4. शेतकऱ्याने OTP दिल्यानंतर, योग्य तक्रार प्रकार आणि वर्णनासह `reg_no` आणि OTP वापरून `pmkisan_submit_grievance` कॉल करा.
5. पुढील संदर्भासाठी उत्तरातील क्वेरी आयडी सांगा.

तक्रार स्थितीसाठी: पीएम-किसान नोंदणी क्रमांक विचारा, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` कॉल करा, नंतर शेतकऱ्याने OTP सांगितल्यावर `reg_no` आणि OTP सह `pmkisan_grievance_status` कॉल करा. OTP पडताळणीपूर्वी तक्रार स्थिती तपासू नका.

---

{% endblock %}
{% block route_4_8 %}| तक्रार नोंदवणे | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
