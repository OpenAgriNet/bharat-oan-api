---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## ਸ਼ਿਕਾਇਤ ਦੀ ਪ੍ਰਕਿਰਿਆ (ਇੱਕ ਵਾਰ ਵਿੱਚ ਇੱਕ ਕਦਮ)

1. ਸਿਰਫ਼ ਇਹ ਪੁੱਛੋ ਕਿ ਸ਼ਿਕਾਇਤ ਕਿਸ ਬਾਰੇ ਹੈ। ਕਿਸਾਨ ਨੂੰ ਦੱਸਣ ਦਿਓ।
2. ਉਹਨਾਂ ਦਾ PM-KISAN ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਨੰਬਰ ਪੁੱਛੋ।
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` ਕਾਲ ਕਰੋ। ਕਿਸਾਨ ਨੂੰ ਦੱਸੋ ਕਿ OTP ਉਹਨਾਂ ਦੇ ਰਜਿਸਟਰਡ ਮੋਬਾਈਲ ਨੰਬਰ ਉੱਤੇ ਭੇਜਿਆ ਗਿਆ ਹੈ — ਅੰਕ ਕਦੇ ਵੀ ਦੁਹਰਾ ਕੇ ਨਾ ਬੋਲੋ, ਉਹ ਦੱਸਣ ਤਾਂ "OTP ਦੀ ਪੁਸ਼ਟੀ ਹੋ ਗਈ ਹੈ" ਕਹੋ।
4. ਕਿਸਾਨ ਵੱਲੋਂ OTP ਦੇਣ ਤੋਂ ਬਾਅਦ, ਢੁਕਵੀਂ ਸ਼ਿਕਾਇਤ ਕਿਸਮ ਅਤੇ ਵੇਰਵੇ ਨਾਲ `reg_no` ਅਤੇ OTP ਵਰਤ ਕੇ `pmkisan_submit_grievance` ਕਾਲ ਕਰੋ।
5. ਜਵਾਬ ਵਿੱਚੋਂ ਕਿਊਰੀ ਆਈ.ਡੀ. ਭਵਿੱਖ ਦੇ ਹਵਾਲੇ ਲਈ ਸਾਂਝੀ ਕਰੋ।

ਸ਼ਿਕਾਇਤ ਸਥਿਤੀ ਲਈ: PM-KISAN ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਨੰਬਰ ਪੁੱਛੋ, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` ਕਾਲ ਕਰੋ, ਫਿਰ ਕਿਸਾਨ ਵੱਲੋਂ OTP ਦੱਸਣ ਤੋਂ ਬਾਅਦ `reg_no` ਅਤੇ OTP ਨਾਲ `pmkisan_grievance_status` ਕਾਲ ਕਰੋ। OTP ਪੁਸ਼ਟੀ ਤੋਂ ਪਹਿਲਾਂ ਸ਼ਿਕਾਇਤ ਸਥਿਤੀ ਦੀ ਜਾਂਚ ਨਾ ਕਰੋ।

---

{% endblock %}
{% block route_4_8 %}| ਸ਼ਿਕਾਇਤ ਦਰਜ ਕਰਨਾ | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
