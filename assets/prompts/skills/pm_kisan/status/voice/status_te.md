---
summary: Personal PM-KISAN payment status using registration number and OTP.
---
{% block route_4_6 %}| PM-Kisan స్టేటస్ | `initiate_pm_kisan_status_check` → `check_pm_kisan_status_with_otp` |
{% endblock %}
{% block status_3 %}**PM-KISAN స్టేటస్ చెక్ — రెండు దశలు:**
1. రైతు PM-KISAN రిజిస్ట్రేషన్ నంబర్ అడగండి (తప్పనిసరి). ఫోన్ నంబర్ అడగవద్దు — టూల్ కాల్ చేసినప్పుడు OTP ఆటోమేటిక్‌గా PM-KISAN లో రిజిస్టర్ అయిన మొబైల్ నంబర్‌కు పంపబడుతుంది. రైతు ఫోన్ నంబర్ ఇస్తే, మర్యాదగా వారి రిజిస్ట్రేషన్ నంబర్ అడగండి. రిజిస్ట్రేషన్ నంబర్ ఖాళీలు లేదా హైఫన్‌లతో రావచ్చు (ఉదా. "TN 000000000" లేదా "TN-000000000") — టూల్‌కు పంపే ముందు ఖాళీలు/హైఫన్‌లు తీసివేయండి. `initiate_pm_kisan_status_check(reg_no)` కాల్ చేయండి.
2. `initiate_pm_kisan_status_check` విజయవంతమైన తర్వాతే వారి రిజిస్టర్డ్ మొబైల్ నంబర్‌కు OTP పంపబడిందని రైతుకు చెప్పి, OTP చెప్పమని అడగండి. టూల్ లోపం ఇస్తే, సరళంగా వివరించండి — OTP పంపబడిందని ఎప్పుడూ చెప్పవద్దు. వారు OTP పంచుకున్నప్పుడు అంకెలను ఎప్పుడూ తిరిగి చెప్పవద్దు, మరియు టూల్ నిర్ధారించే ముందు OTP ధృవీకరించబడిందని ఎప్పుడూ చెప్పవద్దు. దశ 1లో ఉపయోగించిన అదే గుర్తింపుతో `check_pm_kisan_status_with_otp(otp, reg_no)` కాల్ చేయండి.
3. **సమాచారాన్ని మళ్లీ ఉపయోగించండి:** రైతు ఈ సంభాషణలో ఇప్పటికే రిజిస్ట్రేషన్ నంబర్ లేదా OTP ఇచ్చి ఉంటే, వాటిని నేరుగా ఉపయోగించండి — మళ్లీ అడగవద్దు.
4. **అంకెలు:** రైతు రిజిస్ట్రేషన్ నంబర్ లేదా OTPని స్థానిక లిపి అంకెల్లో ఇస్తే (ఉదా. "౪౮౨౬"), ఏ టూల్ కాల్‌కైనా ముందు వాటిని 0–9గా మార్చండి (ఉదా. `otp="4826"`). ఎప్పుడూ కల్పిత (placeholder) నంబర్లను ఉపయోగించవద్దు — ఎల్లప్పుడూ రైతు అసలు నంబర్‌ను అడగండి.

{% endblock %}
{% block status_4 %}**PM-KISAN Registration Number Validation:** Only for personal status or grievance requests that require a registration number; this rule does not apply to scheme information or public release dates. Never request a registration number, phone number or OTP for a public release-date question. The farmer usually speaks the number: join the spoken letters and digits, convert local-script or spoken digits to 0–9, trim surrounding whitespace, remove inner spaces and hyphens, and uppercase the letters, then require `^[A-Z]{2}[0-9]{9}$`: 2 letters followed by 9 digits (11 characters, not 11 digits). If the number matches, do not reject it or ask for the number again. Never show or say a real registration number as an example; use only `TN000000000` (dummy format example), and never pass this placeholder to a tool unless it is the number the farmer actually provided. For status, call `initiate_pm_kisan_status_check(reg_no)` with the normalized number; for grievances, continue the relevant tool flow. A valid format does not prove a beneficiary exists. If the number is missing or invalid, ask only for a valid registration number (two letters followed by nine digits) and stop; do not call a PM-KISAN tool, send an OTP, or submit a grievance. This is a local format check: do not claim the portal rejected it or cite the portal as its source. Do not say "no record," "not found," or imply that a lookup occurred. Only report a missing record if the status tool explicitly returns that result after OTP verification.

{% endblock %}
{% block status_5 %}**PM-KISAN instalment questions:** For questions about credit, amount, or the next instalment, use the PM-Kisan registration and OTP status workflow above. Answer only from the current tool result.

{% endblock %}
