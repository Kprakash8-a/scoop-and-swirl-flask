import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "scoop-and-swirl-secret-key"

ADMIN_PIN = "1234"  # Change this to any 4-digit staff PIN you want

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORDERS_FILE = os.path.join(BASE_DIR, "orders.json")

FLAVORS = {
    "Belgian Chocolate": {
        "price": 90,
        "desc": "Rich dark cocoa & fudge swirl",
        "color": "#4e342e",
    },
    "Alphonso Mango": {
        "price": 100,
        "desc": "Sweet Ratnagiri mango pulp",
        "color": "#ffb300",
    },
    "Madagascar Vanilla": {
        "price": 80,
        "desc": "Creamy real vanilla bean",
        "color": "#ffe082",
    },
    "Roasted Almond": {
        "price": 110,
        "desc": "Caramelized crunchy almonds",
        "color": "#a1887f",
    },
    "Strawberry Swirl": {
        "price": 95,
        "desc": "Fresh Mahabaleshwar berry ripple",
        "color": "#f06292",
    },
}
PROMO_CODES = {
    "SWEET10": {"type": "percent", "value": 10, "min_order": 0},
    "SCOOP50": {"type": "flat", "value": 50, "min_order": 200},
}
TOPPINGS = {
    "Hot Fudge": 30,
    "Choco Chips": 25,
    "Caramel Drizzle": 25,
    "Roasted Nuts": 35,
}

def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_order(new_order):
    orders = load_orders()
    orders.insert(0, new_order)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders[:20], f, indent=2)

@app.route("/")
def home():
    recent_orders = load_orders()[:5]
    return render_template("index.html", flavors=FLAVORS, recent_orders=recent_orders)

@app.route("/explore", methods=["GET", "POST"])
def explore():
    cart = session.get("cart", [])
    completed_order = None
    promo_error = None

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add_item":
            flavor = request.form.get("flavor", "Belgian Chocolate")
            scoops = int(request.form.get("scoops", 1))
            holder = request.form.get("holder", "Waffle Cone")
            chosen_toppings = request.form.getlist("toppings")

            flavor_price = FLAVORS.get(flavor, {"price": 90})["price"]
            base_price = flavor_price * scoops
            cone_price = 20 if holder == "Waffle Cone" else 0
            toppings_price = sum(TOPPINGS.get(t, 0) for t in chosen_toppings)
            item_total = base_price + cone_price + toppings_price

            cart.append({
                "flavor": flavor,
                "scoops": scoops,
                "holder": holder,
                "toppings": chosen_toppings if chosen_toppings else ["None"],
                "item_total": item_total,
            })
            session["cart"] = cart
            return redirect(url_for("explore"))

        elif action == "remove_item":
            idx = int(request.form.get("index", -1))
            if 0 <= idx < len(cart):
                cart.pop(idx)
                session["cart"] = cart
            return redirect(url_for("explore"))

        elif action == "checkout" and cart:
            customer = request.form.get("customer", "Ice Cream Lover").strip() or "Ice Cream Lover"
            promo_code = request.form.get("promo_code", "").strip().upper()

            subtotal = sum(item["item_total"] for item in cart)
            total_scoops = sum(item["scoops"] for item in cart)

            discount = 0
            applied_promo = None
            if promo_code:
                promo = PROMO_CODES.get(promo_code)
                if not promo:
                    promo_error = f"Invalid promo code '{promo_code}'."
                elif subtotal < promo["min_order"]:
                    promo_error = f"'{promo_code}' requires a minimum order of ₹{promo['min_order']}."
                else:
                    if promo["type"] == "percent":
                        discount = round(subtotal * promo["value"] / 100)
                    else:
                        discount = promo["value"]
                    applied_promo = promo_code

            if not promo_error:
                total = max(subtotal - discount, 0)
                summary_items = [
                    f"{i['scoops']}x {i['flavor']} ({i['holder']})" for i in cart
                ]
                all_toppings = [
                    t for i in cart for t in i["toppings"] if t != "None"
                ]

                completed_order = {
                    "customer": customer,
                    "flavor": " + ".join(summary_items),
                    "scoops": total_scoops,
                    "holder": f"{len(cart)} item(s)",
                    "toppings": all_toppings if all_toppings else ["None"],
                    "subtotal": subtotal,
                    "discount": discount,
                    "promo_code": applied_promo,
                    "total": total,
                    "time": datetime.now().strftime("%d %b, %I:%M %p"),
                }
                save_order(completed_order)
                session["cart"] = []
                cart = []

    cart_subtotal = sum(item["item_total"] for item in cart)
    return render_template(
        "explore.html",
        flavors=FLAVORS,
        toppings=TOPPINGS,
        cart=cart,
        cart_subtotal=cart_subtotal,
        order=completed_order,
        promo_error=promo_error,
    )

@app.route("/contact", methods=["GET", "POST"])
def contact():
    sent = False
    sender_name = ""
    if request.method == "POST":
        sender_name = request.form.get("name", "Friend").strip() or "Friend"
        sent = True
    return render_template("contact.html", sent=sent, sender_name=sender_name)

@app.route("/orders", methods=["GET", "POST"])
def admin_orders():
    error = None
    if request.method == "POST":
        action = request.form.get("action")

        if action == "login":
            entered_pin = request.form.get("pin", "").strip()
            if entered_pin == ADMIN_PIN:
                session["is_admin"] = True
                return redirect(url_for("admin_orders"))
            else:
                error = "Incorrect Staff PIN. Please try again."

        elif action == "logout":
            session.pop("is_admin", None)
            return redirect(url_for("admin_orders"))

        elif session.get("is_admin"):
            if action == "clear_all":
                with open(ORDERS_FILE, "w", encoding="utf-8") as f:
                    json.dump([], f)
            elif action == "delete_one":
                idx = int(request.form.get("index", -1))
                orders = load_orders()
                if 0 <= idx < len(orders):
                    orders.pop(idx)
                    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
                        json.dump(orders, f, indent=2)
            return redirect(url_for("admin_orders"))

    is_admin = session.get("is_admin", False)
    orders = load_orders() if is_admin else []
    total_revenue = sum(item.get("total", 0) for item in orders)
    total_scoops = sum(item.get("scoops", 0) for item in orders)

    return render_template(
        "orders.html",
        is_admin=is_admin,
        error=error,
        orders=orders,
        total_revenue=total_revenue,
        total_scoops=total_scoops,
    )

if __name__ == "__main__":
    app.run(debug=True)