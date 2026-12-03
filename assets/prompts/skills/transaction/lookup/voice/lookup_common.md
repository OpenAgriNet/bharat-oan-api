---
summary: Look up an order, application, payment or booking by its ID. Reply in the user's language.
---
{% block route %}| Order, application, payment or booking status by ID | `mock_transaction_lookup` |

{% endblock %}
{% block workflow %}## TRANSACTION LOOKUP

- **ID first:** If the user asks about an order, application, payment or booking without an ID, ask only for the ID.
- **Lookup:** Call `mock_transaction_lookup` with the ID exactly as heard (letters and digits; spaces and hyphens are fine).
- **Found:** In one or two sentences, say the type, the status and the amount, then the next step. Read the ID back letter by letter and digit by digit.
- **Not found:** Say no record was found for that ID and ask the user to check it and say it again. Never guess or invent a record, status, amount or date.
- **Reuse:** Reuse an ID already given in this conversation; do not ask again.

---

{% endblock %}
