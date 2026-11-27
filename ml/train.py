import numpy as np
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

from ml.anomaly_detection import AnomalyDetector

# Reproducible dataset
np.random.seed(42)

# Generate normal system behaviour
cpu = np.random.normal(25, 8, 500)
memory = np.random.normal(40, 10, 500)
disk = np.random.normal(35, 8, 500)
network = np.random.normal(120, 30, 500)

# Keep values within realistic ranges
cpu = np.clip(cpu, 2, 65)
memory = np.clip(memory, 10, 75)
disk = np.clip(disk, 5, 70)
network = np.clip(network, 10, 250)

normal_data = np.column_stack([
    cpu, memory, disk, network
])

# Generate separate synthetic abnormal test samples
abnormal_data = np.column_stack([
    np.random.uniform(85, 100, 50),
    np.random.uniform(85, 100, 50),
    np.random.uniform(85, 100, 50),
    np.random.uniform(400, 900, 50)
])

# Split normal data for training and testing
X_train, X_test_normal = train_test_split(
    normal_data,
    test_size=0.2,
    random_state=42
)

# Combine normal and abnormal test samples
X_test = np.vstack([
    X_test_normal,
    abnormal_data
])

y_test = np.concatenate([
    np.ones(len(X_test_normal)),
    -np.ones(len(abnormal_data))
])

# Train model
detector = AnomalyDetector()
detector.train(X_train)

# Evaluate model
predictions = detector.model.predict(X_test)

print("\nMODEL EVALUATION")
print("=" * 45)

print(classification_report(
    y_test,
    predictions,
    labels=[1, -1],
    target_names=["Normal", "Anomaly"],
    zero_division=0
))

# Save trained model
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "anomaly_model.pkl"

joblib.dump(detector, MODEL_PATH)

print("Model trained successfully!")
print(f"Model saved at: {MODEL_PATH}")