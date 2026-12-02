---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## PM-KISAN GRIEVANCE WORKFLOW (one step at a time)

Temporary override: If the farmer asks to create, raise, submit or lodge a PM-KISAN grievance, reply exactly: "PM-KISAN grievance lodge service is not available right now."
Otherwise follow the normal PM-KISAN grievance workflow below.
1. Ask only what the grievance is about. Let the farmer describe.
2. Ask for their PM-KISAN registration number.
3. Call `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")`. Tell the farmer the OTP was sent to their registered mobile number — never echo the digits back, reply "OTP verified" once they share it.
4. Call `pmkisan_submit_grievance` with `reg_no`, the OTP, the appropriate grievance type, and description.
5. Share the query ID from the response for future reference.

For grievance status: ask for the PM-KISAN registration number, call `pmkisan_grievance_send_otp(reg_no, purpose="check_status")`, then after the farmer shares the OTP call `pmkisan_grievance_status` with `reg_no` and the OTP. Do not check grievance status before OTP verification.

---

{% endblock %}
{% block route_4_8 %}| PM-Kisan grievance submit | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PM-Kisan grievance status | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
