invoices = [
    {"id": "INV-101", "total": 12000, "paid": 4000, "days_overdue": 8},
    {"id": "INV-102", "total": 8000, "paid": 8000, "days_overdue": 0},
    {"id": "INV-103", "total": 9000, "paid": 0, "days_overdue": 0},
    {"id": "INV-104", "total": 15000, "paid": 5000, "days_overdue": 0},
    {"id": "INV-105", "total": 7000, "paid": 9000, "days_overdue": 0},
    {"id": "INV-106", "total": 10000, "paid": 0, "days_overdue": 15}
]

status_counts = {
    "PAID": 0,
    "UNPAID": 0,
    "PARTIALLY_PAID": 0,
    "OVERDUE": 0,
    "OVERPAID": 0
}

valid_count = 0
invalid_count = 0

total_invoiced = 0
total_received = 0
total_outstanding = 0
total_overpayment = 0

overdue_ids = []

if len(invoices) == 0:
    print("No invoices available.")

for invoice in invoices:

    if ("id" not in invoice or "total" not in invoice
            or "paid" not in invoice or "days_overdue" not in invoice):
        print("Invalid invoice")
        invalid_count += 1
        continue

    invoice_id = invoice["id"]
    total = invoice["total"]
    paid = invoice["paid"]
    days = invoice["days_overdue"]

   
    if (invoice_id == "" or not isinstance(invoice_id, str)
            or type(total) != int or type(paid) != int
            or type(days) != int or total <= 0
            or paid < 0 or days < 0):
        print("Invalid invoice:", invoice)
        invalid_count += 1
        continue

    valid_count += 1

    outstanding = total - paid
    if outstanding < 0:
        outstanding = 0

    overpayment = paid - total
    if overpayment < 0:
        overpayment = 0


    if paid > total:
        status = "OVERPAID"
    elif paid == total:
        status = "PAID"
    elif days > 0:
        status = "OVERDUE"
    elif paid > 0:
        status = "PARTIALLY_PAID"
    else:
        status = "UNPAID"

    status_counts[status] += 1

    total_invoiced += total
    total_received += paid
    total_outstanding += outstanding
    total_overpayment += overpayment

    if status == "OVERDUE":
        overdue_ids.append(invoice_id)

    print(invoice_id, "-", status, "- Outstanding:", outstanding, "MKD")


print("\n--- PORTFOLIO SUMMARY ---")
print("Valid invoices:", valid_count)
print("Invalid invoices:", invalid_count)

print("PAID:", status_counts["PAID"])
print("UNPAID:", status_counts["UNPAID"])
print("PARTIALLY_PAID:", status_counts["PARTIALLY_PAID"])
print("OVERDUE:", status_counts["OVERDUE"])
print("OVERPAID:", status_counts["OVERPAID"])

print("Total invoiced:", total_invoiced, "MKD")
print("Total received:", total_received, "MKD")
print("Total outstanding:", total_outstanding, "MKD")
print("Total overpayment:", total_overpayment, "MKD")

print("Overdue invoice IDs:", overdue_ids)
print("Invoiced minus received:", total_invoiced - total_received, "MKD")
print("Outstanding and overpayment are calculated separately.")
