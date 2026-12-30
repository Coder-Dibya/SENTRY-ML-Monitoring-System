# import numpy as np
# from app import analyze, make_batch

# np.random.seed(1)
# print("Alarm rate (%) over 50 batches")
# print("scenario   rules  stats     ml  hybrid")

# for scenario in ["normal", "drift", "broken", "outliers"]:
#     totals = np.zeros(4)
#     for _ in range(50):
#         flags = analyze(make_batch(scenario), scenario)["flags"]
#         totals += flags + [any(flags)]
#     print(f"{scenario:9}" + "".join(f"{t * 2:7.0f}" for t in totals))

# make_batch("drift").to_csv("sample_drift.csv", index=False)
# print("Saved sample_drift.csv for testing upload")



"""Compares each single check with the SENTRY risk score."""
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score
import app

RUNS = 30
METHODS = ["rules", "statistics", "ml", "score"]
TESTS = [("normal", 0), ("broken", 0.05), ("broken", 0.2), ("outliers", 0.05),
         ("outliers", 0.3), ("drift", 0.1), ("drift", 0.5), ("key_drift", 1.0)]
np.random.seed(1)
rows = []

for name, m in app.MODELS.items():
    for test, amount in TESTS:
        for _ in range(RUNS):
            batch = m.batch(test, amount)
            s, _, _, filled = m.signals(batch)
            row = {"model": name, "test": test, "amount": amount,
                   "f1": f1_score(batch["target"], m.model.predict(filled), zero_division=0)}
            for k in METHODS:
                row[k] = s[k]
                row[k + "_alarm"] = s[k] > m.limits[k] + 1e-9
            rows.append(row)

t = pd.DataFrame(rows)
t.to_csv("experiment_results.csv", index=False)
alarms = [k + "_alarm" for k in METHODS]
print("\nTable 1: alarm rate % (normal row = false alarms)")
print((t.groupby(["test", "amount"])[alarms].mean() * 100).round(1))

faulty = t["test"] != "normal"
print("\nTable 2: AUC, faulty vs clean, average of the five models (1 = perfect)")
for k in METHODS:
    auc = [roc_auc_score(faulty[g.index], g[k]) for _, g in t.groupby("model")]
    print(f"{k:12}{np.mean(auc):.3f}")

# A batch is harmful if F1 is 0.05 or more below that model's clean average
clean = t[~faulty].groupby("model")["f1"].mean()
harm = t["f1"] < t["model"].map(clean) - 0.05
print("\nTable 3: alarms on harmful and harmless faulty batches %")
for k in METHODS:
    a = t[k + "_alarm"]
    print(f"{k:12}harmful caught {a[harm & faulty].mean() * 100:5.1f}   "
          f"harmless flagged {a[~harm & faulty].mean() * 100:5.1f}")