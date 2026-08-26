# House Price Prediction

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-house.txt
```

Đặt `vietnam_housing_dataset.csv` cùng thư mục với notebook, sau đó chạy toàn bộ `House_Price_Prediction.ipynb` từ trên xuống. Notebook thực hiện train/test split, baseline, so sánh năm mô hình, ba thí nghiệm có kiểm soát, lưu `house_price_model.joblib` và chạy ba ca demo.

## Chạy ứng dụng

```powershell
python house_predictions_app.py
```

- Web: `http://127.0.0.1:8000`
- Health check: `GET /health`
- Dự đoán: `POST /predict`
- Ontology Knowledge Graph: `GET /knowledge/catalog`

Kết quả `/predict` có thêm `knowledge_graph`, đơn giá ước tính, bối cảnh vị trí và kịch bản vay minh họa. Vị trí chỉ thuộc lớp giải thích, không được mô tả sai là đặc trưng của model hiện tại. Graph dùng JSON `nodes`/`edges`, vì vậy Web/Mobile có thể dùng trực tiếp mà không cần Neo4j ở runtime.

Luồng triển khai chi tiết nằm trong `DEPLOYMENT.md`.

## Chạy và deploy từ notebook

Cuối `House_Price_Prediction.ipynb` có hai chế độ:

- **Khởi chạy Web App ngay trong notebook:** mở server local/Colab trên cổng 8000 và hiển thị giao diện trong cell.
- **Deploy commit mới nhất lên Render:** gọi Deploy Hook sau khi service đã được tạo lần đầu từ `render.yaml` ở thư mục gốc.

Hướng dẫn Render cho cả hai ứng dụng nằm trong `../RENDER_DEPLOYMENT.md`.
