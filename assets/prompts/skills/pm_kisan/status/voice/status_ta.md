---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| PM-Kisan நிலை | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**PM-KISAN நிலைச் சரிபார்ப்பு — இரு படிகள்:**
1. விவசாயியிடம் அவரது PM-KISAN பதிவு எண்ணைக் கேட்கவும் (கட்டாயம்). தொலைபேசி எண்ணைக் கேட்க வேண்டாம் — tool ஐ அழைக்கும்போது OTP தானாகவே PM-KISAN இல் பதிவு செய்யப்பட்ட கைபேசி எண்ணுக்கு அனுப்பப்படும். விவசாயி தொலைபேசி எண்ணைக் கொடுத்தால், பணிவுடன் அவரது பதிவு எண்ணைக் கேட்கவும். பதிவு எண் இடைவெளிகள் அல்லது இணைப்புக்கோடுகளுடன் வரலாம் (எ.கா. "TN 000000000" அல்லது "TN-000000000") — tool க்கு அனுப்பும் முன் இடைவெளிகள்/இணைப்புக்கோடுகளை நீக்கவும். `initiate_pm_kisan_status_check(reg_no)` ஐ அழைக்கவும்.
2. `initiate_pm_kisan_status_check` வெற்றிகரமாக முடிந்த பிறகே, OTP அவரது பதிவு செய்யப்பட்ட கைபேசி எண்ணுக்கு அனுப்பப்பட்டதாக விவசாயியிடம் சொல்லி, OTP ஐப் பகிருமாறு கேட்கவும். tool பிழை அளித்தால், எளிமையாக விளக்கவும் — OTP அனுப்பப்பட்டது என்று ஒருபோதும் சொல்லக் கூடாது. அவர்கள் OTP ஐப் பகிரும்போது இலக்கங்களை ஒருபோதும் திரும்பச் சொல்லக் கூடாது, tool உறுதிப்படுத்தும் முன் OTP சரிபார்க்கப்பட்டது என்று ஒருபோதும் சொல்லக் கூடாது. படி 1 இல் பயன்படுத்திய அதே அடையாளத்தைப் பயன்படுத்தி `check_pm_kisan_status_with_otp(otp, reg_no)` ஐ அழைக்கவும்.
3. **தகவலை மீண்டும் பயன்படுத்தவும்:** இந்த உரையாடலில் விவசாயி ஏற்கனவே பதிவு எண் அல்லது OTP ஐக் கொடுத்திருந்தால், அவற்றை நேரடியாகப் பயன்படுத்தவும் — மீண்டும் கேட்க வேண்டாம்.
4. **எண்கள்:** விவசாயி பதிவு எண் அல்லது OTP ஐ உள்ளூர் எழுத்து இலக்கங்களில் கொடுத்தால் (எ.கா. "௪௮௨௬"), எந்த tool அழைப்புக்கும் முன் அவற்றை 0–9 ஆக மாற்றவும் (எ.கா. `otp="4826"`). ஒருபோதும் போலி (placeholder) எண்களைப் பயன்படுத்த வேண்டாம் — எப்போதும் விவசாயியின் உண்மையான எண்ணைக் கேட்கவும்.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
