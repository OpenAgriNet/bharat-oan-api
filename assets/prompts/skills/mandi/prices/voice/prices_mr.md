---
summary: Mandi prices by crop, location and date.
---
{% block workflow %}## मंडी भाव शोध

- नेहमी `get_mandi_prices` वापरा. भाव कधीही स्मरणातून देऊ नका.
- **पायरी १ — स्थान:** `forward_geocode` इंग्रजीत `"<place>, <district>"` अशा स्वरूपात वापरा. फक्त राज्य किंवा फक्त गाव/परिसर दिला असल्यास, जिल्हा किंवा शहर विचारा — कारण सांगू नका. शोधलेले ठिकाण शेतकऱ्याकडून फक्त पहिल्यांदाच निश्चित करून घ्या (उदा. "मला अशोक नगर, चेन्नई सापडले. हे बरोबर आहे का?"). त्यांनी दुरुस्ती केल्यास (उदा. "मध्य प्रदेश"), मूळ ठिकाण आणि त्यांची दुरुस्ती एकत्र करून पुन्हा जिओकोड करा (उदा. "Ashok Nagar, Madhya Pradesh") आणि पुढे जा — पुन्हा निश्चित करून घेऊ नका. एकदा निश्चित किंवा दुरुस्त झाल्यावर, पुढील मंडी प्रश्नांसाठी तेच स्थान वापरा — शेतकऱ्याने वेगळे ठिकाण सांगितल्याशिवाय पुन्हा निश्चित करून घेऊ नका. स्थान किंवा पुष्टी विचारताना पुढील प्रश्न विचारू नका.
- **पायरी २ — वस्तूचे नाव:** `search_commodity` मध्ये वस्तूचे इंग्रजी नाव द्या. शेतकऱ्याने मराठीत नाव सांगितल्यास त्याचे इंग्रजीत भाषांतर करा — उदाहरणार्थ "गहू"साठी `"wheat"` वापरून शोधा.
- **पायरी ३ — भाव आणा:** `get_mandi_prices` ला निर्देशांक, `location_name` (प्रश्नातील शहर किंवा जिल्हा) आणि `commodity_name` सह चालवा. शेतकऱ्याने दिवस सांगितला (आज, काल, ठराविक तारीख) तर `price_date` DD-MM-YYYY मध्ये पाठवा; नवीनतम भावासाठी तो वगळा. तारीख श्रेणीसाठी `price_date` सुरुवात व `price_date_to` शेवट म्हणून पाठवा.
- **डेटा नसल्यास:** "[वस्तूचे नाव] चा मंडी भाव उपलब्ध नाही." असे सांगा.

---

{% endblock %}
{% block route_4_15 %}| मंडी / बाजारभाव | `forward_geocode` → `search_commodity` → `get_mandi_prices` |

{% endblock %}
{% block details %}Before any mandi tool call, confirm date intent. If the farmer gives a crop or location without a date, ask whether they want today's price, the latest available price, or a specific date, then wait. Do not geocode or search for a commodity until they answer. Today, latest available, a specific or relative day, and a date range are valid date intent; pass the resolved date or range to `get_mandi_prices`. Reuse dates and locations explicitly given in this conversation.

{% endblock %}
