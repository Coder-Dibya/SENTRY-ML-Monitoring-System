# from sklearn.metrics import accuracy_score, precision_score, recall_score
# from io import StringIO
# import numpy as np
# import pandas as pd
# from fastapi import FastAPI, HTTPException, Request
# from scipy.stats import ks_2samp
# from sklearn.datasets import load_breast_cancer
# from sklearn.ensemble import IsolationForest, RandomForestClassifier
# from sklearn.model_selection import train_test_split

# # Train the model we want to watch
# data = load_breast_cancer(as_frame=True)
# X_train, X_live, y_train, y_live = train_test_split(
#     data.data, data.target, test_size=0.3, random_state=42)
# model = RandomForestClassifier(random_state=42).fit(X_train, y_train)
# detector = IsolationForest(contamination=0.05, random_state=42).fit(X_train)

# app = FastAPI()


# def make_batch(scenario):
#     """Imitates 200 new records, with their true answers."""
#     batch = X_live.sample(200, replace=True)
#     labels = y_live.loc[batch.index].to_numpy()
#     batch = batch.reset_index(drop=True)
#     if scenario == "drift":
#         batch = batch * 1.3
#     elif scenario == "broken":
#         batch.loc[:39, batch.columns[0]] = np.nan
#     elif scenario == "outliers":
#         batch.iloc[:60] = batch.iloc[:60] * 3
#     batch["target"] = labels
#     return batch


# def psi(old, new):
#     """Measures how far a column has moved."""
#     edges = np.quantile(old, np.linspace(0, 1, 11))[1:-1]
#     p = np.bincount(np.searchsorted(edges, old), minlength=10) / len(old)
#     q = np.bincount(np.searchsorted(edges, new), minlength=10) / len(new)
#     p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
#     return float(np.sum((q - p) * np.log(q / p)))


# def analyze(batch, name):
#     labels = batch["target"] if "target" in batch else None
#     batch = batch[list(X_train.columns)]
#     # Data quality
#     quality = []
#     for col in X_train.columns:
#         missing = int(batch[col].isna().sum())
#         negative = int((batch[col] < 0).sum())
#         if missing or negative:
#             quality.append({"column": col, "missing": missing,
#                             "negative": negative})
#     broken = bool(quality)

#     # Drift
#     drift = []
#     for col in X_train.columns:
#         new = batch[col].dropna()
#         if len(new) == 0:
#             continue
#         score = psi(X_train[col], new)
#         if score > 0.25 and ks_2samp(X_train[col], new).pvalue < 0.01:
#             old_mean = float(X_train[col].mean())
#             new_mean = float(new.mean())
#             drift.append({"column": col, "psi": round(score, 2),
#                           "change": round((new_mean - old_mean) / old_mean * 100, 1)})
#     drift.sort(key=lambda d: d["psi"], reverse=True)

#     # Anomalies
#     filled = batch.fillna(X_train.median())
#     predictions = detector.predict(filled)
#     scores = detector.decision_function(filled)
#     odd = [i for i in np.argsort(scores) if predictions[i] == -1]
#     anomalies = [{"row": int(i) + 1, "score": round(float(scores[i]), 3)}
#                  for i in odd[:10]]

#     outliers = float((predictions == -1).mean())
#     confidence = float(model.predict_proba(filled).max(axis=1).mean())
#     flags = [broken, len(drift) >= 3, outliers > 0.15]
#     status = ["HEALTHY", "WARNING", "SILENT FAILURE"][min(sum(flags), 2)]


#     performance = None
#     if labels is not None and labels.isin([0, 1]).all():
#         predicted = model.predict(filled)
#         # 0 means cancerous in this dataset
#         performance = {
#             "Accuracy": round(accuracy_score(labels, predicted) * 100, 1),
#             "Precision": round(precision_score(labels, predicted, pos_label=0, zero_division=0) * 100, 1),
#             "Recall": round(recall_score(labels, predicted, pos_label=0, zero_division=0) * 100, 1)}

        
#     return {"scenario": name, "status": status, "brokenRules": broken,
#             "driftedColumns": len(drift),
#             "outlierPercent": round(outliers * 100, 1),
#             "confidence": round(confidence * 100, 1), "flags": flags,
#             "quality": quality, "drift": drift, "anomalies": anomalies,
#             "performance": performance}


# @app.get("/check/{scenario}")
# def check(scenario: str):
#     if scenario not in ("normal", "drift", "broken", "outliers"):
#         raise HTTPException(404, "Unknown scenario")
#     return analyze(make_batch(scenario), scenario)


# @app.post("/check-csv")
# async def check_csv(request: Request):
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         batch = pd.read_csv(StringIO(text))[list(X_train.columns)]
#     except Exception:
#         raise HTTPException(400, "CSV columns do not match")
#     if len(batch) < 100:
#         raise HTTPException(400, "Need at least 100 rows")
    
#     batch = batch.apply(pd.to_numeric, errors="coerce")
#     batch = batch.replace([np.inf, -np.inf], np.nan)
#     raw = pd.read_csv(StringIO(text))
#     if "target" in raw:
#         batch["target"] = raw["target"]
#     return analyze(batch, "upload")



# from io import StringIO
# import numpy as np
# import pandas as pd
# from fastapi import FastAPI, HTTPException, Request
# from scipy.stats import ks_2samp
# from sklearn.datasets import load_breast_cancer
# from sklearn.ensemble import IsolationForest, RandomForestClassifier
# from sklearn.metrics import accuracy_score, precision_score, recall_score
# from sklearn.model_selection import train_test_split

# data = load_breast_cancer(as_frame=True)
# X_train, X_live, y_train, y_live = train_test_split(
#     data.data, data.target, test_size=0.3, random_state=42)
# model = RandomForestClassifier(random_state=42).fit(X_train, y_train)
# detector = IsolationForest(contamination=0.05, random_state=42).fit(X_train)
# importance = dict(zip(X_train.columns, model.feature_importances_))

# app = FastAPI()


# def make_batch(scenario):
#     """Imitates 200 new records, with their true answers."""
#     batch = X_live.sample(200, replace=True)
#     labels = y_live.loc[batch.index].to_numpy()
#     batch = batch.reset_index(drop=True)
#     if scenario == "drift":
#         batch = batch * 1.3
#     elif scenario == "broken":
#         batch.loc[:39, batch.columns[0]] = np.nan
#     elif scenario == "outliers":
#         batch.iloc[:60] = batch.iloc[:60] * 3
#     batch["target"] = labels
#     return batch


# def psi(old, new):
#     """Measures how far a column has moved."""
#     edges = np.quantile(old, np.linspace(0, 1, 11))[1:-1]
#     p = np.bincount(np.searchsorted(edges, old), minlength=10) / len(old)
#     q = np.bincount(np.searchsorted(edges, new), minlength=10) / len(new)
#     p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
#     return float(np.sum((q - p) * np.log(q / p)))


# def analyze(batch, name):
#     labels = batch["target"] if "target" in batch else None
#     batch = batch[list(X_train.columns)]

#     # Data quality
#     quality = []
#     for col in X_train.columns:
#         missing = int(batch[col].isna().sum())
#         negative = int((batch[col] < 0).sum())
#         if missing or negative:
#             quality.append({"column": col, "missing": missing,
#                             "negative": negative})
#     broken = bool(quality)

#     # Drift
#     drift = []
#     for col in X_train.columns:
#         new = batch[col].dropna()
#         if len(new) == 0:
#             continue
#         score = psi(X_train[col], new)
#         if score > 0.25 and ks_2samp(X_train[col], new).pvalue < 0.01:
#             old_mean = float(X_train[col].mean())
#             change = (float(new.mean()) - old_mean) / old_mean * 100
#             drift.append({"column": col, "psi": round(score, 2),
#                           "change": round(change, 1),
#                           "importance": round(float(importance[col]) * 100, 1)})
#     # Important columns that moved a lot come first
#     drift.sort(key=lambda d: d["psi"] * d["importance"], reverse=True)

#     # Anomalies
#     filled = batch.fillna(X_train.median())
#     predictions = detector.predict(filled)
#     scores = detector.decision_function(filled)
#     odd = [i for i in np.argsort(scores) if predictions[i] == -1]
#     anomalies = [{"row": int(i) + 1, "score": round(float(scores[i]), 3)}
#                  for i in odd[:10]]

#     outliers = float((predictions == -1).mean())
#     confidence = float(model.predict_proba(filled).max(axis=1).mean())
#     flags = [broken, len(drift) >= 3, outliers > 0.15]
#     status = ["HEALTHY", "WARNING", "SILENT FAILURE"][min(sum(flags), 2)]

#     # Explanation in plain words
#     reasons = []
#     if broken:
#         names = ", ".join(q["column"] for q in quality[:3])
#         reasons.append(f"Missing or negative values found in: {names}.")
#     if len(drift) >= 3:
#         top = drift[0]
#         direction = "rose" if top["change"] > 0 else "fell"
#         reasons.append(
#             f"{len(drift)} columns drifted. The most influential is "
#             f"'{top['column']}', whose average {direction} by {abs(top['change'])}%.")
#     if outliers > 0.15:
#         reasons.append(f"{outliers * 100:.1f}% of rows look unusual (limit 15%).")
#     if not reasons:
#         reasons.append("All three checks are within their limits.")

#     # Performance (only when true answers are available)
#     performance = None
#     if labels is not None and labels.isin([0, 1]).all():
#         predicted = model.predict(filled)
#         # 0 means cancerous in this dataset
#         performance = {
#             "Accuracy": round(accuracy_score(labels, predicted) * 100, 1),
#             "Precision": round(precision_score(
#                 labels, predicted, pos_label=0, zero_division=0) * 100, 1),
#             "Recall": round(recall_score(
#                 labels, predicted, pos_label=0, zero_division=0) * 100, 1)}

#     return {"scenario": name, "status": status, "brokenRules": broken,
#             "driftedColumns": len(drift),
#             "outlierPercent": round(outliers * 100, 1),
#             "confidence": round(confidence * 100, 1), "flags": flags,
#             "quality": quality, "drift": drift, "anomalies": anomalies,
#             "performance": performance, "reasons": reasons}


# @app.get("/check/{scenario}")
# def check(scenario: str):
#     if scenario not in ("normal", "drift", "broken", "outliers"):
#         raise HTTPException(404, "Unknown scenario")
#     return analyze(make_batch(scenario), scenario)


# @app.post("/check-csv")
# async def check_csv(request: Request):
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         raw = pd.read_csv(StringIO(text))
#         batch = raw[list(X_train.columns)]
#     except Exception:
#         raise HTTPException(400, "CSV columns do not match")
#     if len(batch) < 100:
#         raise HTTPException(400, "Need at least 100 rows")
#     batch = batch.apply(pd.to_numeric, errors="coerce")
#     batch = batch.replace([np.inf, -np.inf], np.nan)
#     if "target" in raw:
#         batch["target"] = raw["target"]
#     return analyze(batch, "upload")





# from io import StringIO
# from pathlib import Path
# import numpy as np
# import pandas as pd
# from fastapi import FastAPI, HTTPException, Request
# from scipy.stats import ks_2samp
# from sklearn.datasets import load_breast_cancer
# from sklearn.ensemble import IsolationForest, RandomForestClassifier
# from sklearn.metrics import accuracy_score, precision_score, recall_score
# from sklearn.model_selection import train_test_split

# HERE = Path(__file__).parent
# TRAIN_FILE = HERE / "custom_train.csv"
# TARGET_FILE = HERE / "custom_target.txt"


# def fit(X, y):
#     """Trains the model and detector on any numeric table."""
#     global X_train, X_live, y_train, y_live, model, detector, importance
#     X_train, X_live, y_train, y_live = train_test_split(
#         X, y, test_size=0.3, random_state=42, stratify=y)
#     model = RandomForestClassifier(random_state=42).fit(X_train, y_train)
#     detector = IsolationForest(contamination=0.05, random_state=42).fit(X_train)
#     importance = dict(zip(X_train.columns, model.feature_importances_))


# def prepare(table, target):
#     """Checks a training table and splits it into inputs and answers."""
#     if target not in table.columns:
#         raise ValueError(f"Target column '{target}' not found")
#     table = table.dropna()
#     X = table.drop(columns=[target])
#     y = table[target].astype(str).str.strip()
#     text = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
#     if text:
#         raise ValueError("Remove text columns: " + ", ".join(text))
#     if len(table) < 200:
#         raise ValueError("Need at least 200 complete rows")
#     if X.shape[1] < 3:
#         raise ValueError("Need at least 3 input columns")
#     if not 2 <= y.nunique() <= 10 or y.value_counts().min() < 10:
#         raise ValueError("Target needs 2 to 10 groups with 10+ rows each")
#     return X, y


# if TRAIN_FILE.exists():   # use your dataset again after a restart
#     target_name = TARGET_FILE.read_text()
#     fit(*prepare(pd.read_csv(TRAIN_FILE), target_name))
# else:                     # default: breast cancer data
#     data = load_breast_cancer(as_frame=True)
#     target_name = "target"
#     fit(data.data, data.target.astype(str))

# app = FastAPI()


# def make_batch(scenario):
#     """Imitates 200 new records, with their true answers."""
#     batch = X_live.sample(200, replace=True)
#     labels = y_live.loc[batch.index].to_numpy()
#     batch = batch.reset_index(drop=True)
#     if scenario == "drift":
#         batch = batch * 1.3
#     elif scenario == "broken":
#         batch.loc[:39, batch.columns[0]] = np.nan
#     elif scenario == "outliers":
#         batch.iloc[:60] = batch.iloc[:60] * 3
#     batch[target_name] = labels
#     return batch


# def psi(old, new):
#     """Measures how far a column has moved."""
#     edges = np.quantile(old, np.linspace(0, 1, 11))[1:-1]
#     p = np.bincount(np.searchsorted(edges, old), minlength=10) / len(old)
#     q = np.bincount(np.searchsorted(edges, new), minlength=10) / len(new)
#     p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
#     return float(np.sum((q - p) * np.log(q / p)))


# def analyze(batch, name):
#     labels = batch[target_name] if target_name in batch else None
#     batch = batch[list(X_train.columns)]

#     # Data quality
#     quality = []
#     for col in X_train.columns:
#         missing = int(batch[col].isna().sum())
#         # negatives are a problem only if training data had none
#         negative = int((batch[col] < 0).sum()) if X_train[col].min() >= 0 else 0
#         if missing or negative:
#             quality.append({"column": col, "missing": missing,
#                             "negative": negative})
#     broken = bool(quality)

#     # Drift
#     drift = []
#     for col in X_train.columns:
#         new = batch[col].dropna()
#         if len(new) == 0:
#             continue
#         score = psi(X_train[col], new)
#         if score > 0.25 and ks_2samp(X_train[col], new).pvalue < 0.01:
#             old_mean = float(X_train[col].mean())
#             change = (float(new.mean()) - old_mean) / (abs(old_mean) or 1) * 100
#             drift.append({"column": col, "psi": round(score, 2),
#                           "change": round(change, 1),
#                           "importance": round(float(importance[col]) * 100, 1)})
#     # Important columns that moved a lot come first
#     drift.sort(key=lambda d: d["psi"] * d["importance"], reverse=True)

#     # Anomalies
#     filled = batch.fillna(X_train.median())
#     predictions = detector.predict(filled)
#     scores = detector.decision_function(filled)
#     odd = [i for i in np.argsort(scores) if predictions[i] == -1]
#     anomalies = [{"row": int(i) + 1, "score": round(float(scores[i]), 3)}
#                  for i in odd[:10]]

#     outliers = float((predictions == -1).mean())
#     confidence = float(model.predict_proba(filled).max(axis=1).mean())
#     flags = [broken, len(drift) >= 3, outliers > 0.15]
#     status = ["HEALTHY", "WARNING", "SILENT FAILURE"][min(sum(flags), 2)]

#     # Explanation in plain words
#     reasons = []
#     if broken:
#         names = ", ".join(q["column"] for q in quality[:3])
#         reasons.append(f"Missing or negative values found in: {names}.")
#     if len(drift) >= 3:
#         top = drift[0]
#         direction = "rose" if top["change"] > 0 else "fell"
#         reasons.append(
#             f"{len(drift)} columns drifted. The most influential is "
#             f"'{top['column']}', whose average {direction} by {abs(top['change'])}%.")
#     if outliers > 0.15:
#         reasons.append(f"{outliers * 100:.1f}% of rows look unusual (limit 15%).")
#     if not reasons:
#         reasons.append("All three checks are within their limits.")

#     # Performance (only when true answers are available)
#     performance = None
#     if labels is not None and labels.isin(model.classes_).all():
#         predicted = model.predict(filled)
#         # Two groups: score the rarer one. More groups: average them all.
#         if len(model.classes_) == 2:
#             options = {"average": "binary", "pos_label": y_train.value_counts().idxmin()}
#         else:
#             options = {"average": "macro"}
#         performance = {
#             "Accuracy": round(accuracy_score(labels, predicted) * 100, 1),
#             "Precision": round(precision_score(
#                 labels, predicted, zero_division=0, **options) * 100, 1),
#             "Recall": round(recall_score(
#                 labels, predicted, zero_division=0, **options) * 100, 1)}

#     return {"scenario": name, "status": status, "brokenRules": broken,
#             "driftedColumns": len(drift),
#             "outlierPercent": round(outliers * 100, 1),
#             "confidence": round(confidence * 100, 1), "flags": flags,
#             "quality": quality, "drift": drift, "anomalies": anomalies,
#             "performance": performance, "reasons": reasons}


# @app.get("/check/{scenario}")
# def check(scenario: str):
#     if scenario not in ("normal", "drift", "broken", "outliers"):
#         raise HTTPException(404, "Unknown scenario")
#     return analyze(make_batch(scenario), scenario)


# @app.post("/train")
# async def train(request: Request, target: str):
#     global target_name
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         table = pd.read_csv(StringIO(text))
#         X, y = prepare(table, target)
#         fit(X, y)
#     except Exception as e:
#         raise HTTPException(400, str(e))
#     target_name = target
#     table.to_csv(TRAIN_FILE, index=False)
#     TARGET_FILE.write_text(target)
#     return {"message": f"Trained on {len(X_train) + len(X_live)} rows "
#                        f"and {X.shape[1]} columns. Target: {target}"}


# @app.post("/check-csv")
# async def check_csv(request: Request):
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         raw = pd.read_csv(StringIO(text))
#         batch = raw[list(X_train.columns)]
#     except Exception:
#         raise HTTPException(400, "CSV columns do not match the training data")
#     if len(batch) < 100:
#         raise HTTPException(400, "Need at least 100 rows")
#     batch = batch.apply(pd.to_numeric, errors="coerce")
#     batch = batch.replace([np.inf, -np.inf], np.nan)
#     if target_name in raw:
#         batch[target_name] = raw[target_name].astype(str).str.strip()
#     return analyze(batch, "upload")




# import re
# from io import StringIO
# from pathlib import Path
# import numpy as np
# import pandas as pd
# from fastapi import FastAPI, HTTPException, Request
# from scipy.stats import ks_2samp
# from sklearn.datasets import load_breast_cancer
# from sklearn.ensemble import IsolationForest, RandomForestClassifier
# from sklearn.metrics import accuracy_score, precision_score, recall_score
# from sklearn.model_selection import train_test_split

# HERE = Path(__file__).parent
# FOLDER = HERE / "models"       # one CSV and target file per trained model
# FOLDER.mkdir(exist_ok=True)
# MODELS = {}                    # name -> everything that model needs
# PARTS = ["target_name", "X_train", "X_live", "y_train", "y_live",
#          "model", "detector", "importance"]
# current = "Medical"


# def remember(name):
#     MODELS[name] = {p: globals()[p] for p in PARTS}


# def use(name):
#     """Switches to the chosen model."""
#     global current
#     if name not in MODELS:
#         raise HTTPException(404, f"No model called {name}")
#     globals().update(MODELS[name])
#     current = name


# def fit(X, y):
#     """Trains the model and detector on any numeric table."""
#     global X_train, X_live, y_train, y_live, model, detector, importance
#     X_train, X_live, y_train, y_live = train_test_split(
#         X, y, test_size=0.3, random_state=42, stratify=y)
#     model = RandomForestClassifier(random_state=42).fit(X_train, y_train)
#     detector = IsolationForest(contamination=0.05, random_state=42).fit(X_train)
#     importance = dict(zip(X_train.columns, model.feature_importances_))


# def prepare(table, target):
#     """Checks a training table and splits it into inputs and answers."""
#     if target not in table.columns:
#         raise ValueError(f"Target column '{target}' not found")
#     table = table.dropna()
#     X = table.drop(columns=[target])
#     y = table[target].astype(str).str.strip()
#     text = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
#     if text:
#         raise ValueError("Remove text columns: " + ", ".join(text))
#     if len(table) < 200:
#         raise ValueError("Need at least 200 complete rows")
#     if X.shape[1] < 3:
#         raise ValueError("Need at least 3 input columns")
#     if not 2 <= y.nunique() <= 10 or y.value_counts().min() < 10:
#         raise ValueError("Target needs 2 to 10 groups with 10+ rows each")
#     return X, y


# data = load_breast_cancer(as_frame=True)   # built-in example
# target_name = "target"
# fit(data.data, data.target.astype(str))
# remember("Medical")

# for target_file in FOLDER.glob("*.txt"):   # reload your models after a restart
#     target_name = target_file.read_text()
#     fit(*prepare(pd.read_csv(target_file.with_suffix(".csv")), target_name))
#     remember(target_file.stem)

# app = FastAPI()


# def make_batch(scenario):
#     """Imitates 200 new records, with their true answers."""
#     batch = X_live.sample(200, replace=True)
#     labels = y_live.loc[batch.index].to_numpy()
#     batch = batch.reset_index(drop=True)
#     if scenario == "drift":
#         batch = batch * 1.3
#     elif scenario == "broken":
#         batch.loc[:39, batch.columns[0]] = np.nan
#     elif scenario == "outliers":
#         batch.iloc[:60] = batch.iloc[:60] * 3
#     batch[target_name] = labels
#     return batch


# def psi(old, new):
#     """Measures how far a column has moved."""
#     edges = np.quantile(old, np.linspace(0, 1, 11))[1:-1]
#     p = np.bincount(np.searchsorted(edges, old), minlength=10) / len(old)
#     q = np.bincount(np.searchsorted(edges, new), minlength=10) / len(new)
#     p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
#     return float(np.sum((q - p) * np.log(q / p)))


# def describe(batch, filled, status):
#     """Words, predictions and sample rows that suit the dataset."""
#     domain, item, words = current, f"{current} records", {}
#     if current == "Medical":
#         item, words = "patients", {"0": "Cancerous", "1": "Not cancerous"}
#     predicted = [words.get(str(p), str(p)) for p in model.predict(filled)]
#     summary = ", ".join(f"{v}: {predicted.count(v)}" for v in sorted(set(predicted)))
#     message = {
#         "HEALTHY": f"SAFE: predictions for these {item} look reliable.",
#         "WARNING": f"CHECK: something is unusual in this {item} data.",
#         "SILENT FAILURE": f"DO NOT TRUST: these {item} differ from the training data.",
#     }[status]
#     top = sorted(importance, key=importance.get, reverse=True)[:5]
#     shown = [c for c in X_train.columns if c in top]
#     records = [[i + 1] + ["missing" if pd.isna(batch[c].iloc[i]) else
#                           round(float(batch[c].iloc[i]), 2) for c in shown]
#                + [predicted[i]] for i in range(min(10, len(batch)))]
#     heads = ["No."] + [c.replace("_", " ").capitalize() for c in shown] + ["Prediction"]
#     return {"dataset": domain, "summary": summary, "message": message,
#             "heads": heads, "records": records}


# def analyze(batch, name):
#     labels = batch[target_name] if target_name in batch else None
#     batch = batch[list(X_train.columns)]

#     # Data quality
#     quality = []
#     for col in X_train.columns:
#         missing = int(batch[col].isna().sum())
#         # negatives are a problem only if training data had none
#         negative = int((batch[col] < 0).sum()) if X_train[col].min() >= 0 else 0
#         if missing or negative:
#             quality.append({"column": col, "missing": missing,
#                             "negative": negative})
#     broken = bool(quality)

#     # Drift
#     drift = []
#     for col in X_train.columns:
#         new = batch[col].dropna()
#         if len(new) == 0:
#             continue
#         score = psi(X_train[col], new)
#         if score > 0.25 and ks_2samp(X_train[col], new).pvalue < 0.01:
#             old_mean = float(X_train[col].mean())
#             change = (float(new.mean()) - old_mean) / (abs(old_mean) or 1) * 100
#             drift.append({"column": col, "psi": round(score, 2),
#                           "change": round(change, 1),
#                           "importance": round(float(importance[col]) * 100, 1)})
#     # Important columns that moved a lot come first
#     drift.sort(key=lambda d: d["psi"] * d["importance"], reverse=True)

#     # Anomalies
#     filled = batch.fillna(X_train.median())
#     predictions = detector.predict(filled)
#     scores = detector.decision_function(filled)
#     odd = [i for i in np.argsort(scores) if predictions[i] == -1]
#     anomalies = [{"row": int(i) + 1, "score": round(float(scores[i]), 3)}
#                  for i in odd[:10]]

#     outliers = float((predictions == -1).mean())
#     confidence = float(model.predict_proba(filled).max(axis=1).mean())
#     flags = [broken, len(drift) >= 3, outliers > 0.15]
#     status = ["HEALTHY", "WARNING", "SILENT FAILURE"][min(sum(flags), 2)]

#     # Explanation in plain words
#     reasons = []
#     if broken:
#         names = ", ".join(q["column"] for q in quality[:3])
#         reasons.append(f"Missing or negative values found in: {names}.")
#     if len(drift) >= 3:
#         top = drift[0]
#         direction = "rose" if top["change"] > 0 else "fell"
#         reasons.append(
#             f"{len(drift)} columns drifted. The most influential is "
#             f"'{top['column']}', whose average {direction} by {abs(top['change'])}%.")
#     if outliers > 0.15:
#         reasons.append(f"{outliers * 100:.1f}% of rows look unusual (limit 15%).")
#     if not reasons:
#         reasons.append("All three checks are within their limits.")

#     # Performance (only when true answers are available)
#     performance = None
#     if labels is not None and labels.isin(model.classes_).all():
#         predicted = model.predict(filled)
#         # Two groups: score the rarer one. More groups: average them all.
#         if len(model.classes_) == 2:
#             options = {"average": "binary", "pos_label": y_train.value_counts().idxmin()}
#         else:
#             options = {"average": "macro"}
#         performance = {
#             "Accuracy": round(accuracy_score(labels, predicted) * 100, 1),
#             "Precision": round(precision_score(
#                 labels, predicted, zero_division=0, **options) * 100, 1),
#             "Recall": round(recall_score(
#                 labels, predicted, zero_division=0, **options) * 100, 1)}

#     result = {"scenario": name, "status": status, "brokenRules": broken,
#             "driftedColumns": len(drift),
#             "outlierPercent": round(outliers * 100, 1),
#             "confidence": round(confidence * 100, 1), "flags": flags,
#             "quality": quality, "drift": drift, "anomalies": anomalies,
#             "performance": performance, "reasons": reasons}
#     result.update(describe(batch, filled, status))
#     return result


# @app.get("/models")
# async def models():
#     return sorted(MODELS)


# @app.get("/check/{scenario}")
# async def check(scenario: str, dataset: str = "Medical"):
#     if scenario not in ("normal", "drift", "broken", "outliers"):
#         raise HTTPException(404, "Unknown scenario")
#     use(dataset)
#     return analyze(make_batch(scenario), scenario)


# @app.post("/train")
# async def train(request: Request, target: str, name: str):
#     global target_name
#     name = name.strip()
#     if not re.fullmatch(r"[A-Za-z0-9 _-]{1,30}", name) or name.lower() == "medical":
#         raise HTTPException(400, "Use a new name with letters or numbers")
#     previous = current
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         table = pd.read_csv(StringIO(text))
#         X, y = prepare(table, target)
#         fit(X, y)
#     except Exception as e:
#         use(previous)
#         raise HTTPException(400, str(e))
#     target_name = target
#     remember(name)
#     use(name)
#     table.to_csv(FOLDER / f"{name}.csv", index=False)
#     (FOLDER / f"{name}.txt").write_text(target)
#     return {"name": name, "message": f"Model '{name}' trained on {len(X)} rows. "
#                                      f"Target: {target}"}


# @app.post("/check-csv")
# async def check_csv(request: Request):
#     try:
#         text = (await request.body()).decode("utf-8-sig")
#         raw = pd.read_csv(StringIO(text))
#     except Exception:
#         raise HTTPException(400, "This is not a readable CSV file")
#     # Find the model whose columns are all in this file
#     matches = [n for n, m in MODELS.items()
#                if set(m["X_train"].columns) <= set(raw.columns)]
#     if not matches:
#         raise HTTPException(400, "No trained model matches these columns. Train one first.")
#     size = lambda n: len(MODELS[n]["X_train"].columns)
#     use(max(matches, key=lambda n: (size(n), n == current)))
#     batch = raw[list(X_train.columns)]
#     if len(batch) < 100:
#         raise HTTPException(400, "Need at least 100 rows")
#     batch = batch.apply(pd.to_numeric, errors="coerce")
#     batch = batch.replace([np.inf, -np.inf], np.nan)
#     if target_name in raw:
#         batch[target_name] = raw[target_name].astype(str).str.strip()
#     return analyze(batch, "upload")




"""SENTRY: five high-risk models and a calibrated hybrid risk score."""
from io import StringIO
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from scipy.stats import ks_2samp
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

HERE = Path(__file__).parent
CACHE, SAMPLES = HERE / "data", HERE / "samples"
CACHE.mkdir(exist_ok=True)
SAMPLES.mkdir(exist_ok=True)
GIT = "https://raw.githubusercontent.com/"
ML = GIT + "jbrownlee/Datasets/master/"


def get(file, url):
    """Downloads a dataset only the first time."""
    path = CACHE / file
    if not path.exists():
        print("Downloading", file, "...")
        urlretrieve(url, CACHE / (file + ".part"))
        (CACHE / (file + ".part")).rename(path)
    return path


def numbers(table):
    """Turns text columns into number codes."""
    for col in table.columns:
        if not pd.api.types.is_numeric_dtype(table[col]):
            table[col] = table[col].astype("category").cat.codes
    return table.astype(float)


def healthcare():
    t = pd.read_csv(get("pima-indians-diabetes.csv", ML + "pima-indians-diabetes.csv"), header=None)
    X = t.iloc[:, :8]
    X.columns = ["pregnancies", "glucose", "blood_pressure", "skin_thickness",
                 "insulin", "bmi", "pedigree", "age"]
    return numbers(X), t[8]


def loans():
    t = pd.read_csv(get("german.csv", ML + "german.csv"), header=None)
    X = t.iloc[:, :20]
    X.columns = ["checking_account", "duration", "credit_history", "purpose",
                 "amount", "savings", "employment", "installment_rate",
                 "personal_status", "guarantors", "residence", "property", "age",
                 "other_plans", "housing", "existing_credits", "job",
                 "dependents", "telephone", "foreign_worker"]
    return numbers(X), (t[20] == 2).astype(int)        # 1 = risky


def fraud():
    with ZipFile(get("creditcard.csv.zip", ML + "creditcard.csv.zip")) as z:
        t = pd.read_csv(z.open("creditcard.csv"), header=None)
    last = t.columns[-1]
    # keep every fraud and 5000 genuine payments so it runs on a laptop
    t = pd.concat([t[t[last] == 1], t[t[last] == 0].sample(5000, random_state=1)])
    X = t.iloc[:, :-1]
    X.columns = [f"payment_{i}" for i in range(1, X.shape[1] + 1)]
    return numbers(X), t[last].astype(int)


def intrusion():
    url = GIT + "defcom17/NSL_KDD/master/KDDTrain%2B_20Percent.txt"
    t = pd.read_csv(get("kdd.txt", url), header=None).sample(6000, random_state=1)
    X = t.iloc[:, :41].copy()
    X.columns = [f"network_{i}" for i in range(1, 42)]
    return numbers(X), (t[41] != "normal").astype(int)


def machines():
    url = GIT + "Wydoinn/Predictive-Maintenance-System/HEAD/data/raw/ai4i2020.csv"
    t = pd.read_csv(get("ai4i2020.csv", url))
    X = t.iloc[:, 2:8].copy()      # leaves out IDs and columns that give the answer away
    X.columns = ["type", "air_temperature", "process_temperature",
                 "rotation_speed", "torque", "tool_wear"]
    return numbers(X), t["Machine failure"]


SOURCES = {
    "Healthcare": (healthcare, ["No diabetes", "Diabetes"], "patients"),
    "Loans": (loans, ["Good loan", "Risky loan"], "applications"),
    "Fraud": (fraud, ["Genuine", "Fraud"], "payments"),
    "Cybersecurity": (intrusion, ["Normal traffic", "Attack"], "connections"),
    "Machines": (machines, ["Working", "Failure"], "machines"),
}


class Monitor:
    def __init__(self, name):
        load, self.words, self.item = SOURCES[name]
        self.name = name
        X, y = load()
        y = y.astype(int)
        # 60% training, 20% to set alarm limits, 20% for testing
        self.train, rest, y_train, y_rest = train_test_split(
            X, y, train_size=0.6, random_state=42, stratify=y)
        self.calib, self.live, self.y_calib, self.y_live = train_test_split(
            rest, y_rest, test_size=0.5, random_state=42, stratify=y_rest)
        self.model = RandomForestClassifier(
            random_state=42, class_weight="balanced").fit(self.train, y_train)
        self.detector = IsolationForest(random_state=42, contamination=0.05).fit(self.train)
        self.importance = dict(zip(X.columns, self.model.feature_importances_))
        # limits come from 60 clean batches: only about 5% of them exceed it
        clean = [self.signals(self.batch("normal", source="calib"))[0] for _ in range(60)]
        self.limits = {k: float(np.quantile([c[k] for c in clean], 0.95))
                       for k in ["rules", "statistics", "ml", "score"]}

    def batch(self, scenario, amount=None, source="live"):
        """200 new records, optionally with a simulated fault."""
        X, y = (self.live, self.y_live) if source == "live" else (self.calib, self.y_calib)
        b = X.sample(200, replace=True)
        labels = y.loc[b.index].to_numpy()
        b = b.reset_index(drop=True)
        std = self.train.std()
        top = sorted(self.importance, key=self.importance.get, reverse=True)
        if scenario == "drift":
            b = b + (0.75 if amount is None else amount) * std
        elif scenario == "key_drift":      # only the two most important columns
            b[top[:2]] = b[top[:2]] + (1.0 if amount is None else amount) * std[top[:2]]
        elif scenario == "broken":
            b.loc[:int(200 * (amount or 0.2)) - 1, top[0]] = np.nan
        elif scenario == "outliers":
            rows = int(200 * (amount or 0.3))
            b.iloc[:rows] = b.iloc[:rows] + 4 * std
        b["target"] = labels
        return b

    def signals(self, batch):
        X = batch[list(self.train.columns)]
        negative = (X < 0) & (self.train.min() >= 0)
        bad = X.isna() | negative
        drift = []
        for col in X.columns:
            new = X[col].dropna()
            if len(new) == 0:
                continue
            old = self.train[col]
            edges = np.unique(np.quantile(old, np.linspace(0, 1, 11)))[1:-1]
            p = np.bincount(np.searchsorted(edges, old), minlength=len(edges) + 1) / len(old)
            q = np.bincount(np.searchsorted(edges, new), minlength=len(edges) + 1) / len(new)
            p, q = np.clip(p, 1e-4, None), np.clip(q, 1e-4, None)
            score = float(np.sum((q - p) * np.log(q / p)))
            if score > 0.1 and ks_2samp(old, new).pvalue < 0.01:
                change = (new.mean() - old.mean()) / (old.std() or 1)
                drift.append({"column": col, "psi": round(score, 2),
                              "change": round(float(change), 2),
                              "importance": round(float(self.importance[col]) * 100, 1)})
        filled = X.fillna(self.train.median())
        s = {"rules": float(bad.any(axis=1).mean()),
             # drift in important columns counts more
             "statistics": float(sum(d["importance"] for d in drift)) / 100,
             "ml": float((self.detector.predict(filled) == -1).mean())}
        # SENTRY risk score, 0 to 100
        s["score"] = 100 * (0.35 * min(s["rules"] / 0.05, 1)
                            + 0.35 * min(s["statistics"] / 0.3, 1)
                            + 0.30 * min(max(s["ml"] - 0.05, 0) / 0.15, 1))
        return s, bad, drift, filled

    def analyze(self, batch, scenario):
        s, bad, drift, filled = self.signals(batch)
        flags = {k: s[k] > self.limits[k] + 1e-9 for k in self.limits}
        risk = round(s["score"], 1)
        status = "HEALTHY"
        if flags["score"]:
            status = "SILENT FAILURE" if risk >= max(30, 2 * self.limits["score"]) else "WARNING"
        drift.sort(key=lambda d: d["psi"] * d["importance"], reverse=True)
        quality = [{"column": c, "missing": int(batch[c].isna().sum()),
                    "negative": int(bad[c].sum() - batch[c].isna().sum())}
                   for c in self.train.columns if bad[c].any()]
        scores = self.detector.decision_function(filled)
        anomalies = [{"row": int(i) + 1, "score": round(float(scores[i]), 3)}
                     for i in np.argsort(scores)[:10] if scores[i] < 0]
        reasons = [f"SENTRY risk score {risk}/100 (alarm above {self.limits['score']:.1f}).",
                   f"Rows with bad values: {s['rules']:.0%}. Unusual rows: {s['ml']:.0%}.",
                   f"Drifted columns: {len(drift)}."]
        predicted = self.model.predict(filled)
        names = [self.words[int(p)] for p in predicted]
        performance = None
        if "target" in batch and batch["target"].isin([0, 1]).all():
            y = batch["target"].astype(int)
            performance = {n: round(float(f(y, predicted)) * 100, 1) for n, f in [
                ("Accuracy", accuracy_score),
                ("Precision", lambda a, b: precision_score(a, b, zero_division=0)),
                ("Recall", lambda a, b: recall_score(a, b, zero_division=0)),
                ("F1", lambda a, b: f1_score(a, b, zero_division=0))]}
        shown = sorted(self.importance, key=self.importance.get, reverse=True)[:5]
        rows = [[i + 1] + ["missing" if pd.isna(batch[c].iloc[i]) else
                           round(float(batch[c].iloc[i]), 2) for c in shown] + [names[i]]
                for i in range(min(10, len(batch)))]
        text = {"HEALTHY": "SAFE: predictions look reliable",
                "WARNING": "CHECK: something is unusual",
                "SILENT FAILURE": "DO NOT TRUST these predictions"}[status]
        return {"dataset": self.name, "scenario": scenario, "status": status,
                "message": f"{text} ({self.item}, risk {risk}/100)",
                "summary": ", ".join(f"{w}: {names.count(w)}" for w in self.words),
                "brokenRules": bool(bad.any().any()), "driftedColumns": len(drift),
                "outlierPercent": round(s["ml"] * 100, 1),
                "confidence": round(float(self.model.predict_proba(filled).max(axis=1).mean()) * 100, 1),
                "heads": ["No."] + [c.replace("_", " ") for c in shown] + ["Prediction"],
                "records": rows, "quality": quality, "drift": drift,
                "anomalies": anomalies, "performance": performance, "reasons": reasons}


np.random.seed(0)
MODELS = {}
for name in SOURCES:
    print("Preparing", name)
    MODELS[name] = Monitor(name)
    for kind in ["normal", "drift"]:
        MODELS[name].batch(kind).to_csv(SAMPLES / f"{name.lower()}_{kind}.csv", index=False)

app = FastAPI()


@app.get("/models")
def models():
    return list(MODELS)


@app.get("/check/{scenario}")
def check(scenario: str, dataset: str = "Healthcare"):
    if dataset not in MODELS or scenario not in ("normal", "drift", "broken", "outliers"):
        raise HTTPException(404, "Unknown model or test")
    return MODELS[dataset].analyze(MODELS[dataset].batch(scenario), scenario)


@app.post("/check-csv")
async def check_csv(request: Request):
    try:
        raw = pd.read_csv(StringIO((await request.body()).decode("utf-8-sig")))
    except Exception:
        raise HTTPException(400, "This is not a readable CSV file")
    for monitor in MODELS.values():
        columns = list(monitor.train.columns)
        if set(columns) <= set(raw.columns):
            if len(raw) < 100:
                raise HTTPException(400, "Need at least 100 rows")
            batch = raw[columns].apply(pd.to_numeric, errors="coerce")
            batch = batch.replace([np.inf, -np.inf], np.nan)
            if "target" in raw:
                batch["target"] = raw["target"]
            return monitor.analyze(batch, "upload")
    raise HTTPException(400, "These columns do not match any of the five models")