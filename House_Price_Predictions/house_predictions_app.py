from pathlib import Path
import os

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

from knowledge_graph import PROPERTY_ONTOLOGY, build_housing_knowledge_graph


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "house_price_model.joblib"

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

model_bundle = joblib.load(MODEL_PATH)
model = model_bundle["model"]
scaler = model_bundle["scaler"]
feature_names = model_bundle["feature_names"]
numeric_medians = model_bundle["numeric_medians"]
categorical_modes = model_bundle["categorical_modes"]
label_encoders = model_bundle["label_encoders"]
model_name = model_bundle["model_name"]

# Giới hạn miền đầu vào giúp chặn các giá trị vô lý trước khi đưa vào mô hình.
NUMERIC_LIMITS = {
    "Area": (1, 10_000),
    "Frontage": (0.1, 1_000),
    "Access Road": (0.1, 1_000),
    "Floors": (1, 100),
    "Bedrooms": (1, 100),
    "Bathrooms": (1, 100),
}


def prepare_features(data):
    values = {}

    for column, median in numeric_medians.items():
        raw_value = data.get(column, median)
        try:
            value = float(raw_value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column} phải là một số hợp lệ") from exc
        if not np.isfinite(value):
            raise ValueError(f"{column} phải là một số hữu hạn")
        lower_bound, upper_bound = NUMERIC_LIMITS[column]
        if not lower_bound <= value <= upper_bound:
            raise ValueError(
                f"{column} phải nằm trong khoảng {lower_bound:g}–{upper_bound:g}"
            )
        values[column] = value

    for column, encoder in label_encoders.items():
        fallback = str(categorical_modes[column])
        value = str(data.get(column, fallback))
        if value not in encoder.classes_:
            value = fallback
        values[column] = float(encoder.transform([value])[0])

    feature_frame = pd.DataFrame(
        [[values[column] for column in feature_names]],
        columns=feature_names,
    )
    return scaler.transform(feature_frame)


@app.get("/")
def index():
    return render_template("index.html", model_name=model_name)


@app.get("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "service": "house-price-predictor",
            "model": model_name,
            "capabilities": ["prediction", "knowledge_graph", "financing_scenario"],
        }
    )


@app.get("/knowledge/catalog")
def knowledge_catalog():
    """Công bố ontology cho Web/Mobile mà không phụ thuộc thư viện graph ngoài."""
    return jsonify({"ontology": PROPERTY_ONTOLOGY})


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Dữ liệu gửi lên phải là JSON object"}), 400

    try:
        features = prepare_features(data)
        predicted_price = float(model.predict(features)[0])
        if not np.isfinite(predicted_price) or predicted_price <= 0:
            raise RuntimeError("Mô hình trả về mức giá không hợp lệ")
        knowledge_data = {**numeric_medians, **categorical_modes, **data}
        kg_result = build_housing_knowledge_graph(
            property_data=knowledge_data,
            predicted_price=predicted_price,
            model_name=model_name,
        )
        return jsonify(
            {
                "success": True,
                "price": round(predicted_price, 2),
                "unit": "tỷ VNĐ",
                "model": model_name,
                "valuation_insights": kg_result["valuation_insights"],
                "financing_scenario": kg_result["financing_scenario"],
                "knowledge_graph": kg_result["graph"],
                "financial_disclaimer": kg_result["disclaimer"],
            }
        )
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"success": False, "error": "Không thể thực hiện dự đoán"}), 500


if __name__ == "__main__":
    # Render cấp cổng qua biến môi trường PORT; khi chạy local vẫn dùng cổng 8000.
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
