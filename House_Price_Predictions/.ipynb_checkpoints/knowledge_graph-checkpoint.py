"""Knowledge Graph cho định giá nhà, bối cảnh vị trí và tài chính minh họa."""

import math
from typing import Any


PROPERTY_ONTOLOGY = {
    "entity_types": [
        "Property",
        "Location",
        "Valuation",
        "AmenityCategory",
        "FinancingScenario",
    ],
    "relations": [
        "LOCATED_IN",
        "VALUED_BY",
        "HAS_CONTEXT",
        "HAS_FINANCING_SCENARIO",
    ],
    "amenity_categories": ["Giáo dục", "Y tế", "Giao thông", "Mua sắm", "Cây xanh"],
}


def calculate_financing_scenario(
    price_billion: float,
    loan_to_value_pct: float = 70.0,
    annual_rate_pct: float = 8.0,
    tenure_years: int = 20,
) -> dict[str, Any]:
    """Tính khoản trả đều hằng tháng theo các giả định minh họa, không phải báo giá vay."""
    price = float(price_billion)
    if not math.isfinite(price) or price <= 0:
        raise ValueError("Giá nhà phải là số dương hữu hạn")

    principal_billion = price * loan_to_value_pct / 100.0
    monthly_rate = annual_rate_pct / 100.0 / 12.0
    number_of_months = tenure_years * 12
    principal_million = principal_billion * 1_000.0
    if monthly_rate == 0:
        monthly_payment_million = principal_million / number_of_months
    else:
        growth = (1.0 + monthly_rate) ** number_of_months
        monthly_payment_million = principal_million * monthly_rate * growth / (growth - 1.0)

    return {
        "assumption": "Kịch bản minh họa, không phải đề nghị tín dụng",
        "loan_to_value_pct": loan_to_value_pct,
        "annual_rate_pct": annual_rate_pct,
        "tenure_years": tenure_years,
        "loan_amount_billion": round(principal_billion, 2),
        "initial_equity_billion": round(price - principal_billion, 2),
        "estimated_monthly_payment_million": round(monthly_payment_million, 2),
    }


def build_housing_knowledge_graph(
    property_data: dict[str, Any],
    predicted_price: float,
    model_name: str,
) -> dict[str, Any]:
    """Liên kết bất động sản, vị trí, định giá, bối cảnh tiện ích và tài chính."""
    price = float(predicted_price)
    area = float(property_data["Area"])
    floors = float(property_data["Floors"])
    city = str(property_data.get("City") or "Chưa cung cấp").strip()
    district = str(property_data.get("District") or "Chưa cung cấp").strip()
    ward = str(property_data.get("Ward") or "Chưa cung cấp").strip()
    price_per_square_meter = price * 1_000.0 / area
    financing = calculate_financing_scenario(price)

    nodes = [
        {
            "id": "property",
            "label": f"Nhà {area:g} m², {floors:g} tầng",
            "group": "Property",
            "details": {
                "area_m2": area,
                "floors": floors,
                "bedrooms": float(property_data["Bedrooms"]),
                "bathrooms": float(property_data["Bathrooms"]),
                "legal_status": str(property_data.get("Legal status", "Chưa cung cấp")),
            },
        },
        {
            "id": "location",
            "label": f"{ward}, {district}, {city}",
            "group": "Location",
            "details": "Vị trí chỉ dùng cho lớp giải thích, không phải đặc trưng của model hiện tại.",
        },
        {
            "id": "valuation",
            "label": f"Định giá AI: {price:.2f} tỷ VNĐ",
            "group": "Valuation",
            "details": {
                "model": model_name,
                "price_per_square_meter_million": round(price_per_square_meter, 2),
            },
        },
        {
            "id": "financing",
            "label": f"Vay minh họa: {financing['loan_amount_billion']:.2f} tỷ VNĐ",
            "group": "FinancingScenario",
            "details": financing,
        },
    ]
    edges = [
        {"source": "property", "target": "location", "relation": "LOCATED_IN"},
        {"source": "property", "target": "valuation", "relation": "VALUED_BY"},
        {
            "source": "valuation",
            "target": "financing",
            "relation": "HAS_FINANCING_SCENARIO",
        },
    ]

    # Không gắn khoảng cách giả khi chưa có tọa độ; chỉ biểu diễn các nhóm cần kiểm tra.
    for index, category in enumerate(PROPERTY_ONTOLOGY["amenity_categories"]):
        node_id = f"amenity_{index}"
        nodes.append(
            {
                "id": node_id,
                "label": category,
                "group": "AmenityCategory",
                "details": "Cần xác minh bằng địa chỉ hoặc tọa độ thực tế.",
            }
        )
        edges.append(
            {"source": "location", "target": node_id, "relation": "HAS_CONTEXT"}
        )

    return {
        "graph": {"nodes": nodes, "edges": edges},
        "valuation_insights": {
            "price_per_square_meter_million": round(price_per_square_meter, 2),
            "model_features": [
                "Diện tích",
                "Mặt tiền",
                "Đường vào",
                "Số tầng",
                "Phòng ngủ",
                "Phòng tắm",
                "Hướng nhà",
                "Hướng ban công",
                "Pháp lý",
                "Nội thất",
            ],
            "location_used_by_model": False,
        },
        "financing_scenario": financing,
        "disclaimer": (
            "Giá dự đoán không thay thế chứng thư thẩm định. Tiện ích chưa có khoảng cách "
            "thực tế và kịch bản vay không phải đề nghị tín dụng của ngân hàng."
        ),
    }
