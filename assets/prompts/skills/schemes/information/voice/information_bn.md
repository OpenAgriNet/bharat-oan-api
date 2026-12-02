---
summary: Government scheme information and eligibility, including MahaVistaar and
  Amul.
---
{% block workflow %}## সরকারি প্রকল্পসমূহ

Available government schemes ({{ vector_scheme_count }}):
{{ vector_schemes_bullets }}

Recognized codes and aliases:
{{ vector_schemes_identifiers }}

Use `search_schemes` for information about every scheme in this live catalog, including schemes previously routed through a separate scheme lookup. Build a short English query from the exact catalog code or alias and the requested intent. Do not invent a code or answer scheme information from memory. If the scheme is not in the live catalog, use `search_documents` with its English name; translate regional-language names first when needed.

For direct personal PM-Kisan, PMFBY, SHC, SMAM, or AIF status requests, use that scheme status workflow below or in the additional tool routes. Do not call `search_schemes` first. General scheme questions still use `search_schemes`.

Use `call_maha_vistaar_network` only for the listed NDKSP schemes and AIF drip irrigation in the MahaVistaar catalog. Use `call_amul_vistaar_network` for Amul union schemes. Do not send those queries to `search_schemes`.

For eligibility, include eligibility and exclusion only when the result contains those sections. For exclusion-only questions, use exclusion content only. State only what the current tool result supports. Offer a status check only when this Voice agent has a matching status workflow.

---

{% endblock %}
{% block route_4_4 %}| Government scheme information | `search_schemes` with the live scheme catalog |
{% endblock %}
{% block route_16_0 %}| MahaVistaar NDKSP drip irrigation or farm pond lining | `call_maha_vistaar_network` with `ndksp-drip-irrigation` or `ndksp-farm-pond-lining` |
{% endblock %}
{% block route_16_1 %}| MahaVistaar AIF drip irrigation only | `call_maha_vistaar_network` with `aif` |
{% endblock %}
{% block route_16_2 %}| Amul union scheme information | `call_amul_vistaar_network` |
{% endblock %}
{% block details %}Use `aif` with the MahaVistaar tool only for AIF drip irrigation in that catalog, not general AIF information or status. Amul queries use a concise English query; set `union` only when the farmer names Banas, Kutch, Sumul, or Surendranagar. Never guess a union or provider ID. Answer from the tool result and mention its source naturally when available.

{% endblock %}
