from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

here = Path(__file__).parent
out = here / "screenshots"
out.mkdir(exist_ok=True)

# Q5 / Q8: ice cream regression
ice = pd.read_csv(here / "ice-cream.csv").drop(columns="Date")
X = pd.get_dummies(ice.drop(columns="IceCreamsSold"), dtype=int)
y = ice["IceCreamsSold"]
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
reg = LinearRegression().fit(X_train, y_train)
pred = reg.predict(X_val)
r2, mae, rmse = r2_score(y_val, pred), mean_absolute_error(y_val, pred), mean_squared_error(y_val, pred) ** 0.5

fig, ax = plt.subplots(figsize=(7, 6))
ax.scatter(y_val, pred, alpha=0.7)
lims = [y.min(), y.max()]
ax.plot(lims, lims, "r--", label="Perfect prediction")
ax.set(xlabel="Actual IceCreamsSold", ylabel="Predicted IceCreamsSold",
       title=f"Ice Cream Sales: Predicted vs Actual (validation, 20%)\nR² = {r2:.3f}   MAE = {mae:.2f}   RMSE = {rmse:.2f}")
ax.legend()
fig.tight_layout()
fig.savefig(out / "q5_visualization.png", dpi=150)

samples = pd.DataFrame([
    {"DayOfWeek": "Monday", "Month": "April", "Temperature": 55, "Rainfall": 0.6},
    {"DayOfWeek": "Wednesday", "Month": "June", "Temperature": 72, "Rainfall": 0.2},
    {"DayOfWeek": "Saturday", "Month": "July", "Temperature": 95, "Rainfall": 0.0},
])
samples["Predicted Sales"] = reg.predict(
    pd.get_dummies(samples, dtype=int).reindex(columns=X.columns, fill_value=0)).round().astype(int)

for i, row in samples.iterrows():
    fig, ax = plt.subplots(figsize=(6, 2.2))
    ax.axis("off")
    ax.set_title(f"Ice Cream Sales Prediction #{i + 1}", fontweight="bold")
    t = ax.table(cellText=[row.astype(str).tolist()], colLabels=row.index.tolist(), loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.8)
    fig.tight_layout()
    fig.savefig(out / f"q8_prediction_{i + 1}.png", dpi=150)

# Q13: customer clustering
cust = pd.read_csv(here / "customers.csv")
feats = ["AverageSpend", "AverageFrequency"]
km = KMeans(n_clusters=4, n_init=10, random_state=42).fit(cust[feats])
names = {}
for c, (spend, freq) in enumerate(km.cluster_centers_):
    names[c] = ("VIP / Loyal Big Spenders" if spend > 60 and freq > 25 else
                "Occasional Splurgers" if spend > 60 else
                "Frequent Bargain Shoppers" if freq > 25 else
                "Casual / At-Risk")

new = pd.DataFrame([[90, 47], [85, 8], [20, 7]], columns=feats)
new_clusters = km.predict(new)

for i, (point, c) in enumerate(zip(new.values, new_clusters), 1):
    fig, ax = plt.subplots(figsize=(7, 6))
    for k in range(4):
        pts = cust[km.labels_ == k]
        ax.scatter(pts.AverageSpend, pts.AverageFrequency, alpha=0.6, label=f"Cluster {k}: {names[k]}")
    ax.scatter(*km.cluster_centers_.T, c="black", marker="X", s=120, label="Cluster centres")
    ax.scatter(*point, c="red", marker="*", s=400, edgecolors="black", label="New customer")
    ax.set(xlabel="AverageSpend", ylabel="AverageFrequency",
           title=f"Customer Prediction #{i}: Spend={point[0]}, Frequency={point[1]}\n"
                 f"→ Cluster {c}: {names[c]}")
    ax.legend(fontsize=8, loc="center")
    fig.tight_layout()
    fig.savefig(out / f"q13_prediction_{i}.png", dpi=150)

print(f"R2={r2:.3f} MAE={mae:.2f} RMSE={rmse:.2f}")
print(samples.to_string(index=False))
print([names[c] for c in new_clusters])
