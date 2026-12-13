from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_csv(Path(__file__).with_name("diabetes.csv"))

# PatientID is an identifier (105 IDs collide across different patients), not a predictor.
df = df.drop(columns="PatientID").drop_duplicates().dropna()
X, y = df.drop(columns="Diabetic"), df["Diabetic"]

# Stratify to keep the 2:1 non-diabetic/diabetic ratio in both splits.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)

models = {
    # Features range from ~0.08 (DiabetesPedigree) to ~800 (SerumInsulin), so scale for distance/gradient models.
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)),
    "K-Nearest Neighbors": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
    "Random Forest": RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42),
}

baseline = y_test.value_counts(normalize=True).max()
print(f"Baseline (always predict majority class): {baseline:.3f}\n")

for name, model in models.items():
    pred = model.fit(X_train, y_train).predict(X_test)
    acc, f1 = accuracy_score(y_test, pred), f1_score(y_test, pred)
    print(f"=== {name} ===  accuracy={acc:.3f}  F1={f1:.3f}")
    print(confusion_matrix(y_test, pred))
    print(classification_report(y_test, pred, digits=3))

    assert acc > baseline, f"{name} is no better than guessing the majority class"
    assert f1 > 0.6, f"{name} F1 too low: {f1:.3f}"

print("All accuracy tests passed.")
