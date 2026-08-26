# Diabetes Risk Prediction

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-diabetes.txt
```

Đặt `diabetes.csv` cùng thư mục với notebook, sau đó chạy toàn bộ `Diabetes_Prediction.ipynb` từ trên xuống. Notebook thực hiện train/test split có phân tầng, baseline, năm họ mô hình, ba thí nghiệm có kiểm soát, lưu pipeline vào `diabetes.sav` và chạy ba ca demo.

## Chạy ứng dụng

```powershell
python diabetes_app.py
```

- Web: `http://127.0.0.1:8080`
- Health check: `GET /health`
- Dự đoán: `POST /diabetes/v1/predict`
- Ontology Knowledge Graph: `GET /diabetes/v1/knowledge/catalog`

Kết quả dự đoán gồm xác suất riêng cho hai lớp, mức nguy cơ, khuyến nghị an toàn và `knowledge_graph` dạng `nodes`/`edges`. Graph liên kết hồ sơ, ba chỉ số đầu vào, dự đoán, nguy cơ và hành động gợi ý mà không cần cài Neo4j hay thư viện graph ở runtime.

Ứng dụng chỉ phục vụ mục đích học tập và sàng lọc minh họa, không phải công cụ chẩn đoán y khoa.

## Chạy và deploy từ notebook

Cuối `Diabetes_Prediction.ipynb` có hai chế độ:

- **Khởi chạy Web App ngay trong notebook:** mở server local/Colab trên cổng 8080 và hiển thị giao diện trong cell.
- **Deploy commit mới nhất lên Render:** gọi Deploy Hook sau khi service đã được tạo lần đầu từ `render.yaml` ở thư mục gốc.

Hướng dẫn Render cho cả hai ứng dụng nằm trong `../RENDER_DEPLOYMENT.md`.
