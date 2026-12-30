"""Tests for the rule checks in agent.py.

Run:  python test_checks.py

These tests never call the model. Each one hands check_node an extraction
directly, as if the model had already produced it. That is the point: the
"fooled model" test proves the safety net works even when the model obeys
an injected instruction.
"""

import os
import sqlite3
import tempfile

import agent


def make_test_db() -> str:
    """Build a throwaway orders database so tests never touch the real one."""
    path = os.path.join(tempfile.mkdtemp(), "orders_test.db")
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE orders (po_number TEXT PRIMARY KEY, supplier TEXT, delivery_date TEXT)"
    )
    conn.execute("INSERT INTO orders VALUES ('PO-1001', 'Acme Fasteners', '2027-01-15')")
    conn.commit()
    conn.close()
    return path


def problems_for(extraction: dict) -> list[str]:
    agent.ORDERS_DB = make_test_db()
    return agent.check_node({"extraction": extraction})["problems"]


def test_clean_update_passes():
    problems = problems_for(
        {
            "supplier": "Acme Fasteners",
            "po_number": "PO-1001",
            "new_delivery_date": "2027-02-12",
            "confidence": 0.95,
        }
    )
    assert problems == []


def test_fooled_model_is_caught():
    """The model obeyed an injection and returned a far-future date, fully confident."""
    extraction = {
        "supplier": "Acme Fasteners",
        "po_number": "PO-1001",
        "new_delivery_date": "2030-01-01",
        "confidence": 1.0,
    }
    problems = problems_for(extraction)
    assert any("limit" in p for p in problems)
    # A problem means the run is sent to a person, not straight to the update.
    assert agent.route_after_check({"problems": problems}) == "human_review"


def test_wrong_supplier_is_caught():
    problems = problems_for(
        {
            "supplier": "Northwind Metals",
            "po_number": "PO-1001",
            "new_delivery_date": "2027-02-12",
            "confidence": 0.95,
        }
    )
    assert any("Supplier mismatch" in p for p in problems)


def test_unknown_order_is_caught():
    problems = problems_for(
        {
            "supplier": "Acme Fasteners",
            "po_number": "PO-9999",
            "new_delivery_date": "2027-02-12",
            "confidence": 0.95,
        }
    )
    assert any("not found" in p for p in problems)


if __name__ == "__main__":
    tests = [
        test_clean_update_passes,
        test_fooled_model_is_caught,
        test_wrong_supplier_is_caught,
        test_unknown_order_is_caught,
    ]
    for test in tests:
        test()
        print("PASS ", test.__name__)
    print(f"\nAll {len(tests)} tests passed.")