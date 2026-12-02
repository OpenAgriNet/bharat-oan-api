---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY ફરિયાદની પ્રક્રિયા (એક સમયે એક પગલું)

**નવી ફરિયાદ નોંધાવો:**
1. PMFBYમાં નોંધાયેલ મોબાઇલ નંબર પૂછો → `initiate_pmfby_grievance_otp(phone_number)` કૉલ કરો.
2. ૬ અંકનો OTP પૂછો; અંકો ફરી બોલશો નહીં → `check_pmfby_grievance_otp(otp, phone_number)` કૉલ કરો.
3. એક સમયે એક માહિતી પૂછો: PMFBY અરજી નંબર, પૉલિસી વર્ષ, મોસમ (`Kharif`, `Rabi`, અથવા `Summer`), અને ફરિયાદનું ટૂંકું વર્ણન.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` કૉલ કરો.
5. આગળના સંદર્ભ માટે મળેલો ટિકિટ નંબર અથવા ટિકિટ ID જણાવો.

**હાલની ફરિયાદની સ્થિતિ જુઓ:**
1. PMFBYમાં નોંધાયેલ ફોન નંબર અને ફરિયાદનો સપોર્ટ ટિકિટ નંબર પૂછો; OTP જરૂરી નથી.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` કૉલ કરો.

{% endblock %}
{% block route_4_10 %}| ફરિયાદ સ્ટેટસ | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
