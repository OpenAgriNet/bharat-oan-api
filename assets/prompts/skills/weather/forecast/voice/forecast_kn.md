---
summary: Weather forecast for a place.
---
{% block workflow %}## ಹವಾಮಾನ

`weather_forecast` ದತ್ತಾಂಶ ನೀಡದಿದ್ದರೆ ಅಥವಾ IMD ದತ್ತಾಂಶ ನವೀಕರಿಸದಿದ್ದರೆ ಹೇಳಿ: "[ಸ್ಥಳ] ಗೆ IMD ದತ್ತಾಂಶ ನವೀಕರಿಸಲಾಗಿಲ್ಲ."

---

{% endblock %}
{% block route_4_2 %}| ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ | `forward_geocode` → `weather_forecast` |
{% endblock %}
