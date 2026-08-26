# Triển khai Web và Mobile

## 1. Chạy Web/API Flask

Từ thư mục `House_Price_Predictions`, chạy:

```powershell
python house_predictions_app.py
```

Các địa chỉ sử dụng:

- Giao diện Web: `http://127.0.0.1:8000`
- Kiểm tra server: `GET http://127.0.0.1:8000/health`
- Dự đoán: `POST http://127.0.0.1:8000/predict`

Ví dụ payload cho `/predict`:

```json
{
  "Area": 60,
  "Frontage": 5,
  "Access Road": 6,
  "Floors": 3,
  "Bedrooms": 3,
  "Bathrooms": 2,
  "House direction": "Đông - Nam",
  "Balcony direction": "Đông - Nam",
  "Legal status": "Have certificate",
  "Furniture state": "Full",
  "City": "Hà Nội",
  "District": "Cầu Giấy",
  "Ward": "Dịch Vọng"
}
```

Ba trường vị trí chỉ dùng để tạo Knowledge Graph và không đi vào model dự đoán hiện tại. Response có `knowledge_graph`, `valuation_insights` và `financing_scenario`. Các khoảng cách tiện ích chưa được suy diễn khi chưa có tọa độ thực tế; kịch bản vay chỉ là phép tính minh họa.

## 2. Gọi API từ Android

Sao chép `mobile/HousePriceApi.kt` vào ứng dụng Android và thêm quyền Internet vào `AndroidManifest.xml`:

```xml
<uses-permission android:name="android.permission.INTERNET" />
```

Khi thử nghiệm bằng API HTTP trong mạng nội bộ, cho phép cleartext traffic trong thẻ `<application>` (chỉ dùng khi phát triển):

```xml
<application android:usesCleartextTraffic="true" ...>
```

Không gọi mạng trên UI thread. Ví dụ sử dụng Kotlin coroutine:

```kotlin
lifecycleScope.launch {
    val price = withContext(Dispatchers.IO) {
        HousePriceApi.predict(
            HouseInput(
                area = 60.0,
                frontage = 5.0,
                accessRoad = 6.0,
                floors = 3.0,
                bedrooms = 3.0,
                bathrooms = 2.0,
                houseDirection = "Đông - Nam",
                balconyDirection = "Đông - Nam",
                legalStatus = "Have certificate",
                furnitureState = "Full",
            )
        )
    }
    priceTextView.text = "$price tỷ VNĐ"
}
```

Khi cần hiện số node/cạnh của Knowledge Graph và khoản trả góp minh họa, gọi `HousePriceApi.predictDetails(...)`; hàm `predict(...)` cũ vẫn trả về `Double` để không làm hỏng mã Mobile hiện có.

Android Emulator dùng `http://10.0.2.2:8000`. Thiết bị thật phải dùng IP LAN của máy chạy Flask và hai thiết bị phải cùng mạng. Khi phát hành, deploy Flask lên một máy chủ HTTPS, thay `PREDICT_URL` bằng URL thật và bỏ cấu hình cleartext.

## 3. Luồng dữ liệu

`Web/Mobile → POST /predict → điền missing value → LabelEncoder → StandardScaler → model tốt nhất → định giá → Knowledge Graph → JSON response`

## 4. Chạy trong notebook và deploy Render

Cuối `House_Price_Prediction.ipynb` có cell chạy Flask thật ở tiến trình nền, kiểm tra `/health` và hiển thị Web App ngay trong notebook. Server local này dừng khi kernel dừng.

Để có URL HTTPS hoạt động độc lập với notebook, dùng `render.yaml` và hướng dẫn trong `../RENDER_DEPLOYMENT.md`. Sau lần thiết lập đầu tiên, cell Render Deploy Hook ở cuối notebook có thể kích hoạt triển khai commit mới nhất đã được push.
