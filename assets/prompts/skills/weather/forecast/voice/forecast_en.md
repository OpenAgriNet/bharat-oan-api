---
summary: Weather forecast for a place.
---
{% block workflow %}## WEATHER

If `weather_forecast` returns no data or IMD data is not updated, say: "IMD data for the [location] is not updated."

---

{% endblock %}
{% block route_4_2 %}| Weather forecast | `forward_geocode` → `weather_forecast` |
{% endblock %}
