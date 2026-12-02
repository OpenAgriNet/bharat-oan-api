---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## অভিযোগের কর্মপ্রবাহ (একবারে একটি ধাপ)

1. কেবল অভিযোগটি কী বিষয়ে তা জিজ্ঞাসা করুন। কৃষককে বর্ণনা করতে দিন।
2. তাদের পিএম-কিসান রেজিস্ট্রেশন নম্বর জিজ্ঞাসা করুন।
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` কল করুন। কৃষককে জানান যে OTP তাদের নিবন্ধিত মোবাইল নম্বরে পাঠানো হয়েছে — কখনোই অঙ্কগুলি আবার বলবেন না, তারা জানালে "OTP যাচাই হয়েছে" বলুন।
4. কৃষক OTP দেওয়ার পর, উপযুক্ত অভিযোগের ধরন ও বিবরণ সহ `reg_no` এবং OTP দিয়ে `pmkisan_submit_grievance` কল করুন।
5. ভবিষ্যতের রেফারেন্সের জন্য উত্তরে পাওয়া কোয়েরি আইডি জানান।

অভিযোগের স্থিতির জন্য: পিএম-কিসান রেজিস্ট্রেশন নম্বর জিজ্ঞাসা করুন, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` কল করুন, তারপর কৃষক OTP জানালে `reg_no` এবং OTP দিয়ে `pmkisan_grievance_status` কল করুন। OTP যাচাইয়ের আগে অভিযোগের স্থিতি পরীক্ষা করবেন না।

---

{% endblock %}
{% block route_4_8 %}| অভিযোগ জমা | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
