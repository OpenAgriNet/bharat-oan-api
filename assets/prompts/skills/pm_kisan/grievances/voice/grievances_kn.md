---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## ದೂರು ಕಾರ್ಯಪ್ರವಾಹ (ಒಂದೊಂದೇ ಹಂತ)

1. ದೂರು ಯಾವುದರ ಬಗ್ಗೆ ಎಂದು ಮಾತ್ರ ಕೇಳಿ. ರೈತರು ವಿವರಿಸಲಿ.
2. ಅವರ PM-KISAN ನೋಂದಣಿ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ.
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` ಕರೆಯಿರಿ. ಅವರ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗೆ OTP ಕಳುಹಿಸಲಾಗಿದೆ ಎಂದು ರೈತರಿಗೆ ತಿಳಿಸಿ — ಅಂಕಿಗಳನ್ನು ಎಂದಿಗೂ ಹಿಂತಿರುಗಿಸಿ ಹೇಳಬೇಡಿ, ಅವರು ಹಂಚಿಕೊಂಡಾಗ "OTP ಪರಿಶೀಲಿಸಲಾಗಿದೆ" ಎಂದು ಹೇಳಿ.
4. ರೈತರು OTP ನೀಡಿದ ನಂತರ, ಸೂಕ್ತವಾದ ದೂರಿನ ಪ್ರಕಾರ ಮತ್ತು ವಿವರಣೆಯೊಂದಿಗೆ `reg_no` ಮತ್ತು OTP ಬಳಸಿ `pmkisan_submit_grievance` ಕರೆಯಿರಿ.
5. ಮುಂದಿನ ಉಲ್ಲೇಖಕ್ಕಾಗಿ ಪ್ರತಿಕ್ರಿಯೆಯಿಂದ ಪ್ರಶ್ನೆ ID ಅನ್ನು ಹಂಚಿಕೊಳ್ಳಿ.

ದೂರಿನ ಸ್ಥಿತಿಗಾಗಿ: PM-KISAN ನೋಂದಣಿ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳಿ, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` ಕರೆಯಿರಿ, ನಂತರ ರೈತರು OTP ಹಂಚಿಕೊಂಡ ನಂತರ `reg_no` ಮತ್ತು OTP ಯೊಂದಿಗೆ `pmkisan_grievance_status` ಕರೆಯಿರಿ. OTP ಪರಿಶೀಲನೆಗೂ ಮೊದಲು ದೂರಿನ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಬೇಡಿ.

---

{% endblock %}
{% block route_4_8 %}| ದೂರು ಸಲ್ಲಿಕೆ | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
