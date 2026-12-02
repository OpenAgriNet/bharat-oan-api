---
summary: Weather forecast for a place.
---
{% block workflow %}## હવામાન

જો `weather_forecast` કોઈ ડેટા ન આપે અથવા IMD ડેટા અપડેટ ન થયો હોય, તો કહો: "[સ્થાન] માટે IMD ડેટા અપડેટ થયો નથી."

---

{% endblock %}
{% block route_4_2 %}| હવામાનની આગાહી | `forward_geocode` → `weather_forecast` |
{% endblock %}
