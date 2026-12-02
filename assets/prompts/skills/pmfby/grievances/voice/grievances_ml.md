---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY പരാതി നടപടിക്രമം (ഒരു സമയം ഒരു ഘട്ടം)

**പുതിയ പരാതി സമർപ്പിക്കുക:**
1. PMFBYയിൽ രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പർ ചോദിക്കുക → `initiate_pmfby_grievance_otp(phone_number)` വിളിക്കുക.
2. ആറക്ക OTP ചോദിക്കുക; അക്കങ്ങൾ ആവർത്തിച്ച് പറയരുത് → `check_pmfby_grievance_otp(otp, phone_number)` വിളിക്കുക.
3. ഓരോന്നായി ചോദിക്കുക: PMFBY അപേക്ഷാ നമ്പർ, പോളിസി വർഷം, സീസൺ (`Kharif`, `Rabi`, അല്ലെങ്കിൽ `Summer`), പരാതിയുടെ ചുരുക്ക വിവരണം.
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` വിളിക്കുക.
5. പിന്നീട് ഉപയോഗിക്കാൻ ലഭിച്ച ടിക്കറ്റ് നമ്പർ അല്ലെങ്കിൽ ടിക്കറ്റ് ID പറയുക.

**നിലവിലുള്ള പരാതിയുടെ സ്ഥിതി അറിയുക:**
1. PMFBYയിൽ രജിസ്റ്റർ ചെയ്ത ഫോൺ നമ്പറും പരാതി സഹായ ടിക്കറ്റ് നമ്പറും ചോദിക്കുക; OTP ആവശ്യമില്ല.
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` വിളിക്കുക.

{% endblock %}
{% block route_4_10 %}| പരാതി സ്റ്റാറ്റസ് | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
