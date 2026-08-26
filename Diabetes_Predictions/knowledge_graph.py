"""Knowledge Graph cho kết quả sàng lọc nguy cơ tiểu đường.

Module này chỉ tạo lớp giải thích ngữ nghĩa trên kết quả mô hình; nó không thay
thế chẩn đoán, chỉ định xét nghiệm hoặc tư vấn của nhân viên y tế.
"""

from typing import Any


DIABETES_ONTOLOGY = {
    "entity_types": [
        "PatientProfile",
        "Biomarker",
        "Prediction",
        "RiskCondition",
        "CareAction",
    ],
    "relations": [
        "HAS_MEASUREMENT",
        "ASSESSED_BY",
        "INDICATES_RISK_OF",
        "SUGGESTS_ACTION",
    ],
    "risk_bands": {
        "low": "Xác suất dưới 35%",
        "moderate": "Xác suất từ 35% đến dưới 65%",
        "high": "Xác suất từ 65% trở lên",
    },
}


CARE_ACTIONS = {
    "low": [
        {
            "id": "action_healthy_habits",
            "title": "Duy trì thói quen lành mạnh",
            "description": "Duy trì vận động, dinh dưỡng cân bằng và kiểm tra sức khỏe định kỳ.",
        }
    ],
    "moderate": [
        {
            "id": "action_monitor",
            "title": "Theo dõi chỉ số",
            "description": "Ghi nhận đường huyết và trao đổi với nhân viên y tế về thời điểm kiểm tra lại.",
        },
        {
            "id": "action_lifestyle",
            "title": "Rà soát lối sống",
            "description": "Ưu tiên vận động phù hợp và chế độ ăn theo hướng dẫn chuyên môn.",
        },
    ],
    "high": [
        {
            "id": "action_clinician",
            "title": "Trao đổi với bác sĩ",
            "description": "Sắp xếp đánh giá chuyên môn và xét nghiệm xác nhận theo chỉ định của bác sĩ.",
        },
        {
            "id": "action_no_self_medication",
            "title": "Không tự dùng thuốc",
            "description": "Không tự chẩn đoán hoặc dùng thuốc chỉ dựa trên kết quả của mô hình.",
        },
    ],
}


def _risk_band(diabetes_probability: float) -> tuple[str, str, str]:
    """Trả về mã, nhãn và màu của mức nguy cơ từ xác suất lớp dương tính."""
    if diabetes_probability >= 65.0:
        return "high", "Nguy cơ cao", "#dc2626"
    if diabetes_probability >= 35.0:
        return "moderate", "Cần theo dõi", "#d97706"
    return "low", "Nguy cơ thấp", "#16a34a"


def build_diabetes_knowledge_graph(
    patient_data: dict[str, Any],
    prediction: int,
    diabetes_probability: float,
    model_name: str,
) -> dict[str, Any]:
    """Tạo graph giải thích hồ sơ, dự đoán, yếu tố đầu vào và hành động gợi ý."""
    probability = max(0.0, min(100.0, float(diabetes_probability)))
    risk_code, risk_label, risk_color = _risk_band(probability)
    glucose = float(patient_data["Glucose"])
    bmi = float(patient_data["BMI"])
    age = float(patient_data["Age"])

    nodes = [
        {
            "id": "patient",
            "label": f"Hồ sơ {age:g} tuổi",
            "group": "PatientProfile",
            "details": {"Glucose": glucose, "BMI": bmi, "Age": age},
        },
        {
            "id": "prediction",
            "label": f"{risk_label} ({probability:.2f}%)",
            "group": "Prediction",
            "color": risk_color,
            "details": {"model": model_name, "prediction": int(prediction)},
        },
        {
            "id": "glucose",
            "label": f"Glucose: {glucose:g} mg/dL",
            "group": "Biomarker",
        },
        {
            "id": "bmi",
            "label": f"BMI: {bmi:g} kg/m²",
            "group": "Biomarker",
        },
        {
            "id": "age",
            "label": f"Tuổi: {age:g}",
            "group": "Biomarker",
        },
        {
            "id": "diabetes_risk",
            "label": "Nguy cơ đái tháo đường type 2",
            "group": "RiskCondition",
        },
    ]
    edges = [
        {"source": "patient", "target": "prediction", "relation": "ASSESSED_BY"},
        {"source": "patient", "target": "glucose", "relation": "HAS_MEASUREMENT"},
        {"source": "patient", "target": "bmi", "relation": "HAS_MEASUREMENT"},
        {"source": "patient", "target": "age", "relation": "HAS_MEASUREMENT"},
        {
            "source": "prediction",
            "target": "diabetes_risk",
            "relation": "INDICATES_RISK_OF",
        },
    ]

    recommendations = CARE_ACTIONS[risk_code]
    for action in recommendations:
        nodes.append(
            {
                "id": action["id"],
                "label": action["title"],
                "group": "CareAction",
                "details": action["description"],
            }
        )
        edges.append(
            {
                "source": "prediction",
                "target": action["id"],
                "relation": "SUGGESTS_ACTION",
            }
        )

    return {
        "graph": {"nodes": nodes, "edges": edges},
        "risk": {
            "code": risk_code,
            "label": risk_label,
            "diabetes_probability": round(probability, 2),
        },
        "recommendations": recommendations,
        "disclaimer": (
            "Kết quả chỉ phục vụ học tập và sàng lọc minh họa; không phải chẩn đoán "
            "y khoa và không được dùng để tự điều trị."
        ),
    }
