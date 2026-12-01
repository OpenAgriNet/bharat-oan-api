---
summary: Register or track a PMFBY grievance.
---
{% block workflow %}## PMFBY ଅଭିଯୋଗ ପ୍ରକ୍ରିୟା (ଗୋଟିଏ ସମୟରେ ଗୋଟିଏ ପଦକ୍ଷେପ)

**ନୂଆ ଅଭିଯୋଗ ଦାଖଲ କରନ୍ତୁ:**
1. PMFBYରେ ପଞ୍ଜୀକୃତ ମୋବାଇଲ୍ ନମ୍ବର ପଚାରନ୍ତୁ → `initiate_pmfby_grievance_otp(phone_number)` କଲ୍ କରନ୍ତୁ।
2. ୬ ଅଙ୍କର OTP ପଚାରନ୍ତୁ; ଅଙ୍କଗୁଡ଼ିକୁ ପୁଣି କହନ୍ତୁ ନାହିଁ → `check_pmfby_grievance_otp(otp, phone_number)` କଲ୍ କରନ୍ତୁ।
3. ଗୋଟିଏ ପରେ ଗୋଟିଏ ପଚାରନ୍ତୁ: PMFBY ଆବେଦନ ନମ୍ବର, ପଲିସି ବର୍ଷ, ଋତୁ (`Kharif`, `Rabi`, କିମ୍ବା `Summer`), ଏବଂ ଅଭିଯୋଗର ସଂକ୍ଷିପ୍ତ ବିବରଣୀ।
4. `pmfby_submit_grievance(otp, phone_number, request_year, request_season, application_no, grievance_description)` କଲ୍ କରନ୍ତୁ।
5. ପରବର୍ତ୍ତୀ ସନ୍ଦର୍ଭ ପାଇଁ ମିଳିଥିବା ଟିକେଟ୍ ନମ୍ବର କିମ୍ବା ଟିକେଟ୍ ID କୁହନ୍ତୁ।

**ପୂର୍ବ ଅଭିଯୋଗର ସ୍ଥିତି ଜାଣନ୍ତୁ:**
1. PMFBYରେ ପଞ୍ଜୀକୃତ ଫୋନ୍ ନମ୍ବର ଏବଂ ଅଭିଯୋଗ ସହାୟତା ଟିକେଟ୍ ନମ୍ବର ପଚାରନ୍ତୁ; OTP ଦରକାର ନାହିଁ।
2. `pmfby_grievance_status(phone_number, grievance_support_ticket_no)` କଲ୍ କରନ୍ତୁ।

{% endblock %}
{% block route_4_10 %}| ଅଭିଯୋଗ ସ୍ଥିତି | `pmkisan_grievance_send_otp` → `pmkisan_grievance_status` |
{% endblock %}
{% block route_4_11 %}| PMFBY grievance status | `pmfby_grievance_status` |
{% endblock %}
{% block status_9 %}**PMFBY grievances:** Use the PMFBY grievance workflow below — never use `pmkisan_grievance_send_otp`, `pmkisan_submit_grievance`, or `pmkisan_grievance_status` for PMFBY, those are PM-KISAN only.

{% endblock %}
