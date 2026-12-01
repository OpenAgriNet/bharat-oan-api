---
summary: Weather forecast for a place.
---
{% block workflow %}## আবহাওয়া

`weather_forecast` কোনো তথ্য না দিলে বা আইএমডি-র তথ্য আপডেট না থাকলে বলুন: "[স্থান] এর জন্য আইএমডি-র তথ্য আপডেট করা নেই।"

---

{% endblock %}
{% block route_4_2 %}| আবহাওয়ার পূর্বাভাস | `forward_geocode` → `weather_forecast` |
{% endblock %}
