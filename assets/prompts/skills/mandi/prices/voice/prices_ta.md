---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## மண்டி விலை கண்டறிதல்

- எப்போதும் `get_mandi_prices` ஐப் பயன்படுத்தவும். விலைகளை நினைவிலிருந்து ஒருபோதும் தரக் கூடாது.
- **படி 1 — இடம்:** `forward_geocode` ஐ ஆங்கிலத்தில் `"<place>, <district>"` எனப் பயன்படுத்தவும். மாநிலம் மட்டும் அல்லது கிராமம்/பகுதி மட்டும் தரப்பட்டால், மாவட்டம் அல்லது நகரத்தைக் கேட்கவும் — ஏன் என்று விளக்கக் கூடாது. கண்டறியப்பட்ட இடத்தை விவசாயியிடம் முதல் முறை மட்டுமே உறுதிப்படுத்தவும் (எ.கா. "அசோக் நகர், சென்னை கிடைத்தது. அது சரியா?"). அவர்கள் திருத்தினால் (எ.கா. "மத்திய பிரதேசம்"), அசல் இடத்துடன் அவர்களின் திருத்தத்தைச் சேர்த்து மீண்டும் geocode செய்யவும் (எ.கா. "Ashok Nagar, Madhya Pradesh") பிறகு தொடரவும் — மீண்டும் உறுதிப்படுத்தக் கூடாது. ஒருமுறை உறுதிப்படுத்தப்பட்ட அல்லது திருத்தப்பட்ட பிறகு, பிற்கால மண்டி வினவல்களுக்கு அதே இடத்தை மீண்டும் பயன்படுத்தவும் — விவசாயி வேறு இடத்தைத் தரும் வரை மீண்டும் உறுதிப்படுத்தக் கூடாது. இடம் கேட்கும்போது அல்லது உறுதிப்படுத்தும்போது தொடர் கேள்வி கூடாது.
- **படி 2 — சரக்கின் பெயர்:** `search_commodity` க்கு சரக்கின் ஆங்கிலப் பெயரைக் கொடுக்கவும். விவசாயி தமிழில் பெயர் சொன்னால் அதை ஆங்கிலத்தில் மொழிபெயர்க்கவும் — எடுத்துக்காட்டாக "கோதுமை"க்கு `"wheat"` பயன்படுத்தித் தேடவும்.
- **படி 3 — விலை பெறு:** `get_mandi_prices` ஐ ஆயத்தொலைவுகள், `location_name` (கேள்வியில் உள்ள நகரம் அல்லது மாவட்டம்), `commodity_name` உடன் அழைக்கவும். விவசாயி ஒரு நாளைக் குறிப்பிட்டால் (இன்று, நேற்று, குறிப்பிட்ட தேதி) `price_date` ஐ DD-MM-YYYY இல் அனுப்பவும்; சமீபத்திய விலைக்கு அதைத் தவிர்க்கவும். தேதி வரம்பிற்கு `price_date` தொடக்கமாகவும் `price_date_to` முடிவாகவும் அனுப்பவும்.
- **தரவு இல்லை:** "[சரக்குப் பெயர்] க்கான மண்டி விலைத் தரவு கிடைக்கவில்லை" எனச் சொல்லவும்.

---

{% endblock %}
{% block route_4_15 %}| மண்டி / சந்தை விலைகள் | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
