import os
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.utils.class_weight import compute_class_weight
from sklearn.dummy import DummyClassifier
import numpy as np

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Fake Postings.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)

print(f"📂 Loading dataset: {DATA_PATH}")
df = pd.read_csv(DATA_PATH)

if "fraudulent" not in df.columns:
    raise ValueError("❌ 'fraudulent' column not found in dataset!")

print("📊 Class distribution:")
print(df["fraudulent"].value_counts())

# Build text features
df["text"] = (
    df["title"].fillna("") + " " +
    df["company_profile"].fillna("") + " " +
    df["description"].fillna("") + " " +
    df["requirements"].fillna("") + " " +
    df["benefits"].fillna("")
)

X = df["text"]
y = df["fraudulent"]

# TF-IDF vectorizer
vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)

# Check number of classes
if len(y.unique()) < 2:
    print("⚠️ Only one class found. Using DummyClassifier (always predicts this class).")
    clf = DummyClassifier(strategy="most_frequent")
    clf.fit(X, y)

    # Save model and vectorizer
    joblib.dump(clf, os.path.join(MODEL_DIR, "fake_job_model.pkl"))
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))
    print("✅ Dummy model saved (only one class present).")
else:
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Compute class weights
    class_weights = compute_class_weight(class_weight='balanced', classes=np.unique(y_train), y=y_train)
    class_weight_dict = {k: v for k, v in zip(np.unique(y_train), class_weights)}
    print("⚖️ Class weights:", class_weight_dict)

    # Build pipeline
    pipeline = Pipeline([
        ("tfidf", vectorizer),
        ("clf", LogisticRegression(max_iter=500, class_weight=class_weight_dict, solver='liblinear'))
    ])

    print("⚡ Training model...")
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    print("📈 Classification Report:")
    print(classification_report(y_test, y_pred))

    # Save model and vectorizer
    joblib.dump(pipeline, os.path.join(MODEL_DIR, "fake_job_model.pkl"))
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))
    print("✅ Model and vectorizer saved.")
