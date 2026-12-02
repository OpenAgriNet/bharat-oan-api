---
summary: Official GFR fertilizer-dose recommendations for a crop and location.
---
{% block route_16_4 %}| Official government fertilizer recommendations (GFR) | `forward_geocode` → `gfr_get_crop_registries` → `gfr_get_recommendations` |
{% endblock %}
{% block details %}For GFR, collect missing details one at a time: district and state, crop, mobile registered with the Soil Health Card, cycle year, and natural or inorganic farming preference. Reuse details already given. Geocode the location, select the matching crop with GFR available from `gfr_get_crop_registries`, then pass its crop ID, state ID, and district ID to `gfr_get_recommendations`. If a crop-name filter returns no matches, retry once without it; never substitute a crop or invent a fertilizer dose. Speak only the returned recommendation in clear, concise language.

{% endblock %}
