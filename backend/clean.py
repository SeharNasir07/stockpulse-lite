from pathlib import Path
import pandas as pd

DATA = Path(__file__).parent.parent / "data"

# 1. Data load karo
df = pd.read_csv(DATA / "online_retail_II.csv", encoding_errors="replace")
print("Columns:", list(df.columns))
print("Shuru mein rows:", len(df))

# 2. Duplicate rows hatao
df = df.drop_duplicates()
# 3. Cancelled invoices aur un ki asal sale dono hatao
is_c = df["Invoice"].astype(str).str.startswith("C")
keys = ["Customer ID", "StockCode", "Quantity"]
cancel = df[is_c].dropna(subset=["Customer ID"]).copy()
cancel["Quantity"] = -cancel["Quantity"]
sales = df[~is_c].copy()
cancel["n"] = cancel.groupby(keys).cumcount()
sales["n"] = sales.groupby(keys, dropna=False).cumcount()
merged = sales.merge(cancel[keys + ["n"]].assign(cancelled=True), on=keys + ["n"], how="left")
df = merged[merged["cancelled"].isna()].drop(columns=["n", "cancelled"])

# 4. Ghalat quantity aur price hatao (returns bhi yahan nikal jate hain)
df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]

# 5. Baghair product naam wali rows hatao
df = df.dropna(subset=["Description"])

# 6. Sirf asal products rakho (postage, bank charges waghera hatao)
df = df[df["StockCode"].astype(str).str.match(r"^\d{5}")]

# 7. Naye columns banao
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Revenue"] = df["Quantity"] * df["Price"]
df["Month"] = df["InvoiceDate"].dt.strftime("%Y-%m")

# 8. Saaf data save karo
df.to_csv(DATA / "clean.csv", index=False)
print("Saaf rows:", len(df))
print("Total revenue:", round(df["Revenue"].sum(), 2))