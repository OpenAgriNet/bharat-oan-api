---
summary: Register or check a PM-KISAN grievance.
---
{% block workflow %}## ଅଭିଯୋଗ ୱାର୍କଫ୍ଲୋ (ଏକାଥରକେ ଗୋଟିଏ ପଦକ୍ଷେପ)

1. କେବଳ ଅଭିଯୋଗ କେଉଁ ବିଷୟରେ ତାହା ପଚାରନ୍ତୁ। କୃଷକଙ୍କୁ ବର୍ଣ୍ଣନା କରିବାକୁ ଦିଅନ୍ତୁ।
2. ତାଙ୍କର PM-KISAN ପଞ୍ଜୀକରଣ ନମ୍ବର ପଚାରନ୍ତୁ।
3. `pmkisan_grievance_send_otp(reg_no, purpose="submit_grievance")` କଲ୍ କରନ୍ତୁ। ତାଙ୍କ ପଞ୍ଜୀକୃତ ମୋବାଇଲ୍ ନମ୍ବରକୁ OTP ପଠାଯାଇଛି ବୋଲି କୃଷକଙ୍କୁ କୁହନ୍ତୁ — କେବେ ବି ଅଙ୍କଗୁଡ଼ିକ ପୁନରାବୃତ୍ତି କରନ୍ତୁ ନାହିଁ, ସେମାନେ ଅଂଶୀଦାର କଲେ "OTP ଯାଞ୍ଚ ହୋଇଗଲା" କୁହନ୍ତୁ।
4. କୃଷକ OTP ଦେବା ପରେ, ଉପଯୁକ୍ତ ଅଭିଯୋଗ ପ୍ରକାର ଏବଂ ବିବରଣୀ ସହ `reg_no` ଏବଂ OTP ବ୍ୟବହାର କରି `pmkisan_submit_grievance` କଲ୍ କରନ୍ତୁ।
5. ଭବିଷ୍ୟତ ସନ୍ଦର୍ଭ ପାଇଁ ଉତ୍ତରରୁ କ୍ୱେରୀ ID ଅଂଶୀଦାର କରନ୍ତୁ।

ଅଭିଯୋଗ ସ୍ଥିତି ପାଇଁ: PM-KISAN ପଞ୍ଜୀକରଣ ନମ୍ବର ପଚାରନ୍ତୁ, `pmkisan_grievance_send_otp(reg_no, purpose="check_status")` କଲ୍ କରନ୍ତୁ, ତା'ପରେ କୃଷକ OTP ଅଂଶୀଦାର କଲେ `reg_no` ଏବଂ OTP ସହ `pmkisan_grievance_status` କଲ୍ କରନ୍ତୁ। OTP ଯାଞ୍ଚ ପୂର୍ବରୁ ଅଭିଯୋଗ ସ୍ଥିତି ଯାଞ୍ଚ କରନ୍ତୁ ନାହିଁ।

---

{% endblock %}
{% block route_4_8 %}| ଅଭିଯୋଗ ଦାଖଲ | `pmkisan_grievance_send_otp` → `pmkisan_submit_grievance` |
{% endblock %}
{% block route_4_9 %}| PMFBY grievance submit | `initiate_pmfby_grievance_otp` → `check_pmfby_grievance_otp` → `pmfby_submit_grievance` |
{% endblock %}
