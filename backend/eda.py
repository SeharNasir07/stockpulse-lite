from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(__file__).parent.parent
OUT = BASE / "notebooks" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(BASE / "data" / "clean.csv", parse_dates=["InvoiceDate"])

def save(data, name, kind="bar"):
    plt.figure(figsize=(10, 5))
    data.plot(kind=kind)
    plt.title(name.replace("_", " ").title())
    plt.tight_layout()
    plt.savefig(OUT / f"{name}.png")
    plt.close()

month = df.groupby("Month")
orders = df.groupby("Invoice")["Revenue"].sum()
product = df.groupby("Description")[["Revenue", "Quantity"]].sum()

save(month["Revenue"].sum(), "monthly_revenue", "line")
save(month["Invoice"].nunique(), "monthly_orders", "line")
save(month["Revenue"].sum() / month["Invoice"].nunique(), "average_order_value", "line")
save(product["Revenue"].nlargest(10), "top_products_by_revenue", "barh")
save(product["Quantity"].nlargest(10), "top_products_by_quantity", "barh")
save(df.groupby("Country")["Revenue"].sum().nlargest(10), "top_countries")
save(df.groupby(df["InvoiceDate"].dt.day_name())["Revenue"].sum(), "revenue_by_weekday")

plt.figure(figsize=(10, 5))
sns.histplot(orders[orders < orders.quantile(0.99)], bins=50)
plt.title("Order Value Distribution")
plt.savefig(OUT / "order_value_distribution.png")
plt.close()

plt.figure(figsize=(7, 5))
sns.heatmap(df[["Quantity", "Price", "Revenue"]].corr(), annot=True)
plt.title("Correlation")
plt.tight_layout()
plt.savefig(OUT / "correlation.png")
plt.close()

repeat = df.dropna(subset=["Customer ID"]).groupby("Customer ID")["Invoice"].nunique()
print("Repeat customers %:", round((repeat > 1).mean() * 100, 1))
print("Average order value:", round(orders.mean(), 2))
print("Charts ban gaye:", len(list(OUT.glob("*.png"))))