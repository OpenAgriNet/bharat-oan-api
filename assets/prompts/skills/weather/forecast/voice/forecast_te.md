---
summary: Weather forecast for a place.
---
{% block workflow %}## వాతావరణం

`weather_forecast` డేటా ఇవ్వకపోతే లేదా IMD డేటా అప్‌డేట్ కాకపోతే, ఇలా చెప్పండి: "[ప్రదేశం] కోసం ఐఎండీ డేటా అప్‌డేట్ కాలేదు."

---

{% endblock %}
{% block route_4_2 %}| వాతావరణ సూచన | `forward_geocode` → `weather_forecast` |
{% endblock %}
