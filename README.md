
# 🍴 Restaurant Management System (Python)

A simple **Restaurant Billing & Management System** built in **Python**.  
This project allows placing food orders, saving them to a JSON file, and generating **daily sales reports**.  

✅ Beginner-friendly project  
✅ Uses `*args` and `**kwargs` for flexibility  
✅ Saves data in `orders.jsonl`  
✅ Interactive CLI for order placement & reports  

---

## 🚀 Features
- 📋 **Menu Management** – Predefined menu with prices  
- 🛒 **Place Orders** – Enter multiple items with special instructions  
- 💰 **Billing** – Calculates subtotal, tax, discount, and final bill  
- 📝 **Order Storage** – Saves orders in `orders.jsonl`  
- 📊 **Sales Report** – Generate daily revenue & top-selling items  
- 🖥️ **Interactive CLI** – User-friendly text interface  

---

## 📌 Example Usage

### ▶️ Place an Order
```bash
Welcome to the Restaurant Management System

Choose an option:
1) Place Order
2) Daily Sales Report
3) Show Menu
4) Exit

Enter choice (1-4): 1

--- MENU ---
Dosa - ₹50.00
Pizza - ₹150.00
Burger - ₹100.00
------------
Customer name: Spoorthi
Enter items: Dosa, Pizza
Tax percent (default 5): 5
Discount percent (default 0): 10
Specials: spicy=True,no_onion=True
📝 Order Summary
----------------------------------------
Customer: Spoorthi
Date/Time: 2025-09-04T10:30:45
----------------------------------------
Dosa - ₹50.00
Pizza - ₹150.00
----------------------------------------
Subtotal: ₹200.00
Tax (5%): +₹10.00
Discount (10%): -₹20.00
💰 Final Bill: ₹190.00
----------------------------------------
Special Instructions:
- spicy: True
- no_onion: True
----------------------------------------
✅ Order saved to orders.jsonl
📊 Sales Report for 2025-09-04
----------------------------------------
Total Orders: 3
Total Revenue: ₹570.00
Top items sold:
- Dosa: 2
- Pizza: 2
- Burger: 1
----------------------------------------

