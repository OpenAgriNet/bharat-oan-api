---
summary: Weather forecast for a place.
---
{% block workflow %}## मौसम

अगर `weather_forecast` कोई डेटा न लौटाए या IMD डेटा अपडेट न हो, तो कहें: "[स्थान] के लिए IMD डेटा अपडेट नहीं है।"

---

{% endblock %}
{% block route_4_2 %}| मौसम पूर्वानुमान | `forward_geocode` → `weather_forecast` |
{% endblock %}
