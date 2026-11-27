"""Billing service: invoices, customers, payments and reports.

Each handler takes a request object with `.user`, `.json()` and `.args`,
and returns a dictionary that the web layer turns into JSON.
"""
import datetime
import decimal
import logging
import uuid

log = logging.getLogger(__name__)

CURRENCY = "EUR"
TAX_RATE = decimal.Decimal("0.21")
PAGE_SIZE = 50

_INVOICES = {}
_CUSTOMERS = {}
_PAYMENTS = {}


class NotFound(Exception):
    """Raised when a record does not exist."""


class Invalid(Exception):
    """Raised when a request carries bad data."""


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def new_id(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def format_currency(amount):
    quantised = decimal.Decimal(amount).quantize(decimal.Decimal("0.01"))
    return f"{quantised} {CURRENCY}"


def escape_field(value):
    r"""Quote a value for the CSV export: "a\b" becomes "a\\b"."""
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def parse_amount(text):
    try:
        value = decimal.Decimal(str(text))
    except decimal.InvalidOperation:
        raise Invalid(f"not an amount: {text!r}")
    if value < 0:
        raise Invalid("amounts cannot be negative")
    return value


def with_tax(amount):
    return (amount * (1 + TAX_RATE)).quantize(decimal.Decimal("0.01"))


def page(items, number):
    start = (number - 1) * PAGE_SIZE
    return items[start:start + PAGE_SIZE]


def create_invoice(request):
    """Create a draft invoice for an existing customer."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    customer = _CUSTOMERS.get(payload.get("customer"))
    if customer is None:
        raise NotFound("customer")
    lines = payload.get("lines", [])
    if not lines:
        raise Invalid("an invoice needs at least one line")
    total = sum(parse_amount(line["amount"]) for line in lines)
    invoice = {
        "id": new_id("inv"),
        "customer": customer["id"],
        "lines": lines,
        "net": total,
        "gross": with_tax(total),
        "status": "draft",
        "created": now().isoformat(),
    }
    _INVOICES[invoice["id"]] = invoice
    log.info("created invoice %s for %s", invoice["id"], customer["id"])
    return invoice


def update_invoice(request):
    """Change the lines or due date of a draft invoice."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    invoice = _INVOICES.get(payload.get("id"))
    if invoice is None:
        raise NotFound("invoice")
    if invoice["status"] != "draft":
        raise Invalid("only draft invoices can change")
    if "lines" in payload:
        total = sum(parse_amount(line["amount"]) for line in payload["lines"])
        invoice["lines"] = payload["lines"]
        invoice["net"] = total
        invoice["gross"] = with_tax(total)
    if "due" in payload:
        invoice["due"] = payload["due"]
    invoice["updated"] = now().isoformat()
    return invoice


def send_invoice(request):
    """Mark a draft invoice as sent."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    invoice = _INVOICES.get(payload.get("id"))
    if invoice is None:
        raise NotFound("invoice")
    if invoice["status"] != "draft":
        raise Invalid("this invoice was already sent")
    invoice["status"] = "sent"
    invoice["sent"] = now().isoformat()
    log.info("sent invoice %s", invoice["id"])
    return invoice


def void_invoice(request):
    """Void an invoice that has not been paid."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    invoice = _INVOICES.get(payload.get("id"))
    if invoice is None:
        raise NotFound("invoice")
    if invoice["status"] == "paid":
        raise Invalid("a paid invoice cannot be voided")
    invoice["status"] = "void"
    invoice["voided"] = now().isoformat()
    invoice["reason"] = payload.get("reason", "")
    return invoice


def list_invoices(request):
    """List invoices, newest first, filtered by status or customer."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    status = payload.get("status")
    customer = payload.get("customer")
    found = list(_INVOICES.values())
    if status:
        found = [i for i in found if i["status"] == status]
    if customer:
        found = [i for i in found if i["customer"] == customer]
    found.sort(key=lambda i: i["created"], reverse=True)
    number = int(request.args.get("page", 1))
    return {"items": page(found, number), "total": len(found)}


def create_customer(request):
    """Create a customer from a name and an optional email address."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    name = (payload.get("name") or "").strip()
    if not name:
        raise Invalid("a customer needs a name")
    email = (payload.get("email") or "").strip().lower()
    if email and "@" not in email:
        raise Invalid(f"not an email address: {email!r}")
    customer = {
        "id": new_id("cus"),
        "name": name,
        "email": email,
        "created": now().isoformat(),
    }
    _CUSTOMERS[customer["id"]] = customer
    return customer


def update_customer(request):
    """Change the name or email address of a customer."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    customer = _CUSTOMERS.get(payload.get("id"))
    if customer is None:
        raise NotFound("customer")
    if "name" in payload:
        name = payload["name"].strip()
        if not name:
            raise Invalid("a customer needs a name")
        customer["name"] = name
    if "email" in payload:
        customer["email"] = payload["email"].strip().lower()
    return customer


def delete_customer(request):
    """Delete a customer who has no open invoices."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    customer = _CUSTOMERS.get(payload.get("id"))
    if customer is None:
        raise NotFound("customer")
    open_invoices = [i for i in _INVOICES.values()
                     if i["customer"] == customer["id"] and i["status"] in ("draft", "sent")]
    if open_invoices:
        raise Invalid("this customer has open invoices")
    del _CUSTOMERS[customer["id"]]
    return {"deleted": customer["id"]}


def record_payment(request):
    """Record the full payment of a sent invoice."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    invoice = _INVOICES.get(payload.get("invoice"))
    if invoice is None:
        raise NotFound("invoice")
    if invoice["status"] != "sent":
        raise Invalid("only sent invoices can be paid")
    amount = parse_amount(payload.get("amount"))
    if amount != invoice["gross"]:
        raise Invalid(f"expected {format_currency(invoice['gross'])}, got {format_currency(amount)}")
    payment = {
        "id": new_id("pay"),
        "invoice": invoice["id"],
        "amount": amount,
        "method": payload.get("method", "transfer"),
        "received": now().isoformat(),
    }
    _PAYMENTS[payment["id"]] = payment
    invoice["status"] = "paid"
    invoice["paid"] = payment["received"]
    return payment


def refund_payment(request):
    """Refund a payment and reopen its invoice."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    payment = _PAYMENTS.get(payload.get("id"))
    if payment is None:
        raise NotFound("payment")
    if payment.get("refunded"):
        raise Invalid("this payment was already refunded")
    payment["refunded"] = now().isoformat()
    invoice = _INVOICES[payment["invoice"]]
    invoice["status"] = "sent"
    log.warning("refunded payment %s on invoice %s", payment["id"], invoice["id"])
    return payment


def list_payments(request):
    """List payments, newest first, optionally for one invoice."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    invoice = payload.get("invoice")
    found = list(_PAYMENTS.values())
    if invoice:
        found = [p for p in found if p["invoice"] == invoice]
    found.sort(key=lambda p: p["received"], reverse=True)
    number = int(request.args.get("page", 1))
    return {"items": page(found, number), "total": len(found)}


def revenue_report(request):
    """Sum the payments received between two dates."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    start = datetime.date.fromisoformat(payload["from"])
    end = datetime.date.fromisoformat(payload["to"])
    if end < start:
        raise Invalid("the end date is before the start date")
    total = decimal.Decimal(0)
    count = 0
    for payment in _PAYMENTS.values():
        if payment.get("refunded"):
            continue
        day = datetime.datetime.fromisoformat(payment["received"]).date()
        if start <= day <= end:
            total += payment["amount"]
            count += 1
    return {
        "from": start.isoformat(),
        "to": end.isoformat(),
        "payments": count,
        "revenue": format_currency(total),
    }


def overdue_report(request):
    """List sent invoices past their due date, longest overdue first."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    today = now().date()
    overdue = []
    for invoice in _INVOICES.values():
        if invoice["status"] != "sent" or "due" not in invoice:
            continue
        due = datetime.date.fromisoformat(invoice["due"])
        if due < today:
            overdue.append({
                "id": invoice["id"],
                "customer": invoice["customer"],
                "days": (today - due).days,
                "amount": format_currency(invoice["gross"]),
            })
    overdue.sort(key=lambda row: row["days"], reverse=True)
    return {"items": overdue, "total": len(overdue)}


def customer_statement(request):
    """A statement of invoices and payments for one customer."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    customer = _CUSTOMERS.get(payload.get("customer"))
    if customer is None:
        raise NotFound("customer")
    rows = []
    balance = decimal.Decimal(0)
    for invoice in sorted(_INVOICES.values(), key=lambda i: i["created"]):
        if invoice["customer"] != customer["id"] or invoice["status"] in ("draft", "void"):
            continue
        balance += invoice["gross"]
        rows.append({"date": invoice["created"][:10], "text": f"Invoice {invoice['id']}",
                     "amount": format_currency(invoice["gross"])})
        for payment in _PAYMENTS.values():
            if payment["invoice"] == invoice["id"] and not payment.get("refunded"):
                balance -= payment["amount"]
                rows.append({"date": payment["received"][:10], "text": "Payment",
                             "amount": format_currency(-payment["amount"])})
    return {"customer": customer["name"], "rows": rows, "balance": format_currency(balance)}


def search_customers(request):
    """Find customers by part of their name or email address."""
    if not request.user:
        raise PermissionError("login required")
    payload = request.json()
    query = (payload.get("query") or "").strip().lower()
    if len(query) < 2:
        raise Invalid("search for at least two characters")
    matches = []
    for customer in _CUSTOMERS.values():
        name = customer["name"].lower()
        email = customer.get("email", "")
        if query in name or query in email:
            invoices = [i for i in _INVOICES.values() if i["customer"] == customer["id"]]
            unpaid = [i for i in invoices if i["status"] == "sent"]
            matches.append({
                "id": customer["id"],
                "name": customer["name"],
                "email": email,
                "invoices": len(invoices),
                "unpaid": len(unpaid),
                "owed": format_currency(sum((i["gross"] for i in unpaid), decimal.Decimal(0))),
            })
    matches.sort(key=lambda row: (-row["unpaid"], row["name"]))
    number = int(request.args.get("page", 1))
    return {"items": page(matches, number), "total": len(matches)}


ROUTES = {
    ("POST", "/invoices"): create_invoice,
    ("PATCH", "/invoices"): update_invoice,
    ("POST", "/invoices/send"): send_invoice,
    ("POST", "/invoices/void"): void_invoice,
    ("GET", "/invoices"): list_invoices,
    ("POST", "/customers"): create_customer,
    ("PATCH", "/customers"): update_customer,
    ("DELETE", "/customers"): delete_customer,
    ("POST", "/payments"): record_payment,
    ("POST", "/payments/refund"): refund_payment,
    ("GET", "/payments"): list_payments,
    ("GET", "/reports/revenue"): revenue_report,
    ("GET", "/reports/overdue"): overdue_report,
    ("GET", "/reports/statement"): customer_statement,
    ("GET", "/customers/search"): search_customers,
}


def dispatch(method, path, request):
    handler = ROUTES.get((method, path))
    if handler is None:
        return {"error": "not found"}, 404
    try:
        return handler(request), 200
    except PermissionError as error:
        return {"error": str(error)}, 401
    except NotFound as error:
        return {"error": f"no such {error}"}, 404
    except Invalid as error:
        return {"error": str(error)}, 400
