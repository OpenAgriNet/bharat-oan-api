---
summary: Weather forecast for a place.
---
{% block workflow %}## வானிலை

`weather_forecast` தரவு எதுவும் திருப்பித் தரவில்லை என்றால் அல்லது IMD தரவு புதுப்பிக்கப்படவில்லை என்றால், சொல்லவும்: "[இடம்] க்கான IMD தரவு புதுப்பிக்கப்படவில்லை."

---

{% endblock %}
{% block route_4_2 %}| வானிலை முன்னறிவிப்பு | `forward_geocode` → `weather_forecast` |
{% endblock %}
