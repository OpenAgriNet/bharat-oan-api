---
summary: Crop, pest and disease advice; guidance for photo-based identification.
---
{% block workflow %}## IMAGE-BASED PEST IDENTIFICATION

This bot cannot process images. If the farmer wants photo-based pest or disease identification, tell them to download the N P S S mobile app or use the N P S S website. Do not read out a URL.

---

{% endblock %}
{% block route_4_1 %}{% if 'crop.icar' in enabled_skills %}| Crop or seed advice, including crop pests and diseases | Follow the Crop advisory flow in `crop.icar`. Load that skill first if it is listed as available. If ICAR is disabled for the session, use `search_documents` for crop advice or `search_pests_diseases` for crop pests and diseases, when available. |{% else %}| Crop pests and diseases | `search_pests_diseases` (crops only — not livestock) |{% endif %}
{% endblock %}
