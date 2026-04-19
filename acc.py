import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib

# ===============================
# PATHS
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Fake Postings.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "fake_job_model.pkl")

print("Loading dataset...")
df = pd.read_csv(DATA_PATH)

# ===============================
# TEXT FEATURE CREATION
# ===============================
df["text"] = (
    df["title"].fillna("") + " " +
    df["company_profile"].fillna("") + " " +
    df["description"].fillna("") + " " +
    df["requirements"].fillna("") + " " +
    df["benefits"].fillna("")
)

X = df["text"]
y = df["fraudulent"]

# ===============================
# TRAIN TEST SPLIT
# ===============================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ===============================
# LOAD TRAINED MODEL
# ===============================
print("Loading trained model...")
model = joblib.load(MODEL_PATH)

# ===============================
# PREDICTIONS
# ===============================
y_pred = model.predict(X_test)

# ===============================
# METRICS CALCULATION
# ===============================
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("Model Performance")
print("Accuracy :", accuracy)
print("Precision:", precision)
print("Recall   :", recall)
print("F1 Score :", f1)

# ===============================
# GRAPH PLOT
# ===============================
metrics = ["Accuracy", "Precision", "Recall", "F1 Score"]
scores = [accuracy, precision, recall, f1]

plt.figure(figsize=(8,5))
bars = plt.bar(metrics, scores)

plt.ylim(0,1)
plt.title("Performance Metrics of Fake Job Detection Model")
plt.ylabel("Score")

# Add score values above bars
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 0.02, round(yval,2),
             ha='center', fontsize=11)

plt.tight_layout()

# Save figure
plt.savefig("model_performance_metrics.png", dpi=300)

plt.show()

print("Graph saved as model_performance_metrics.png")