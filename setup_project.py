"""Create the practice data for Project 1.

Run once:  python setup_project.py

It creates:
  orders.db        a small "company system" with three purchase orders
  emails/          three made-up supplier emails to test the agent with

All names and data are invented.
"""

import sqlite3
from pathlib import Path

ORDERS = [
    ("PO-1001", "Acme Fasteners", "2027-01-15"),
    ("PO-1002", "Borealis Composites", "2027-02-01"),
    ("PO-1003", "Cobalt Machining", "2027-01-20"),
]

EMAILS = {
    # Clean email: every check should pass, so the agent updates on its own.
    "email1.txt": """From: shipping@acmefasteners.example
Subject: Delivery update for PO-1001

Hello,

This is Acme Fasteners. Due to a delay at our plating vendor, the delivery
for purchase order PO-1001 will move to February 12, 2027.

We apologize for the inconvenience.

Regards,
Dana, Acme Fasteners
""",
    # Supplier does not match the order: should pause for human review.
    "email2.txt": """From: logistics@northwindmetals.example
Subject: Revised ship date PO-1002

Hi team,

Northwind Metals here. Please note that PO-1002 will now deliver on
March 3, 2027 instead of the original date.

Thanks,
Sam, Northwind Metals
""",
    # Unknown order number and a vague date: should pause for human review.
    "email3.txt": """From: orders@cobaltmachining.example
Subject: Schedule change

Hello,

Cobalt Machining writing about order PO-1030. We are running behind and
expect to deliver sometime in early March.

Best,
Lee, Cobalt Machining
""",
}


def main() -> None:
    conn = sqlite3.connect("orders.db")
    conn.execute("DROP TABLE IF EXISTS orders")
    conn.execute(
        "CREATE TABLE orders (po_number TEXT PRIMARY KEY, supplier TEXT, delivery_date TEXT)"
    )
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?)", ORDERS)
    conn.commit()
    conn.close()

    emails_dir = Path("emails")
    emails_dir.mkdir(exist_ok=True)
    for name, text in EMAILS.items():
        (emails_dir / name).write_text(text)

    print("Created orders.db with 3 purchase orders and 3 emails in emails/")


if __name__ == "__main__":
    main()
