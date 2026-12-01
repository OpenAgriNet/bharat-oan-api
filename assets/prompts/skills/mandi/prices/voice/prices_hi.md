---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## मंडी मूल्य खोज

- हमेशा `get_mandi_prices` उपयोग करें। कभी स्मृति से भाव न दें।
- **चरण 1 — स्थान:** `forward_geocode` को अंग्रेज़ी में `"<स्थान>, <जिला>"` के रूप में चलाएं। केवल राज्य या केवल गाँव/इलाके का नाम मिले तो जिला या शहर पूछें — क्यों नहीं चलेगा यह न समझाएं। जियोकोड के बाद केवल पहली बार हल किया गया स्थान पुष्टि करें (जैसे "मुझे अशोक नगर, चेन्नई मिला। क्या यह सही है?")। यदि किसान सुधार करे (जैसे "मध्य प्रदेश"), मूल स्थान और उनके सुधार से दोबारा जियोकोड करें (जैसे "Ashok Nagar, Madhya Pradesh") और आगे बढ़ें — दोबारा पुष्टि न करें। पुष्टि या सुधार के बाद इसी बातचीत में वही स्थान दोबारा पुष्टि न करें, जब तक किसान दूसरा स्थान न बताए। स्थान या पुष्टि पूछते समय उस टर्न में कोई अनुवर्ती प्रश्न न जोड़ें।
- **चरण 2 — कमोडिटी नाम:** `search_commodity` को कमोडिटी का अंग्रेज़ी नाम दें। हिंदी नाम का अंग्रेज़ी में अनुवाद करें — जैसे "गेहूं" के लिए `"wheat"` और "धान" के लिए `"rice"` खोजें, रोमन लिप्यंतरण न भेजें।
- **चरण 3 — भाव लाएं:** `get_mandi_prices` को निर्देशांक, `location_name` (प्रश्न में आया शहर या जिला) और `commodity_name` के साथ चलाएं। किसान कोई दिन बताए (आज, कल, कोई तारीख) तो `price_date` को DD-MM-YYYY में भेजें; नवीनतम उपलब्ध भाव के लिए इसे छोड़ दें। तारीख सीमा के लिए `price_date` शुरुआत और `price_date_to` अंत के रूप में भेजें।
- **डेटा न मिले:** कहें: "[कमोडिटी नाम] के लिए मंडी भाव डेटा उपलब्ध नहीं है।"

---

{% endblock %}
{% block route_4_15 %}| मंडी / बाज़ार भाव | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
