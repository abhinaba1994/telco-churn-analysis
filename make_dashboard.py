"""Run the SQL against the database and draw the dashboard."""
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

con = sqlite3.connect("data/telco.db")
q = lambda s: pd.read_sql(s, con)
NAVY, TEAL, RED, GREY, LIGHT = "#1f3864", "#2a9d8f", "#d1495b", "#8d99ae", "#c9d6ea"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

k = q("""SELECT COUNT(*) n, AVG(churned) cr, SUM(monthlyCharges) rev,
         SUM(CASE WHEN churned=1 THEN monthlyCharges END) lost FROM customers""").iloc[0]
contract = q("SELECT contract, 100.0*AVG(churned) r FROM customers GROUP BY contract ORDER BY r DESC")
tenure = q("SELECT tenure_band, 100.0*AVG(churned) r FROM customers GROUP BY tenure_band ORDER BY MIN(tenure)")
pay = q("SELECT REPLACE(REPLACE(paymentMethod, ' (automatic)', ' (auto)'), 'Credit card', 'Card') AS paymentMethod, 100.0*AVG(churned) r FROM customers GROUP BY 1 ORDER BY r")
seg = q("""SELECT contract || ' / ' || internetService AS seg, SUM(CASE WHEN churned=1 THEN monthlyCharges END) lost
           FROM customers GROUP BY contract, internetService HAVING lost IS NOT NULL ORDER BY lost DESC LIMIT 5""")
addon = q("""SELECT CASE WHEN onlineSecurity='Yes' AND techSupport='Yes' THEN 'Both'
                    WHEN onlineSecurity='Yes' OR techSupport='Yes' THEN 'One' ELSE 'Neither' END a, 100.0*AVG(churned) r
             FROM customers WHERE internetService<>'No' GROUP BY a""").set_index("a").loc[["Neither", "One", "Both"]].reset_index()

fig = plt.figure(figsize=(15, 9.5), facecolor="white")
gs = fig.add_gridspec(3, 3, height_ratios=[0.5, 2.1, 2.1], hspace=0.6, wspace=0.55)
fig.suptitle("Telecom Customer Churn Dashboard", x=0.06, ha="left", fontsize=20, fontweight="bold", color=NAVY)

for i, (lab, val) in enumerate([("Customers", f"{int(k.n):,}"), ("Churn rate", f"{100*k.cr:.1f}%"),
                                ("Monthly revenue lost to churn", f"${k.lost/1e3:.0f}K ({100*k.lost/k.rev:.0f}%)")]):
    ax = fig.add_subplot(gs[0, i]); ax.axis("off")
    ax.text(0, 0.55, val, fontsize=24, fontweight="bold", color=RED if i else NAVY)
    ax.text(0, 0.05, lab, fontsize=11, color=GREY)

def bars(ax, df, xcol, title, horizontal=False):
    cols = [RED if v > 30 else (TEAL if v < 15 else "#e9a23b") for v in df.r]
    if horizontal:
        ax.barh(df[xcol], df.r, color=cols)
        for i, v in enumerate(df.r): ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=10)
        ax.set_xlim(0, 60)
    else:
        ax.bar(df[xcol], df.r, color=cols)
        for i, v in enumerate(df.r): ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontsize=10)
        ax.set_ylim(0, 60)
    ax.set_title(title, loc="left", fontweight="bold")

bars(fig.add_subplot(gs[1, 0]), contract, "contract", "Churn rate by contract")
bars(fig.add_subplot(gs[1, 1]), tenure, "tenure_band", "Churn rate by customer tenure")
bars(fig.add_subplot(gs[1, 2]), pay, "paymentMethod", "Churn rate by payment method", horizontal=True)

ax = fig.add_subplot(gs[2, :2])
tot = k.lost
ax.barh(seg.seg[::-1], seg.lost[::-1], color=[LIGHT] * 4 + [RED])
for i, v in enumerate(seg.lost[::-1]): ax.text(v + 1000, i, f"${v/1e3:.0f}K  ({100*v/tot:.0f}%)", va="center", fontsize=10)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:.0f}K")); ax.set_xlim(0, 125000)
ax.set_title("Where the lost monthly revenue comes from (top 5 segments)", loc="left", fontweight="bold")

bars(fig.add_subplot(gs[2, 2]), addon, "a", "Churn by support add-ons\n(internet customers)")
fig.savefig("dashboard/dashboard.png", dpi=130, bbox_inches="tight")
print("saved")
