from pathlib import Path
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "clean.csv", dtype={"StockCode": str})
forecast = pd.read_csv(DATA / "forecast.csv", dtype={"StockCode": str})

app = FastAPI(title="StockPulse Lite")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

def filtered(start, end):
    d = df
    if start:
        d = d[d["Month"] >= start]
    if end:
        d = d[d["Month"] <= end]
    return d

@app.get("/api/summary")
def summary(start: str = "", end: str = ""):
    d = filtered(start, end)
    orders = d["Invoice"].nunique()
    per_customer = d.groupby("Customer ID")["Invoice"].nunique()
    return {
        "revenue": round(float(d["Revenue"].sum()), 2),
        "orders": int(orders),
        "units": int(d["Quantity"].sum()),
        "avg_order_value": round(float(d["Revenue"].sum() / orders), 2) if orders else 0,
        "customers": int(len(per_customer)),
        "repeat_percent": round(float((per_customer > 1).mean() * 100), 1) if len(per_customer) else 0,
    }

@app.get("/api/monthly")
def monthly(start: str = "", end: str = ""):
    g = filtered(start, end).groupby("Month")
    out = g.agg(revenue=("Revenue", "sum"), orders=("Invoice", "nunique"))
    return out.round(2).reset_index().to_dict("records")

@app.get("/api/products")
def products(start: str = "", end: str = "", search: str = "", low: bool = False):
    g = filtered(start, end).groupby("StockCode")
    out = g.agg(name=("Description", "first"), revenue=("Revenue", "sum"),
                units=("Quantity", "sum")).reset_index()
    if search:
        out = out[out["name"].str.contains(search, case=False, regex=False)]
    out = out.sort_values("revenue", ascending=low).head(20)
    return out.round(2).to_dict("records")

@app.get("/api/countries")
def countries(start: str = "", end: str = ""):
    s = filtered(start, end).groupby("Country")["Revenue"].sum().nlargest(10)
    return [{"country": c, "revenue": round(float(v), 2)} for c, v in s.items()]

@app.get("/api/predict/{code}")
def predict(code: str):
    row = forecast[forecast["StockCode"] == code.upper()]
    if row.empty:
        raise HTTPException(404, "Is product ki prediction available nahi")
    return {"code": code.upper(), "month": "2011-12",
            "predicted_revenue": float(row["Predicted"].iloc[0]),
            "typical_error_mae": 221.88}
from rag import ask

@app.get("/api/ask")
def ask_api(q: str):
    return ask(q, df)

@app.get("/health")
def health():
    return {"status": "ok", "rows": len(df)}