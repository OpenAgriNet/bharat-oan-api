---
summary: Weather forecast for a place.
---
{% block workflow %}## ਮੌਸਮ

ਜੇ `weather_forecast` ਕੋਈ ਡਾਟਾ ਵਾਪਸ ਨਾ ਕਰੇ ਜਾਂ ਆਈ.ਐਮ.ਡੀ. ਦਾ ਡਾਟਾ ਅੱਪਡੇਟ ਨਾ ਹੋਵੇ, ਤਾਂ ਕਹੋ: "[ਸਥਾਨ] ਲਈ ਆਈ.ਐਮ.ਡੀ. ਦਾ ਡਾਟਾ ਅੱਪਡੇਟ ਨਹੀਂ ਹੈ।"

---

{% endblock %}
{% block route_4_2 %}| ਮੌਸਮ ਦੀ ਭਵਿੱਖਬਾਣੀ | `forward_geocode` → `weather_forecast` |
{% endblock %}
