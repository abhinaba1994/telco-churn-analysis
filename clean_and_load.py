"""Clean the Telco customer churn CSV, log every fix, and load it into SQLite."""
import sqlite3
import pandas as pd

RAW, DB = "data/Telco-Customer-Churn.csv", "data/telco.db"
df = pd.read_csv(RAW)
log = []
def note(msg): log.append(msg); print("-", msg)

print(f"raw: {df.shape[0]:,} rows x {df.shape[1]} columns")
note(f"duplicate customer IDs: {df.customerID.duplicated().sum()}")

# 1. TotalCharges is text because 11 rows are blank; all 11 are customers with tenure = 0 (new, never billed)
blank = df.TotalCharges.str.strip() == ""
note(f"TotalCharges blank for {blank.sum()} rows (all tenure=0: {bool((df.loc[blank,'tenure']==0).all())}); set to 0 and flagged")
df["new_customer_flag"] = blank.astype(int)
df["TotalCharges"] = pd.to_numeric(df.TotalCharges.str.strip().replace("", "0"))

# 2. Redundant categories: 'No internet service' / 'No phone service' repeat information held in other columns
internet_cols = ["OnlineSecurity","OnlineBackup","DeviceProtection","TechSupport","StreamingTV","StreamingMovies"]
for c in internet_cols:
    df[c] = df[c].replace("No internet service", "No")
df["MultipleLines"] = df["MultipleLines"].replace("No phone service", "No")
note("collapsed 'No internet service' / 'No phone service' into 'No' (use InternetService / PhoneService to tell them apart)")

# 3. Consistency check: TotalCharges should be close to tenure x MonthlyCharges
expected = df.tenure * df.MonthlyCharges
gap = (df.TotalCharges - expected).abs()
note(f"TotalCharges differs from tenure x MonthlyCharges by more than $100 on {(gap>100).sum():,} rows ({100*(gap>100).mean():.1f}%) - kept as billed, since prices and plans change over time")

# 4. Types and labels
df["SeniorCitizen"] = df.SeniorCitizen.map({0: "No", 1: "Yes"})
df["churned"] = (df.Churn == "Yes").astype(int)
df["tenure_band"] = pd.cut(df.tenure, [-1, 12, 24, 48, 72],
                           labels=["0-12 mo", "13-24 mo", "25-48 mo", "49-72 mo"]).astype(str)
df.columns = [c[0].lower() + c[1:] for c in df.columns]
df = df.rename(columns={"customerID": "customer_id"})
note(f"final: {len(df):,} rows, {int(df.churned.sum()):,} churned ({100*df.churned.mean():.1f}%)")

with sqlite3.connect(DB) as con:
    df.to_sql("customers", con, if_exists="replace", index=False)
print("loaded table customers into", DB)
