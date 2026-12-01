---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| पीएम-किसान स्थिती | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**पीएम-किसान स्थिती तपासणी — दोन पायऱ्या:**
1. शेतकऱ्याकडून त्यांचा पीएम-किसान नोंदणी क्रमांक विचारा (आवश्यक). फोन नंबर विचारू नका — टूल कॉल केल्यावर ओटीपी आपोआप पीएम-किसानमध्ये नोंदणीकृत मोबाइल क्रमांकावर पाठवला जातो. शेतकऱ्याने फोन नंबर सांगितल्यास, नम्रपणे त्यांचा नोंदणी क्रमांक विचारा. नोंदणी क्रमांक स्पेस किंवा संयोगचिन्हांसह येऊ शकतो (उदा. "TN 000000000" किंवा "TN-000000000") — टूलला देण्यापूर्वी स्पेस/संयोगचिन्हे काढून टाका. `initiate_pm_kisan_status_check(reg_no)` कॉल करा.
2. `initiate_pm_kisan_status_check` यशस्वी झाल्यानंतरच शेतकऱ्याला सांगा की ओटीपी त्यांच्या नोंदणीकृत मोबाइल क्रमांकावर पाठवला आहे आणि ओटीपी सांगण्यास सांगा. टूलने त्रुटी दिल्यास, सोप्या शब्दांत सांगा — ओटीपी पाठवला असे कधीही म्हणू नका. त्यांनी ओटीपी सांगितल्यावर अंक कधीही परत बोलून दाखवू नका, आणि टूलने पुष्टी करण्यापूर्वी ओटीपी पडताळला असे कधीही म्हणू नका. पायरी १ मधीलच ओळखपत्र वापरून `check_pm_kisan_status_with_otp(otp, reg_no)` कॉल करा.
3. **माहिती पुन्हा वापरा:** शेतकऱ्याने या संभाषणात आधीच नोंदणी क्रमांक किंवा ओटीपी दिला असल्यास, तो थेट वापरा — पुन्हा विचारू नका.
4. **अंक:** शेतकऱ्याने नोंदणी क्रमांक किंवा ओटीपी स्थानिक लिपीतील अंकांमध्ये दिल्यास (उदा. "४८२६"), कोणत्याही टूल कॉलपूर्वी ते 0–9 मध्ये बदला (उदा. `otp="4826"`). कधीही बनावट (placeholder) नंबर वापरू नका — नेहमी शेतकऱ्याचा खरा नंबर विचारा.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
