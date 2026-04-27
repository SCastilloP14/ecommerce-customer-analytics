"""
Generate synthetic e-commerce data modeled after the Brazilian E-Commerce dataset.

Run from project root:
    python data/generate_data.py

Outputs CSV files to data/raw/:
    customers.csv, orders.csv, order_items.csv, products.csv, sellers.csv
"""
import pandas as pd
import numpy as np
from pathlib import Path
import uuid
from datetime import datetime, timedelta

np.random.seed(42)

OUTPUT_DIR = Path(__file__).parent / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Config ────────────────────────────────────────────────────────────────────
N_CUSTOMERS = 5_000
N_PRODUCTS   = 80
N_SELLERS    = 150
START_DATE   = datetime(2021, 1, 1)
END_DATE     = datetime(2023, 12, 31)
TOTAL_DAYS   = (END_DATE - START_DATE).days

# ── Brazilian state weights (population/e-commerce activity proxy) ─────────────
STATE_WEIGHTS = {
    "SP": 0.30, "RJ": 0.12, "MG": 0.10, "RS": 0.07, "PR": 0.07,
    "SC": 0.05, "BA": 0.05, "GO": 0.03, "ES": 0.03, "CE": 0.03,
    "PE": 0.03, "DF": 0.02, "MT": 0.02, "MS": 0.02, "AM": 0.01,
    "PA": 0.01, "RN": 0.01, "PB": 0.005,"MA": 0.005,"AL": 0.005,
    "SE": 0.005,"PI": 0.005,"RO": 0.003,"TO": 0.003,"AC": 0.002,
    "AP": 0.002,"RR": 0.001,
}

CITIES = {
    "SP": ["São Paulo","Campinas","Guarulhos","Santo André","Ribeirão Preto","Osasco"],
    "RJ": ["Rio de Janeiro","Niterói","Nova Iguaçu","Duque de Caxias","São Gonçalo"],
    "MG": ["Belo Horizonte","Uberlândia","Contagem","Juiz de Fora","Montes Claros"],
    "RS": ["Porto Alegre","Caxias do Sul","Pelotas","Santa Maria","Gravataí"],
    "PR": ["Curitiba","Londrina","Maringá","Foz do Iguaçu","Cascavel"],
    "SC": ["Florianópolis","Joinville","Blumenau","São José","Chapecó"],
    "BA": ["Salvador","Feira de Santana","Vitória da Conquista","Camaçari","Itabuna"],
    "GO": ["Goiânia","Aparecida de Goiânia","Anápolis","Rio Verde"],
    "ES": ["Vitória","Vila Velha","Serra","Cariacica"],
    "CE": ["Fortaleza","Caucaia","Juazeiro do Norte","Maracanaú"],
    "PE": ["Recife","Caruaru","Olinda","Jaboatão dos Guararapes"],
    "DF": ["Brasília","Taguatinga","Ceilândia","Planaltina"],
    "MT": ["Cuiabá","Várzea Grande","Rondonópolis"],
    "MS": ["Campo Grande","Dourados","Três Lagoas"],
    "AM": ["Manaus","Parintins","Itacoatiara"],
    "PA": ["Belém","Ananindeua","Santarém"],
    "RN": ["Natal","Mossoró","Parnamirim"],
    "PB": ["João Pessoa","Campina Grande"],
    "MA": ["São Luís","Imperatriz"],
    "AL": ["Maceió","Arapiraca"],
    "SE": ["Aracaju","Nossa Senhora do Socorro"],
    "PI": ["Teresina","Parnaíba"],
    "RO": ["Porto Velho","Ji-Paraná"],
    "TO": ["Palmas","Araguaína"],
    "AC": ["Rio Branco","Cruzeiro do Sul"],
    "AP": ["Macapá","Santana"],
    "RR": ["Boa Vista"],
}

# ── Product categories (price_low, price_high, weight_g, demand_share) ────────
CATEGORIES = {
    "electronics":              (80,   2000, 500,  0.14),
    "computers_accessories":    (30,   800,  300,  0.12),
    "health_beauty":            (15,   200,  200,  0.14),
    "sports_leisure":           (20,   600,  800,  0.10),
    "furniture_decor":          (50,   1500, 5000, 0.07),
    "housewares":               (10,   300,  600,  0.08),
    "toys":                     (10,   300,  400,  0.07),
    "fashion_bags_accessories": (20,   500,  300,  0.07),
    "telephony":                (50,   1200, 200,  0.06),
    "auto":                     (15,   500,  1000, 0.04),
    "books_general_interest":   (5,    80,   300,  0.05),
    "pet_shop":                 (10,   250,  800,  0.03),
    "watches_gifts":            (20,   800,  150,  0.02),
    "food_drink":               (5,    150,  800,  0.03),
    "garden_tools":             (10,   400,  1200, 0.02),
}

SEASONAL = {1:0.70, 2:0.75, 3:0.80, 4:0.85, 5:0.85, 6:0.80,
            7:0.85, 8:0.90, 9:0.95, 10:1.0, 11:1.5,  12:1.8}

ORDER_STATUSES   = ["delivered"] * 88 + ["shipped"] * 5 + ["processing"] * 4 + ["canceled"] * 3
DELIVERY_LAG_MIN = 3
DELIVERY_LAG_MAX = 21


def gen_id() -> str:
    return uuid.uuid4().hex


def weighted_date(n: int) -> list[datetime]:
    """Sample n dates weighted by seasonal demand."""
    months = np.random.choice(range(1, 13), size=n,
                              p=np.array([SEASONAL[m] for m in range(1, 13)]) /
                                sum(SEASONAL.values()))
    dates = []
    for m in months:
        year = np.random.choice([2021, 2022, 2023])
        days_in_month = (datetime(year, m % 12 + 1, 1) - timedelta(days=1)).day if m < 12 \
                        else 31
        day = np.random.randint(1, days_in_month + 1)
        try:
            dates.append(datetime(year, m, day))
        except ValueError:
            dates.append(datetime(year, m, 28))
    return dates


# ── 1. Customers ──────────────────────────────────────────────────────────────
print("Generating customers...")
states  = list(STATE_WEIGHTS.keys())
weights = np.array(list(STATE_WEIGHTS.values()))
weights /= weights.sum()

cust_states = np.random.choice(states, size=N_CUSTOMERS, p=weights)
cust_cities = [np.random.choice(CITIES[s]) for s in cust_states]
cust_ids    = [gen_id() for _ in range(N_CUSTOMERS)]

customers_df = pd.DataFrame({
    "customer_id":    cust_ids,
    "customer_city":  cust_cities,
    "customer_state": cust_states,
})
customers_df.to_csv(OUTPUT_DIR / "customers.csv", index=False)
print(f"  {len(customers_df):,} customers saved")


# ── 2. Products ───────────────────────────────────────────────────────────────
print("Generating products...")
cat_names   = list(CATEGORIES.keys())
cat_shares  = np.array([v[3] for v in CATEGORIES.values()])
cat_shares /= cat_shares.sum()
prod_cats   = np.random.choice(cat_names, size=N_PRODUCTS, p=cat_shares)

products_list = []
for cat in prod_cats:
    lo, hi, wt, _ = CATEGORIES[cat]
    products_list.append({
        "product_id":            gen_id(),
        "product_category_name": cat,
        "product_weight_g":      wt + np.random.randint(-wt // 4, wt // 4 + 1),
    })

products_df = pd.DataFrame(products_list)
products_df.to_csv(OUTPUT_DIR / "products.csv", index=False)
print(f"  {len(products_df):,} products saved")


# ── 3. Sellers ────────────────────────────────────────────────────────────────
print("Generating sellers...")
sel_states = np.random.choice(states, size=N_SELLERS, p=weights)
sellers_df = pd.DataFrame({
    "seller_id":    [gen_id() for _ in range(N_SELLERS)],
    "seller_city":  [np.random.choice(CITIES[s]) for s in sel_states],
    "seller_state": sel_states,
})
sellers_df.to_csv(OUTPUT_DIR / "sellers.csv", index=False)
print(f"  {len(sellers_df):,} sellers saved")


# ── 4. Orders & Order Items ───────────────────────────────────────────────────
print("Generating orders and order items...")

# Number of orders per customer: power-law (most buy once, few buy many)
alpha = 1.8
raw_counts = np.random.zipf(alpha, size=N_CUSTOMERS)
order_counts = np.clip(raw_counts, 1, 15)

# Boost high-value (top-20%) customers to mimic Pareto effect
top_20 = int(N_CUSTOMERS * 0.20)
top_idx = np.argsort(order_counts)[-top_20:]
order_counts[top_idx] = np.clip(order_counts[top_idx] * 2, 1, 20)

cat_demand = np.array([CATEGORIES[c][3] for c in products_df["product_category_name"]])
cat_demand /= cat_demand.sum()

orders_rows      = []
order_items_rows = []

for cust_idx, (cid, n_orders) in enumerate(zip(cust_ids, order_counts)):
    purchase_dates = sorted(weighted_date(n_orders))

    for purchase_dt in purchase_dates:
        oid     = gen_id()
        status  = np.random.choice(ORDER_STATUSES)
        lag     = np.random.randint(DELIVERY_LAG_MIN, DELIVERY_LAG_MAX + 1)
        est_lag = lag + np.random.randint(0, 5)

        delivered = (purchase_dt + timedelta(days=lag)).strftime("%Y-%m-%d %H:%M:%S") \
                    if status == "delivered" else None
        estimated = (purchase_dt + timedelta(days=est_lag)).strftime("%Y-%m-%d %H:%M:%S")

        orders_rows.append({
            "order_id":                     oid,
            "customer_id":                  cid,
            "order_status":                 status,
            "order_purchase_timestamp":     purchase_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "order_delivered_date":         delivered,
            "order_estimated_delivery_date": estimated,
        })

        # 1-4 items per order
        n_items  = np.random.choice([1, 1, 1, 2, 2, 3, 4], p=[0.45, 0.20, 0.15, 0.10, 0.05, 0.03, 0.02])
        sel_prods = products_df.sample(n=min(n_items, len(products_df)),
                                       weights=cat_demand, replace=False)

        for item_idx, (_, prod_row) in enumerate(sel_prods.iterrows(), start=1):
            cat = prod_row["product_category_name"]
            lo, hi, _, _ = CATEGORIES[cat]
            price  = round(np.random.uniform(lo, hi), 2)
            freight = round(price * np.random.uniform(0.05, 0.20), 2)

            order_items_rows.append({
                "order_id":      oid,
                "order_item_id": item_idx,
                "product_id":    prod_row["product_id"],
                "seller_id":     sellers_df["seller_id"].iloc[np.random.randint(N_SELLERS)],
                "price":         price,
                "freight_value": freight,
            })

orders_df      = pd.DataFrame(orders_rows)
order_items_df = pd.DataFrame(order_items_rows)

orders_df.to_csv(OUTPUT_DIR      / "orders.csv",      index=False)
order_items_df.to_csv(OUTPUT_DIR / "order_items.csv", index=False)

print(f"  {len(orders_df):,} orders saved")
print(f"  {len(order_items_df):,} order items saved")

# ── Summary ───────────────────────────────────────────────────────────────────
delivered = orders_df[orders_df["order_status"] == "delivered"]
revenue   = order_items_df[order_items_df["order_id"].isin(delivered["order_id"])]["price"].sum()

print("\n" + "=" * 50)
print("DATA GENERATION COMPLETE")
print("=" * 50)
print(f"  Customers:    {len(customers_df):>7,}")
print(f"  Products:     {len(products_df):>7,}")
print(f"  Sellers:      {len(sellers_df):>7,}")
print(f"  Orders:       {len(orders_df):>7,}")
print(f"  Order Items:  {len(order_items_df):>7,}")
print(f"  Delivered:    {len(delivered):>7,}  ({len(delivered)/len(orders_df)*100:.1f}%)")
print(f"  Total Revenue: R$ {revenue:>10,.2f}")
print(f"\nFiles written to: {OUTPUT_DIR.resolve()}")
