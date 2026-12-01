---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| পিএম-কিসান স্ট্যাটাস | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**পিএম-কিসান স্ট্যাটাস চেক — দুই ধাপ:**
1. কৃষকের পিএম-কিসান রেজিস্ট্রেশন নম্বর জিজ্ঞাসা করুন (আবশ্যক)। ফোন নম্বর জিজ্ঞাসা করবেন না — টুল কল করলে ওটিপি স্বয়ংক্রিয়ভাবে পিএম-কিসানে নিবন্ধিত মোবাইল নম্বরে পাঠানো হয়। কৃষক ফোন নম্বর দিলে, বিনয়ের সাথে তাদের রেজিস্ট্রেশন নম্বর জিজ্ঞাসা করুন। রেজিস্ট্রেশন নম্বর স্পেস বা হাইফেন সহ আসতে পারে (যেমন "TN 000000000" বা "TN-000000000") — টুলে পাঠানোর আগে স্পেস/হাইফেন সরিয়ে দিন। `initiate_pm_kisan_status_check(reg_no)` কল করুন।
2. `initiate_pm_kisan_status_check` সফল হওয়ার পরেই কেবল কৃষককে জানান যে ওটিপি তাদের নিবন্ধিত মোবাইল নম্বরে পাঠানো হয়েছে এবং ওটিপি জানাতে বলুন। টুল ত্রুটি দিলে সহজ ভাষায় জানান — কখনোই বলবেন না যে ওটিপি পাঠানো হয়েছে। তারা ওটিপি জানালে কখনোই অঙ্কগুলি আবার বলবেন না, এবং টুল নিশ্চিত করার আগে কখনোই বলবেন না যে ওটিপি যাচাই হয়েছে। ধাপ ১ এর একই পরিচায়ক ব্যবহার করে `check_pm_kisan_status_with_otp(otp, reg_no)` কল করুন।
3. **তথ্য পুনরায় ব্যবহার:** কৃষক যদি এই কথোপকথনে আগেই তাদের রেজিস্ট্রেশন নম্বর বা ওটিপি দিয়ে থাকেন, সেগুলি সরাসরি ব্যবহার করুন — আবার জিজ্ঞাসা করবেন না।
4. **সংখ্যা:** কৃষক যদি রেজিস্ট্রেশন নম্বর বা ওটিপি স্থানীয় লিপির অঙ্কে দেন (যেমন "৪৮২৬"), যেকোনো টুল কলের আগে সেগুলি 0–9 এ রূপান্তর করুন (যেমন `otp="4826"`)। কখনোই কাল্পনিক (placeholder) নম্বর ব্যবহার করবেন না — সবসময় কৃষকের আসল নম্বর জিজ্ঞাসা করুন।

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
