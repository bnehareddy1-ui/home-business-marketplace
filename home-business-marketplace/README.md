# Home Business Marketplace

A simple marketplace where women entrepreneurs in India can sell home-made products, with an AI assistant that writes product descriptions for them.

## Problem
Many women run small businesses from home (food, clothing, handicrafts) but find it hard to get online. Setting up a store and writing good listings takes time and skill they may not have.

## Features
- Sellers and buyers can sign up and log in
- Sellers add products and see orders they receive
- Buyers browse, search and place orders
- **AI description generator** (Claude API): type a product name and a few details, get a friendly listing

## Tech stack
Python, Flask, SQLite, Jinja2 templates, HTML/CSS, Anthropic Claude API

## Installation
```bash
git clone <your-repo-url>
cd home-business-marketplace
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your `SECRET_KEY` and `ANTHROPIC_API_KEY`.

```bash
python app.py
```
Open http://127.0.0.1:5000

## Project structure
```
home-business-marketplace/
├── app.py            # Flask app and routes
├── database/         # schema.sql (SQLite DB is created on first run)
├── templates/        # HTML pages
├── static/           # CSS
├── docs/             # problem statement, diagrams
└── screenshots/
```

## Screenshots
_Add screenshots here after running the app._

## Roadmap
- [ ] Product photo upload
- [ ] Online payments (UPI)
- [ ] Order status updates by sellers
- [ ] Sales prediction and marketing suggestions
- [ ] Regional language support

## License
MIT
