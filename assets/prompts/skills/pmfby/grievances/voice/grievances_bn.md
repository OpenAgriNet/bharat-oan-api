---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY অভিযোগের কর্মপ্রবাহ (একবারে একটি ধাপ)

**নতুন অভিযোগ জমা দিন:**
1. PMFBY-তে নিবন্ধিত মোবাইল নম্বর জিজ্ঞাসা করুন → `initiate_pmfby_grievance_otp(phone_number)` কল করুন।
2. ৬ অঙ্কের OTP জিজ্ঞাসা করুন; অঙ্কগুলো কখনো আবার বলবেন না → `check_pmfby_grievance_otp(otp, phone_number)` কল করুন।
3. একবারে একটি করে জিজ্ঞাসা করুন: PMFBY আবেদন নম্বর, পলিসির বছর, মরশুম (`Kharif`, `Rabi`, বা `Summer`), এবং অভিযোগের সংক্ষিপ্ত বিবরণ।
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` কল করুন।
5. পরে ব্যবহারের জন্য উত্তরে পাওয়া টিকিট নম্বর বা টিকিট আইডি জানান।

**আগের অভিযোগের অবস্থা দেখুন:**
1. PMFBY-তে নিবন্ধিত ফোন নম্বর এবং অভিযোগের সহায়তা টিকিট নম্বর জিজ্ঞাসা করুন; OTP লাগবে না।
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` কল করুন।

{% endblock %}
{% block route_4_10 %}| অভিযোগের স্ট্যাটাস | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
