#!/usr/bin/env python3
"""
Restaurant Management System (single file)
- Place orders using *args (items) and **kwargs (special instructions)
- Save orders as JSON lines in orders.jsonl
- Generate a daily sales report
"""

import datetime
import json
import os
from typing import List, Dict, Tuple, Any

# -----------------------
# MENU (human-friendly names)
# -----------------------
MENU = {
    "Dosa": 50.0,
    "Idli": 30.0,
    "Vada": 40.0,
    "Pizza": 150.0,
    "Burger": 100.0,
    "Pasta": 120.0,
    "Ice Cream": 80.0
}

ORDERS_FILE = "orders.jsonl"


# -----------------------
# Helpers
# -----------------------
def normalize_name(name: str) -> str:
    """Normalize item name for lookup (remove spaces, lowercase)."""
    return "".join(name.lower().split())


MENU_LOOKUP: Dict[str, Tuple[str, float]] = {
    normalize_name(k): (k, v) for k, v in MENU.items()
}


def format_currency(amount: float) -> str:
    return f"₹{amount:.2f}"


def parse_specials(raw: str) -> Dict[str, Any]:
    """
    Parse user input like "spicy=True,no_onion=True,notes=less salt" into dict.
    Values 'true'/'false' → bool, ints/floats converted where possible, otherwise string.
    """
    if not raw:
        return {}
    result: Dict[str, Any] = {}
    for part in raw.split(","):
        if not part.strip():
            continue
        if "=" in part:
            key, val = part.split("=", 1)
            key = key.strip()
            val = val.strip()
            if val.lower() in ("true", "false"):
                parsed = val.lower() == "true"
            else:
                # try int/float
                try:
                    if "." in val:
                        parsed = float(val)
                    else:
                        parsed = int(val)
                except Exception:
                    parsed = val
            result[key] = parsed
    return result


# -----------------------
# Billing & Order functions
# -----------------------
def calculate_bill(items: List[str], tax_percent: float = 5.0, discount_percent: float = 0.0) -> Tuple[float, float, float, List[Tuple[str, float, bool]]]:
    """
    Returns:
    - subtotal (sum of available item prices)
    - tax_amount
    - discount_amount (applied on subtotal)
    - item_details: list of (canonical_name, price_or_0, available_bool)
    """
    subtotal = 0.0
    item_details: List[Tuple[str, float, bool]] = []

    for raw in items:
        key = normalize_name(raw)
        if key in MENU_LOOKUP:
            name, price = MENU_LOOKUP[key]
            item_details.append((name, price, True))
            subtotal += price
        else:
            # not available
            item_details.append((raw.strip(), 0.0, False))

    tax_amount = subtotal * (tax_percent / 100.0)
    discount_amount = subtotal * (discount_percent / 100.0)
    final_total = subtotal + tax_amount - discount_amount

    # Ensure no negative totals
    if final_total < 0:
        final_total = 0.0

    return subtotal, tax_amount, discount_amount, final_total, item_details


def save_order(order: Dict[str, Any], filename: str = ORDERS_FILE) -> None:
    """Append order as a JSON line to file."""
    with open(filename, "a", encoding="utf-8") as f:
        f.write(json.dumps(order, ensure_ascii=False) + "\n")


def load_orders(filename: str = ORDERS_FILE) -> List[Dict[str, Any]]:
    """Load orders from JSONL file. Returns empty list if file missing."""
    if not os.path.exists(filename):
        return []
    orders: List[Dict[str, Any]] = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                orders.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return orders


def place_order(customer_name: str, *items: str, tax: float = 5.0, discount: float = 0.0, **specials: Any) -> Dict[str, Any]:
    """
    Place and save an order.
    Usage example:
      place_order("Spoorthi", "Dosa", "Pizza", tax=5, discount=10, spicy=True)
    """
    now = datetime.datetime.now()
    subtotal, tax_amount, discount_amount, total, item_details = calculate_bill(list(items), tax, discount)

    order = {
        "timestamp": now.isoformat(),
        "date": now.date().isoformat(),
        "customer": customer_name,
        "items": [
            {"name": name, "price": price, "available": available}
            for name, price, available in item_details
        ],
        "subtotal": round(subtotal, 2),
        "tax_percent": tax,
        "tax_amount": round(tax_amount, 2),
        "discount_percent": discount,
        "discount_amount": round(discount_amount, 2),
        "total": round(total, 2),
        "specials": specials
    }

    save_order(order)
    return order


def pretty_print_order(order: Dict[str, Any]) -> None:
    print("\n📝 Order Summary")
    print("-" * 40)
    print(f"Customer: {order.get('customer')}")
    print(f"Date/Time: {order.get('timestamp')}")
    print("-" * 40)
    for it in order.get("items", []):
        if it.get("available"):
            print(f"{it['name']} - {format_currency(it['price'])}")
        else:
            print(f"{it['name']} - ❌ Not available")
    print("-" * 40)
    print(f"Subtotal: {format_currency(order.get('subtotal', 0.0))}")
    print(f"Tax ({order.get('tax_percent', 0)}%): +{format_currency(order.get('tax_amount', 0.0))}")
    print(f"Discount ({order.get('discount_percent', 0)}%): -{format_currency(order.get('discount_amount', 0.0))}")
    print(f"💰 Final Bill: {format_currency(order.get('total', 0.0))}")
    print("-" * 40)
    if order.get("specials"):
        print("Special Instructions:")
        for k, v in order["specials"].items():
            print(f"- {k}: {v}")
    else:
        print("Special Instructions: None")
    print("-" * 40)
    print("✅ Order saved to", ORDERS_FILE)


# -----------------------
# Reporting
# -----------------------
def daily_sales_report(date_str: str = None) -> None:
    """
    Print daily sales report for given date (YYYY-MM-DD).
    If date_str is None, uses today's date.
    """
    if date_str is None:
        date_str = datetime.date.today().isoformat()

    orders = load_orders()
    total_revenue = 0.0
    count = 0
    items_sold: Dict[str, int] = {}

    for o in orders:
        if o.get("date") != date_str:
            continue
        count += 1
        total_revenue += float(o.get("total", 0.0))
        for it in o.get("items", []):
            if it.get("available"):
                items_sold[it["name"]] = items_sold.get(it["name"], 0) + 1

    print(f"\n📊 Sales Report for {date_str}")
    print("-" * 40)
    print(f"Total Orders: {count}")
    print(f"Total Revenue: {format_currency(total_revenue)}")
    print("Top items sold:")
    if items_sold:
        for name, qty in sorted(items_sold.items(), key=lambda x: -x[1])[:10]:
            print(f"- {name}: {qty}")
    else:
        print("No items sold.")
    print("-" * 40)


# -----------------------
# Simple interactive CLI
# -----------------------
def show_menu() -> None:
    print("\n--- MENU ---")
    for name, price in MENU.items():
        print(f"{name} - {format_currency(price)}")
    print("------------\n")


def main() -> None:
    print("Welcome to the Restaurant Management System")
    while True:
        print("\nChoose an option:")
        print("1) Place Order")
        print("2) Daily Sales Report")
        print("3) Show Menu")
        print("4) Exit")
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            show_menu()
            customer = input("Customer name (press Enter for 'Guest'): ").strip() or "Guest"
            items_raw = input("Enter items separated by commas (e.g., Dosa, Pizza): ").strip()
            if not items_raw:
                print("No items provided. Cancelled.")
                continue
            items = [i.strip() for i in items_raw.split(",") if i.strip()]
            tax_str = input("Tax percent (default 5): ").strip() or "5"
            discount_str = input("Discount percent (default 0): ").strip() or "0"
            specials_raw = input("Specials (key=value pairs separated by commas e.g., spicy=True,no_onion=True) or press Enter: ").strip()

            try:
                tax = float(tax_str)
            except Exception:
                print("Invalid tax input. Using 5%.")
                tax = 5.0
            try:
                discount = float(discount_str)
            except Exception:
                print("Invalid discount input. Using 0%.")
                discount = 0.0

            specials = parse_specials(specials_raw)
            order = place_order(customer, *items, tax=tax, discount=discount, **specials)
            pretty_print_order(order)

        elif choice == "2":
            date_input = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip() or None
            daily_sales_report(date_input)

        elif choice == "3":
            show_menu()

        elif choice == "4":
            print("Goodbye 👋")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()

