from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE = Path(__file__).parent
df = pd.read_csv(BASE.parent / "data" / "clean.csv", dtype={"StockCode": str})

# Har product ki har mahine ki revenue
p = df.pivot_table(index="Month", columns="StockCode", values="Revenue", aggfunc="sum", fill_value=0)
p = p.drop("2011-12")      # adhoora mahina
p.loc["2011-12"] = 0       # is mahine ki prediction karni hai

# Features: pichle 3 mahine
data = pd.DataFrame({
    "lag1": p.shift(1).stack(),
    "lag2": p.shift(2).stack(),
    "lag3": p.shift(3).stack(),
    "target": p.stack(),
}).dropna()
data["avg3"] = data[["lag1", "lag2", "lag3"]].mean(axis=1)
data["month"] = data.index.get_level_values(0).str[-2:].astype(int)
data = data[data["avg3"] > 0]

FEATURES = ["lag1", "lag2", "lag3", "avg3", "month"]
m = data.index.get_level_values(0)
train = data[m < "2011-09"]
test = data[(m >= "2011-09") & (m < "2011-12")]
future = data[m == "2011-12"]

model = LinearRegression().fit(train[FEATURES], train["target"])

def report(name, pred):
    y = test["target"]
    print(name, "MAE:", round(mean_absolute_error(y, pred), 2),
          "RMSE:", round(np.sqrt(mean_squared_error(y, pred)), 2),
          "R2:", round(r2_score(y, pred), 3))

report("Naive baseline   ", test["lag1"])
report("Linear Regression", model.predict(test[FEATURES]))

joblib.dump(model, BASE / "model.joblib")
out = pd.DataFrame({
    "StockCode": future.index.get_level_values(1),
    "Predicted": model.predict(future[FEATURES]).clip(0).round(2),
})
out.to_csv(BASE.parent / "data" / "forecast.csv", index=False)
print("Model save ho gaya")