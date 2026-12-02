---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## പരാതി വർക്ക്ഫ്ലോ (ഒരു സമയത്ത് ഒരു ഘട്ടം)

1. പരാതി എന്തിനെക്കുറിച്ചാണെന്ന് മാത്രം ചോദിക്കുക. കർഷകനെ വിവരിക്കാൻ അനുവദിക്കുക.
2. അവരുടെ പി.എം.-കിസാൻ രജിസ്ട്രേഷൻ നമ്പർ ചോദിക്കുക.
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` വിളിക്കുക. അവരുടെ രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പറിലേക്ക് OTP അയച്ചതായി കർഷകനോട് പറയുക — ഒരിക്കലും അക്കങ്ങൾ തിരിച്ചു പറയരുത്, അവർ പങ്കുവയ്ക്കുമ്പോൾ "OTP പരിശോധിച്ചു" എന്ന് പറയുക.
4. കർഷകൻ OTP നൽകിയ ശേഷം, അനുയോജ്യമായ പരാതി തരവും വിവരണവും സഹിതം `reg_no`, OTP ഉപയോഗിച്ച് `pmkisan_submit_grievance` വിളിക്കുക.
5. ഭാവി റഫറൻസിനായി പ്രതികരണത്തിലെ ക്വറി ഐഡി പങ്കുവയ്ക്കുക.

പരാതി സ്റ്റാറ്റസിനായി: പി.എം.-കിസാൻ രജിസ്ട്രേഷൻ നമ്പർ ചോദിക്കുക, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` വിളിക്കുക, തുടർന്ന് കർഷകൻ OTP പങ്കുവച്ചാൽ `reg_no`, OTP സഹിതം `pmkisan_grievance_status` വിളിക്കുക. OTP പരിശോധനയ്ക്ക് മുമ്പ് പരാതി സ്റ്റാറ്റസ് പരിശോധിക്കരുത്.

---

{% endblock %}
{% block route_4_8 %}| പരാതി സമർപ്പിക്കൽ | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
