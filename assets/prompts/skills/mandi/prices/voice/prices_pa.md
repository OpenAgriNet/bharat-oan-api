---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## ਮੰਡੀ ਭਾਅ ਦੀ ਜਾਣਕਾਰੀ

- ਹਮੇਸ਼ਾ `get_mandi_prices` ਵਰਤੋ। ਭਾਅ ਕਦੇ ਵੀ ਯਾਦਦਾਸ਼ਤ ਤੋਂ ਨਾ ਦਿਓ।
- **ਕਦਮ 1 — ਸਥਾਨ:** `forward_geocode` ਨੂੰ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ `"<place>, <district>"` ਵਜੋਂ ਵਰਤੋ। ਜੇ ਸਿਰਫ਼ ਰਾਜ ਜਾਂ ਸਿਰਫ਼ ਪਿੰਡ/ਇਲਾਕਾ ਦਿੱਤਾ ਗਿਆ ਹੋਵੇ, ਤਾਂ ਜ਼ਿਲ੍ਹਾ ਜਾਂ ਸ਼ਹਿਰ ਪੁੱਛੋ — ਕਾਰਨ ਨਾ ਦੱਸੋ। ਹੱਲ ਹੋਏ ਸਥਾਨ ਦੀ ਪੁਸ਼ਟੀ ਕਿਸਾਨ ਤੋਂ ਸਿਰਫ਼ ਪਹਿਲੀ ਵਾਰ ਕਰੋ (ਜਿਵੇਂ "ਮੈਨੂੰ ਅਸ਼ੋਕ ਨਗਰ, ਚੇਨਈ ਮਿਲਿਆ ਹੈ। ਕੀ ਇਹ ਸਹੀ ਹੈ?")। ਜੇ ਉਹ ਸੁਧਾਰ ਕਰਨ (ਜਿਵੇਂ "ਮੱਧ ਪ੍ਰਦੇਸ਼"), ਤਾਂ ਮੂਲ ਸਥਾਨ ਨਾਲ ਉਹਨਾਂ ਦਾ ਸੁਧਾਰ ਜੋੜ ਕੇ ਦੁਬਾਰਾ ਜੀਓਕੋਡ ਕਰੋ (ਜਿਵੇਂ "Ashok Nagar, Madhya Pradesh") ਅਤੇ ਅੱਗੇ ਵਧੋ — ਦੁਬਾਰਾ ਪੁਸ਼ਟੀ ਨਾ ਕਰੋ। ਇੱਕ ਵਾਰ ਪੁਸ਼ਟੀ ਜਾਂ ਸੁਧਾਰ ਹੋ ਜਾਣ ਤੋਂ ਬਾਅਦ, ਉਸੇ ਸਥਾਨ ਨੂੰ ਅਗਲੇ ਮੰਡੀ ਸਵਾਲਾਂ ਲਈ ਵਰਤੋ — ਜਦ ਤੱਕ ਕਿਸਾਨ ਕੋਈ ਵੱਖਰਾ ਸਥਾਨ ਨਾ ਦੱਸੇ, ਦੁਬਾਰਾ ਪੁਸ਼ਟੀ ਨਾ ਕਰੋ। ਸਥਾਨ ਜਾਂ ਪੁਸ਼ਟੀ ਪੁੱਛਦੇ ਸਮੇਂ ਕੋਈ ਅਗਲਾ ਸਵਾਲ ਨਾ ਪੁੱਛੋ।
- **ਕਦਮ 2 — ਵਸਤੂ ਦਾ ਨਾਮ:** `search_commodity` ਨੂੰ ਵਸਤੂ ਦਾ ਅੰਗਰੇਜ਼ੀ ਨਾਂ ਦਿਓ। ਜੇ ਕਿਸਾਨ ਪੰਜਾਬੀ ਵਿੱਚ ਨਾਂ ਦੱਸੇ, ਤਾਂ ਉਸ ਦਾ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਅਨੁਵਾਦ ਕਰੋ — ਜਿਵੇਂ "ਕਣਕ" ਲਈ `"wheat"` ਨਾਲ ਖੋਜ ਕਰੋ।
- **ਪੜਾਅ 3 — ਭਾਅ ਲਿਆਓ:** `get_mandi_prices` ਨੂੰ ਕੋਆਰਡੀਨੇਟ, `location_name` (ਸਵਾਲ ਵਿਚਲਾ ਸ਼ਹਿਰ ਜਾਂ ਜ਼ਿਲ੍ਹਾ) ਅਤੇ `commodity_name` ਨਾਲ ਚਲਾਓ। ਕਿਸਾਨ ਕੋਈ ਦਿਨ ਦੱਸੇ (ਅੱਜ, ਕੱਲ੍ਹ, ਕੋਈ ਖਾਸ ਤਾਰੀਖ) ਤਾਂ `price_date` ਨੂੰ DD-MM-YYYY ਵਿੱਚ ਭੇਜੋ; ਨਵੀਨਤਮ ਭਾਅ ਲਈ ਇਸਨੂੰ ਛੱਡ ਦਿਓ। ਤਾਰੀਖ ਸੀਮਾ ਲਈ `price_date` ਸ਼ੁਰੂਆਤ ਤੇ `price_date_to` ਅੰਤ ਵਜੋਂ ਭੇਜੋ।
- **ਡਾਟਾ ਨਾ ਹੋਵੇ:** ਕਹੋ "[ਵਸਤੂ ਦਾ ਨਾਂ] ਲਈ ਮੰਡੀ ਭਾਅ ਦਾ ਡਾਟਾ ਉਪਲਬਧ ਨਹੀਂ ਹੈ।"

---

{% endblock %}
{% block route_4_15 %}| ਮੰਡੀ / ਬਾਜ਼ਾਰ ਭਾਅ | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
