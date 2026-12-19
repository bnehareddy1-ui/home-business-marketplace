# Home Business Marketplace

A simple online marketplace where home-based sellers (home bakers, tailors, tiffin services, handicraft makers, pickle and masala makers, tutors) can list products and services, and nearby buyers can discover and order from them.

## Why this project

Millions of home businesses in India sell through WhatsApp groups and word of mouth. They have no easy way to show a catalogue, take orders, or build trust. This marketplace gives them one place to do all three, with no technical skills needed.

## Features

- Seller profiles: shop name, description, city, contact number
- Product listings: name, price, photo, category, stock
- Search and filters: by category, city, and price
- Orders: buyers place an order; sellers see it in their dashboard
- Order status: Pending, Confirmed, Delivered
- Ratings and reviews: build trust for new sellers
- WhatsApp contact button: chat with the seller directly
- Cash on delivery / UPI: payment note shown on each order

## Tech stack

| Part | Tool |
|------|------|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, Jinja templates |
| Images | Local `static/uploads/` folder |

## Project structure

```
home-business-marketplace/
├── app.py              # Flask app and routes
├── models.py           # Database tables
├── requirements.txt
├── templates/          # HTML pages
├── static/
│   ├── css/
│   └── uploads/        # Product images
└── marketplace.db      # SQLite database (auto-created)
```

## Getting started

1. Clone the repository
   ```bash
   git clone https://github.com/<your-username>/home-business-marketplace.git
   cd home-business-marketplace
   ```
2. Create a virtual environment and install dependencies
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the app
   ```bash
   python app.py
   ```
4. Open `http://localhost:5000` in your browser

## Database overview

- users: id, name, phone, role (buyer or seller), city
- products: id, seller_id, name, price, category, image, stock
- orders: id, buyer_id, product_id, quantity, status, created_at
- reviews: id, product_id, buyer_id, rating, comment

## How it works

1. A seller signs up and creates a shop profile
2. The seller adds products with photos and prices
3. A buyer browses or searches and places an order
4. The seller confirms the order and delivers it
5. The buyer leaves a review

## Roadmap

-  Online payments (UPI / Razorpay)
-  Hindi, Telugu and other regional language support
-  Delivery area and pincode check
-  Seller sales reports
-  Mobile-friendly PWA

## Contributing

Pull requests are welcome. For big changes, open an issue first to discuss what you would like to change.

## License

MIT
