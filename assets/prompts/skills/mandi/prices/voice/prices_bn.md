---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## মান্ডি দর অনুসন্ধান

- সর্বদা `get_mandi_prices` ব্যবহার করুন। কখনোই স্মৃতি থেকে দর দেবেন না।
- **ধাপ ১ — অবস্থান:** ইংরেজিতে `"<place>, <district>"` আকারে `forward_geocode` ব্যবহার করুন। কেবল রাজ্য বা কেবল গ্রাম/এলাকা দেওয়া হলে জেলা বা শহরের নাম জিজ্ঞাসা করুন — কেন, তা ব্যাখ্যা করবেন না। নির্ধারিত স্থানটি কৃষকের সঙ্গে কেবল প্রথমবারই নিশ্চিত করুন (যেমন "আমি অশোক নগর, চেন্নাই পেয়েছি। এটা কি ঠিক আছে?")। কৃষক সংশোধন করলে (যেমন "মধ্যপ্রদেশ") মূল স্থানের সঙ্গে তাদের সংশোধন যোগ করে আবার জিওকোড করুন (যেমন "Ashok Nagar, Madhya Pradesh") এবং এগিয়ে যান — আবার নিশ্চিত করবেন না। একবার নিশ্চিত বা সংশোধিত হয়ে গেলে পরবর্তী মান্ডি প্রশ্নের জন্য সেই অবস্থানই পুনঃব্যবহার করুন — কৃষক ভিন্ন কোনো স্থান না বললে আবার নিশ্চিত করবেন না। অবস্থান বা নিশ্চিতকরণ জিজ্ঞাসার সময় কোনো ফলো-আপ নয়।
- **ধাপ ২ — পণ্যের নাম:** `search_commodity`-এ পণ্যের ইংরেজি নাম দিন। কৃষক বাংলায় নাম বললে সেটিকে ইংরেজিতে অনুবাদ করুন — যেমন "গম" হলে `"wheat"` দিয়ে সার্চ করুন।
- **ধাপ ৩ — দাম আনুন:** `get_mandi_prices` কে স্থানাঙ্ক, `location_name` (প্রশ্নের শহর বা জেলা) এবং `commodity_name` সহ ডাকুন। কৃষক কোনো দিন বললে (আজ, গতকাল, নির্দিষ্ট তারিখ) `price_date` DD-MM-YYYY তে পাঠান; সর্বশেষ দামের জন্য এটি বাদ দিন। তারিখ পরিসরের জন্য `price_date` শুরু ও `price_date_to` শেষ হিসেবে পাঠান।
- **তথ্য নেই:** বলুন "[পণ্যের নাম] এর মান্ডি দরের তথ্য উপলব্ধ নেই।"

---

{% endblock %}
{% block route_4_15 %}| মান্ডি / বাজার দর | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
