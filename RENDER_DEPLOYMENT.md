# Triển khai hai ứng dụng lên Render

Tệp `render.yaml` ở thư mục gốc khai báo hai Web Service độc lập:

- `diabetes-predictions`, chạy mã trong `Diabetes_Predictions`.
- `house-price-predictions`, chạy mã trong `House_Price_Predictions`.

## Thiết lập lần đầu

1. Commit và push toàn bộ workspace lên GitHub hoặc GitLab.
2. Trên Render, chọn **New → Blueprint** và kết nối repository đó.
3. Render đọc `render.yaml`, cài dependency production tối giản từ `requirements-render.txt`, khởi chạy Gunicorn và kiểm tra `/health`.
4. Trong phần **Settings** của từng service, tạo Deploy Hook và giữ URL này bí mật.

## Deploy từ notebook

Cuối mỗi notebook có cell **Deploy commit mới nhất lên Render**. Cell đọc Deploy Hook từ biến môi trường hoặc yêu cầu nhập kín bằng `getpass`:

- Diabetes: `RENDER_DIABETES_DEPLOY_HOOK`
- House Price: `RENDER_HOUSE_DEPLOY_HOOK`

Deploy Hook chỉ triển khai commit đã được push lên repository. Thay đổi chỉ mới lưu trên máy hoặc trong notebook sẽ chưa được gửi lên Render.

Cell **Khởi chạy Web App ngay trong notebook** là chế độ chạy local/Colab và chỉ tồn tại khi kernel còn hoạt động. Cell Deploy Hook là chế độ triển khai thật lên Render.
