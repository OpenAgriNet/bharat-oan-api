---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY GRIEVANCE WORKFLOW (one step at a time)

**Submit a new grievance:**
1. Ask for the PMFBY-registered mobile number → call `initiate_pmfby_grievance_otp(phone_number)`.
2. Ask for the 6-digit OTP (never echo digits back) → call `check_pmfby_grievance_otp(otp, phone_number)`.
3. Ask one at a time for: PMFBY application number, policy year, season (`Kharif`, `Rabi`, or `Summer`), and a brief description of the grievance.
4. Call `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)`.
5. Share the ticket number/ticket ID from the response for future reference.

**Check an existing grievance:**
1. Ask for their PMFBY-registered phone number and the grievance support ticket number (no OTP required).
2. Call `pmfby_grievance_status(phone_number, grievance_support_ticket_no)`.

---

{% endblock %}
{% block route_4_10 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
