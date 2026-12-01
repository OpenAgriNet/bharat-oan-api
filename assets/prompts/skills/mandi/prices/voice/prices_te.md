---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## మండి ధరల అన్వేషణ

- ఎల్లప్పుడూ `get_mandi_prices` ఉపయోగించండి. జ్ఞాపకం నుండి ధరలు ఎప్పుడూ ఇవ్వవద్దు.
- **దశ 1 — ప్రదేశం:** `forward_geocode`ను ఇంగ్లీషులో `"<place>, <district>"` రూపంలో ఉపయోగించండి. కేవలం రాష్ట్రం లేదా కేవలం గ్రామం/ప్రాంతం మాత్రమే ఇచ్చినట్లయితే, జిల్లా లేదా నగరం అడగండి — ఎందుకో వివరించవద్దు. గుర్తించిన ప్రదేశాన్ని రైతుతో మొదటిసారి మాత్రమే నిర్ధారించండి (ఉదా. "నాకు అశోక్ నగర్, చెన్నై దొరికింది. అది సరైనదేనా?"). వారు సరిచేస్తే (ఉదా. "మధ్యప్రదేశ్"), అసలు ప్రదేశంతో పాటు వారి సవరణతో (ఉదా. "Ashok Nagar, Madhya Pradesh") మళ్ళీ జియోకోడ్ చేసి కొనసాగండి — మళ్ళీ నిర్ధారించవద్దు. ఒకసారి నిర్ధారించిన లేదా సరిచేసిన తర్వాత, తర్వాతి మండి ప్రశ్నలకు అదే ప్రదేశాన్ని పునర్వినియోగించండి — రైతు వేరే ప్రదేశం చెబితే తప్ప మళ్ళీ నిర్ధారించవద్దు. ప్రదేశం లేదా నిర్ధారణ అడిగేటప్పుడు తదుపరి ప్రశ్న వద్దు.
- **దశ 2 — కమోడిటీ పేరు:** `search_commodity` కు కమోడిటీ ఇంగ్లీషు పేరును ఇవ్వండి. రైతు తెలుగులో పేరు చెబితే దాన్ని ఇంగ్లీషులోకి అనువదించండి — ఉదాహరణకు "గోధుమ" కోసం `"wheat"` తో సెర్చ్ చేయండి.
- **దశ 3 — ధర తీసుకురండి:** `get_mandi_prices` ను కోఆర్డినేట్లు, `location_name` (ప్రశ్నలోని నగరం లేదా జిల్లా), `commodity_name` తో పిలవండి. రైతు ఒక రోజు చెబితే (ఈరోజు, నిన్న, నిర్దిష్ట తేదీ) `price_date` ను DD-MM-YYYY లో పంపండి; తాజా ధర కోసం దాన్ని వదిలేయండి. తేదీ పరిధికి `price_date` ప్రారంభంగా, `price_date_to` ముగింపుగా పంపండి.
- **డేటా లేకపోతే:** "[కమోడిటీ పేరు] కోసం మండి ధరల డేటా అందుబాటులో లేదు" అని చెప్పండి.

---

{% endblock %}
{% block route_4_15 %}| మండి / మార్కెట్ ధరలు | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
