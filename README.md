# 🎀 Barbie Shop API Lab

A simple Streamlit learning app that demonstrates **boilerplate + middleware + API-style routes** using a Barbie shop theme.

## What to learn

- Reusable project structure (boilerplate)
- Request logging middleware
- Simple rate limiting
- Input validation
- GET-style API routes
- Error responses

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit deployment

Use `app.py` as the main file. Streamlit Cloud will install the dependency from `requirements.txt`.

## Demo routes

- `GET /products` — filter Barbie products
- `GET /products/{id}` — find one product and test validation

This is intentionally a fake/local API-style demonstration so the concepts are easy to understand. Product images are illustrative and the app does not scrape or purchase from real shops.
