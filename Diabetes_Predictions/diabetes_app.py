from pathlib import Path
import os
import pickle

import pandas as pd
from flask import Flask, jsonify, request, send_file

from knowledge_graph import DIABETES_ONTOLOGY, build_diabetes_knowledge_graph


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "diabetes.sav"
WEB_PAGE_PATH = BASE_DIR / "diabetes_index.html"
FEATURES = ["Glucose", "BMI", "Age"]

app = Flask(__name__)


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Không tìm thấy diabetes.sav. Hãy chạy các cell huấn luyện và lưu "
            "mô hình trong Diabetes_Prediction.ipynb trước khi khởi động ứng dụng."
        )

    with MODEL_PATH.open("rb") as model_file:
        return pickle.load(model_file)


model = load_model()


def parse_features(payload):
    try:
        values = {
            "Glucose": float(payload["Glucose"]),
            "BMI": float(payload["BMI"]),
            "Age": float(payload["Age"]),
        }
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Glucose, BMI và Age phải là số hợp lệ.") from error

    if not 1 <= values["Glucose"] <= 300:
        raise ValueError("Glucose phải nằm trong khoảng 1–300 mg/dL.")
    if not 1 <= values["BMI"] <= 100:
        raise ValueError("BMI phải nằm trong khoảng 1–100 kg/m².")
    if not 1 <= values["Age"] <= 120:
        raise ValueError("Tuổi phải nằm trong khoảng 1–120.")

    return values


@app.get("/")
def home():
    return send_file(WEB_PAGE_PATH)


@app.get("/health")
def health():
    return jsonify(
        {
            "service": "diabetes-predictor",
            "status": "ok",
            "capabilities": ["prediction", "knowledge_graph"],
        }
    )


@app.get("/diabetes/v1/knowledge/catalog")
def knowledge_catalog():
    """Công bố ontology để Web/Mobile có thể đọc cấu trúc Knowledge Graph."""
    return jsonify({"ontology": DIABETES_ONTOLOGY})


@app.post("/diabetes/v1/predict")
def predict():
    payload = request.get_json(silent=True) or request.form

    try:
        values = parse_features(payload)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    sample = pd.DataFrame([values], columns=FEATURES)
    prediction = int(model.predict(sample)[0])
    probabilities = model.predict_proba(sample)[0]
    classes = list(model.classes_)
    if 0 not in classes or 1 not in classes:
        return jsonify({"error": "Mô hình không cung cấp đủ hai lớp 0 và 1."}), 500

    healthy_probability = float(probabilities[classes.index(0)] * 100)
    diabetes_probability = float(probabilities[classes.index(1)] * 100)
    confidence = (
        diabetes_probability if prediction == 1 else healthy_probability
    )
    label = (
        "Có nguy cơ tiểu đường"
        if prediction == 1
        else "Không có nguy cơ tiểu đường"
    )
    kg_result = build_diabetes_knowledge_graph(
        patient_data=values,
        prediction=prediction,
        diabetes_probability=diabetes_probability,
        model_name=type(model.named_steps["model"]).__name__,
    )

    return jsonify(
        {
            "confidence": f"{confidence:.2f}",
            "diabetes_probability": round(diabetes_probability, 2),
            "healthy_probability": round(healthy_probability, 2),
            "label": label,
            "prediction": prediction,
            "risk": kg_result["risk"],
            "recommendations": kg_result["recommendations"],
            "knowledge_graph": kg_result["graph"],
            "medical_disclaimer": kg_result["disclaimer"],
        }
    )


if __name__ == "__main__":
    # Render cấp cổng qua biến môi trường PORT; khi chạy local vẫn dùng cổng 8080.
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
