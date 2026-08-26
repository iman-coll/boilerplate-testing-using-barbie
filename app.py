import streamlit as st
from dataclasses import dataclass
from datetime import datetime
from collections import deque

st.set_page_config(page_title="Barbie Shop API Lab", page_icon="🎀", layout="wide")

# -----------------------------
# Reusable boilerplate models
# -----------------------------
@dataclass
class Product:
    id: int
    name: str
    shop: str
    category: str
    price: float
    stock: int
    image: str

PRODUCTS = [
    Product(1, "Barbie Dreamhouse Doll", "Pink Doll Shop", "Doll", 39.99, 8, "https://images.unsplash.com/photo-1596461404969-9ae70f2830c1?w=700"),
    Product(2, "Barbie Fashionista", "Toy World", "Fashion", 24.99, 15, "https://images.unsplash.com/photo-1607453998774-d533f65dac99?w=700"),
    Product(3, "Barbie Princess Set", "Doll Palace", "Princess", 49.99, 5, "https://images.unsplash.com/photo-1618842676088-c4d48a6a7c9d?w=700"),
    Product(4, "Barbie Career Doctor", "Pink Doll Shop", "Career", 29.99, 11, "https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=700"),
]

# -----------------------------
# Middleware layer
# -----------------------------
class RequestLogger:
    def __init__(self):
        self.logs = deque(maxlen=20)

    def process(self, method: str, path: str):
        request_id = f"REQ-{len(self.logs) + 1:03d}"
        self.logs.appendleft({
            "id": request_id,
            "method": method,
            "path": path,
            "time": datetime.now().strftime("%H:%M:%S"),
        })
        return request_id

class RateLimiter:
    def __init__(self, limit: int = 5):
        self.limit = limit
        self.calls = 0

    def allow(self):
        if self.calls >= self.limit:
            return False
        self.calls += 1
        return True

if "logger" not in st.session_state:
    st.session_state.logger = RequestLogger()
if "limiter" not in st.session_state:
    st.session_state.limiter = RateLimiter(5)

# -----------------------------
# API-like route handlers
# -----------------------------
def get_products(shop=None, category=None, max_price=None):
    products = PRODUCTS
    if shop:
        products = [p for p in products if p.shop == shop]
    if category:
        products = [p for p in products if p.category == category]
    if max_price is not None:
        products = [p for p in products if p.price <= max_price]
    return products


def validate_product(product_id):
    if not isinstance(product_id, int):
        raise ValueError("Product ID must be a whole number.")
    product = next((p for p in PRODUCTS if p.id == product_id), None)
    if product is None:
        raise ValueError("Product was not found.")
    return product

# -----------------------------
# Streamlit UI
# -----------------------------
st.title("🎀 Barbie Shop API Lab")
st.caption("A beginner-friendly demo of reusable boilerplate + middleware + API-style routes.")

st.info("Think of this app as a tiny shopping API: the boilerplate gives us the reusable structure, while middleware checks/logs each request before it reaches the route.")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Products", len(PRODUCTS))
with col2:
    st.metric("Shops", len(set(p.shop for p in PRODUCTS)))
with col3:
    st.metric("Requests left", max(0, st.session_state.limiter.limit - st.session_state.limiter.calls))

st.divider()

st.subheader("🛍️ Product Route")
shop = st.selectbox("Shop", ["All"] + sorted(set(p.shop for p in PRODUCTS)))
category = st.selectbox("Category", ["All"] + sorted(set(p.category for p in PRODUCTS)))
max_price = st.slider("Maximum price ($)", 10, 60, 60)

if st.button("GET /products", type="primary"):
    request_id = st.session_state.logger.process("GET", "/products")
    if not st.session_state.limiter.allow():
        st.error("429 Rate limit reached. Reset the demo and try again.")
    else:
        results = get_products(
            None if shop == "All" else shop,
            None if category == "All" else category,
            max_price,
        )
        st.success(f"200 OK — {request_id} — {len(results)} product(s) found")
        cols = st.columns(4)
        for i, product in enumerate(results):
            with cols[i % 4]:
                st.image(product.image, use_container_width=True)
                st.markdown(f"**{product.name}**")
                st.caption(f"{product.shop} • {product.category}")
                st.write(f"${product.price:.2f} • {product.stock} in stock")

st.divider()

st.subheader("🔎 Try Validation")
product_id_text = st.text_input("Product ID", "1")
if st.button("GET /products/{id}"):
    st.session_state.logger.process("GET", "/products/{id}")
    try:
        product_id = int(product_id_text)
        product = validate_product(product_id)
        st.success(f"200 OK — {product.name}")
    except ValueError as exc:
        st.error(f"400 Bad Request — {exc}")

st.divider()

st.subheader("🧪 Middleware Request Log")
if st.session_state.logger.logs:
    st.dataframe(list(st.session_state.logger.logs), use_container_width=True, hide_index=True)
else:
    st.write("No requests yet. Click a route button above.")

if st.button("Reset rate limit + logs"):
    st.session_state.logger = RequestLogger()
    st.session_state.limiter = RateLimiter(5)
    st.rerun()

st.divider()
st.subheader("📚 What this demonstrates")
st.markdown("""
- **Boilerplate:** reusable product model, route functions, validation, and project structure.
- **Middleware:** request logging and a simple rate limiter run before the route work.
- **Validation:** bad product IDs return a clear error instead of crashing the app.
- **API concepts:** `GET /products` and `GET /products/{id}` are simulated inside Streamlit.
- **Safe learning version:** product data is local demo data; no real shop scraping or purchasing is performed.
""")
