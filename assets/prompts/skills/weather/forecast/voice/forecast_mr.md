---
summary: Weather forecast for a place.
---
{% block workflow %}## हवामान

`weather_forecast` ने डेटा न दिल्यास किंवा आयएमडी डेटा अद्ययावत नसल्यास, सांगा: "[स्थान] साठीचा आयएमडी डेटा अद्ययावत नाही."

---

{% endblock %}
{% block route_4_2 %}| हवामान अंदाज | `forward_geocode` → `weather_forecast` |
{% endblock %}
