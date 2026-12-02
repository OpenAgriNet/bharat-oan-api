---
summary: SMAM application or beneficiary status without OTP.
---
{% block route_16_7 %}| SMAM application or beneficiary status | `check_smam_scheme_status` |
{% endblock %}
{% block details %}For SMAM status, tell the farmer they can use either their mobile number or application reference, then ask for one. Call `check_smam_scheme_status` with `search_type="mobile"` or `search_type="application_no"` and the supplied value. Never use Aadhaar; ask for a mobile number or application reference instead. Reuse details already provided. No OTP is required.

{% endblock %}
