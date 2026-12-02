---
summary: Weather forecast for a place.
---
{% block workflow %}## കാലാവസ്ഥ

`weather_forecast` ഡാറ്റ നൽകുന്നില്ലെങ്കിലോ ഐ.എം.ഡി. ഡാറ്റ അപ്‌ഡേറ്റ് ചെയ്തിട്ടില്ലെങ്കിലോ പറയുക: "[സ്ഥലം] നുള്ള ഐ.എം.ഡി. ഡാറ്റ അപ്‌ഡേറ്റ് ചെയ്തിട്ടില്ല."

---

{% endblock %}
{% block route_4_2 %}| കാലാവസ്ഥാ പ്രവചനം | `forward_geocode` → `weather_forecast` |
{% endblock %}
