import sqlite3
import pandas as pd

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE sales_data(
        product TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        quarter TEXT NOT NULL
    )
""")

sales_data = [
    ("Widget A", "Electronics", 29.99, 150, "2025-Q1"),
    ("Widget B", "Electronics", 49.99, 89, "2025-Q1"),
    ("Gadget X", "Accessories", 15.99, 300, "2025-Q1"),
    ("Widget A", "Electronics", 29.99, 200, "2025-Q2"),
    ("Gadget Y", "Accessories", 22.99, 175, "2025-Q2"),
    ("Widget C", "Electronics", 79.99, 50, "2025-Q2"),
    ("Gadget X", "Accessories", 15.99, 280, "2025-Q2"),
    ("Widget B", "Electronics", 49.99, 120, "2025-Q3"),
]
# columns: product, category, unit_price, quantity, quarter

cursor.executemany(
    "INSERT INTO sales_data VALUES (?, ?, ?, ?, ?)", sales_data
)

connection.commit()

df = pd.DataFrame(sales_data, columns=["product", "category", "unit_price", "quantity", "quarter"])

print("\nData loaded in both SQL and pandas!")

print("\n === Total revenue (price x quantity) per product ===")
# --- SQL ---
print("\n=== SQL Version ===")
cursor.execute("""
    SELECT product, SUM(unit_price * quantity)
    FROM sales_data
    GROUP BY product
""")

for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]:.2f}")

# --- pandas ---
print("\n=== Pandas version ===")
df['revenue'] = df['unit_price'] * df['quantity']
product_revenue = df.groupby('product')['revenue'].sum()

print(product_revenue)

print("\n=== Quarter With the Highest Total Quantity Sold ===")
print("\n=== SQL Version ===")

# --- SQL ---
cursor.execute("""
    SELECT quarter, SUM(quantity) AS total_quantity
    FROM sales_data
    GROUP BY quarter
    ORDER BY total_quantity DESC
    LIMIT 1
""")

for row in cursor.fetchall():
    print(f"Quarter: {row[0]}, Quantity: {row[1]}")

print("\n=== Pandas Version ===")
# --- Pandas ---
quarterly_sales = df.groupby('quarter')['quantity'].sum().nlargest(1)
print(quarterly_sales)

print("\n=== Average Unit Price per Category ===")
print("\n=== SQL Version ===")

# --- SQL ---
cursor.execute("""
    SELECT category, ROUND(AVG(unit_price), 1) AS average_price
    FROM sales_data
    GROUP BY category
""")

for row in cursor.fetchall():
    print(f"Category: {row[0]}, Average Unit Price: {row[1]}")

print("\n=== Pandas Version ===")

# --- pandas ---
avg_unit_price = df.groupby('category')['unit_price'].mean().round(1)
print(avg_unit_price)

print("\n=== Products With Total Quantity Over 200 Across All Quarters ===")
print("\n=== SQL Version ===")

# --- SQL ---
cursor.execute("""
    SELECT product, SUM(quantity) AS total_quantity
    FROM sales_data
    GROUP BY product
    HAVING total_quantity > 200
    ORDER BY total_quantity DESC
""")

for row in cursor.fetchall():
    print(f"Product: {row[0]}, Quantity: {row[1]}")

print("\n=== Pandas Version ===")
# --- pandas ---
products = df.groupby('product')['quantity'].sum()
top_products = products[products > 200].sort_values(ascending=False)

print(top_products)


print("\n\n=== BONUS ===")
print("Products With Total Quantity Over 200 Across All Quarters, as DataFrame")

query = """
    SELECT product, SUM(quantity) AS total_quantity
    FROM sales_data
    GROUP BY product
    HAVING total_quantity > 200
    ORDER BY total_quantity DESC
"""

result_df = pd.read_sql(query, connection)
print(result_df.to_string(index=False))

connection.close()
