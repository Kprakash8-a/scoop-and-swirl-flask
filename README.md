# 🍨 Scoop & Swirl — Custom Ice Cream Shop Web App

A full-stack Python & Flask web application for a handcrafted ice cream shop, featuring an interactive multi-item sundae builder, promo code engine, persistent order storage, and a PIN-protected staff dashboard.

*🌐 Live Demo:* [https://pythonanywhere.com](https://pythonanywhere.com)

---

## ✨ Features

* *Flavor Menu (/):* Displays daily ice cream flavors with custom inline SVG illustrations, descriptions, pricing, and a live feed of recent customer orders.
* *Multi-Item Sundae Builder (/explore):* Session-based shopping cart allowing customers to customize scoops, waffle cones, and toppings, apply promo codes (SWEET10, SCOOP50), and place combined orders.
* *Persistent Order Storage (orders.json):* Automatically saves and loads customer orders with timestamps.
* *Store Location & QR Sharing (/contact):* Displays flagship store hours, address details, a customer inquiry form, and a scannable QR code for mobile sharing.
* *PIN-Protected Staff Dashboard (/orders):* Password-locked admin queue showing total orders, scoops sold, live revenue, and one-click order completion.

---

## 🛠️ Tech Stack

* *Backend:* Python 3, Flask (Sessions, Routing, Jinja2 Templating)
* *Frontend:* HTML5, CSS3, Inline SVG Graphics
* *Storage:* JSON file persistence (orders.json)
* *Hosting & Tools:* PythonAnywhere, Git & GitHub, qrcode

---

## 🚀 Run Locally

1. *Clone the repository:*
   bash
   git clone https://github.com
   cd scoop-and-swirl-flask
   

2. *Create a virtual environment and install dependencies:*
   bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   

3. *Start the Flask server:*
   bash
   python app.py
   
   Open http://127.0.0.1:5000 in your browser.