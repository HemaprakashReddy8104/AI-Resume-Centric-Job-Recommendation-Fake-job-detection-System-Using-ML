import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer

# ----------------------------
# Paths
# ----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Fake Postings.csv")

MODEL_PATH = os.path.join(BASE_DIR, "models", "fake_job_model.pkl")
VECT_PATH = os.path.join(BASE_DIR, "models", "tfidf_vectorizer.pkl")

if not os.path.exists(MODEL_PATH):
    MODEL_PATH = os.path.join(BASE_DIR, "fake_job_model.pkl")

if not os.path.exists(VECT_PATH):
    VECT_PATH = os.path.join(BASE_DIR, "tfidf_vectorizer.pkl")

# ----------------------------
# Load dataset
# ----------------------------
df = pd.read_csv(DATA_PATH)
df["text"] = (
    df["title"].fillna("") + " " +
    df["company_profile"].fillna("") + " " +
    df["description"].fillna("") + " " +
    df["requirements"].fillna("") + " " +
    df["benefits"].fillna("")
)
X = df["text"]
y = df["fraudulent"]

# ----------------------------
# Split data
# ----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ----------------------------
# Load model & vectorizer
# ----------------------------
print(f"✅ Loading model from: {MODEL_PATH}")
model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECT_PATH)

# ----------------------------
# Check if vectorizer is fitted
# ----------------------------
try:
    X_test_vec = vectorizer.transform(X_test)
except Exception as e:
    print("⚠️ Vectorizer not fitted, refitting now...")
    vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
    vectorizer.fit(X_train)
    X_test_vec = vectorizer.transform(X_test)

# ----------------------------
# Predict & Evaluate
# ----------------------------
y_pred = model.predict(X_test_vec)
accuracy = accuracy_score(y_test, y_pred) * 100

# ----------------------------
# Display Accuracy
# ----------------------------
print(f"✅ Proposed Model Accuracy: {accuracy:.2f}%")

# ----------------------------
# Plot Pie Chart
# ----------------------------
existing_accuracy = 85.0
proposed_accuracy = round(accuracy, 2)

labels = [f"Existing Method ({existing_accuracy}%)", f"Proposed Method ({proposed_accuracy}%)"]
sizes = [existing_accuracy, proposed_accuracy]
explode = (0.05, 0.1)

plt.figure(figsize=(7, 6))
plt.pie(
    sizes,
    explode=explode,
    labels=labels,
    autopct="%1.1f%%",
    startangle=120,
    shadow=True
)

plt.title("📊 Accuracy Comparison: Existing vs Proposed System", fontsize=13, fontweight='bold')
plt.axis("equal")
plt.tight_layout()
plt.show()
