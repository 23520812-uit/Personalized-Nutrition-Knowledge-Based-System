# 🥗 Hệ thống Tư vấn Dinh dưỡng | Nutrition Expert System

Hệ thống chuyên gia tư vấn dinh dưỡng cá nhân hóa dựa trên **Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016** (Vietnamese RNI 2016).

## 📋 Tính năng chính

- ✅ **Tính toán năng lượng cá nhân hóa**: BMR, PAL, TEE với điều chỉnh sinh lý
- ✅ **Phân bổ chất đa lượng**: Protein, Lipid, Glucid với slider tương tác và ngưỡng giới hạn từ KB
- ✅ **Vi chất dinh dưỡng đầy đủ**: Vitamin, Khoáng chất, Axit amin, Chất xơ, Nước
- ✅ **Sắt & Kẽm thông minh**: Hiển thị TẤT CẢ mức hấp thu với mô tả chi tiết
- ✅ **Xử lý kinh nguyệt**: Tự động điều chỉnh nhu cầu sắt theo độ tuổi và tình trạng sinh lý
- ✅ **Suy luận có thể giải thích**: Hiển thị từng bước tính toán chi tiết
- ✅ **Hỗ trợ Dark/Light theme**: Giao diện tương thích cả 2 chế độ

## 🚀 Bắt đầu nhanh

### Yêu cầu hệ thống

- Python 3.8+
- Conda environment `cs227` (khuyến nghị)

### Cài đặt

1. **Clone repository**:
   ```bash
   cd "D:\Personal\Documents\UIT\CS_\CS217\Đồ án"
   ```

2. **Kích hoạt môi trường conda**:
   ```bash
   conda activate cs227
   ```

3. **Cài đặt dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Chạy ứng dụng**:
   ```bash
   streamlit run app.py
   ```

5. **Mở trình duyệt**: Truy cập `http://localhost:8501`

## 📁 Cấu trúc dự án

```
Đồ án/
├── app.py                      # Ứng dụng Streamlit chính
├── requirements.txt            # Python dependencies
├── pyproject.toml              # Cấu hình dự án
├── README.md                   # File này
├── .streamlit/
│   └── config.toml             # Cấu hình Streamlit (theme)
├── src/
│   ├── __init__.py
│   ├── config.py               # Cấu hình và hằng số
│   ├── knowledge_base.py       # Truy vấn cơ sở tri thức
│   ├── user_input.py           # Cấu trúc dữ liệu người dùng
│   └── reasoning_engine.py     # Engine suy luận dựa trên luật
├── Facts/                      # Cơ sở tri thức (CSV)
│   ├── Activity_Level.csv      # Hệ số PAL theo mức hoạt động
│   ├── Activity_Level_Details.csv
│   ├── Condition_Details.csv   # Mô tả tình trạng sinh lý
│   ├── Nutrient_Add.csv        # Bổ sung cho thai/cho con bú
│   ├── Nutrient_Details.csv    # Mô tả chi tiết Sắt/Kẽm
│   ├── Nutrient_KB.csv         # Bảng tra chính
│   ├── Water.csv               # Nhu cầu nước (người lớn)
│   └── Water_Children.csv      # Nhu cầu nước (trẻ em)
├── Concepts/
│   └── concept.txt             # Định nghĩa khái niệm
└── Rules/
    └── function.txt            # Định nghĩa các luật tính toán
```

## 🔬 Cơ sở tri thức

| File | Mô tả |
|------|-------|
| `Nutrient_KB.csv` | Nhu cầu dinh dưỡng theo tuổi, giới tính, tình trạng sinh lý, kinh nguyệt |
| `Nutrient_Add.csv` | Bổ sung cho thai kỳ và cho con bú |
| `Nutrient_Details.csv` | Mô tả chi tiết các loại hấp thu Sắt (10%, 15%) và Kẽm (15%, 30%, 50%) |
| `Activity_Level.csv` | Hệ số PAL theo mức hoạt động và độ tuổi |
| `Water.csv` / `Water_Children.csv` | Nhu cầu nước |

## 📊 Luồng tính toán

### Năng lượng (Energy)
1. Xét Age có nằm trong 0-0.999 không?
2. Nếu có: tra `Energy_Infant` từ Nutrient_KB.csv
3. Nếu không: tra `Energy` từ Nutrient_KB.csv
4. Tra hệ số PAL từ Activity_Level.csv
5. `Energy = Energy_KB × Weight × PAL + Add`

### Protein
1. Tra `Protein` (g/kg/day) từ Nutrient_KB.csv
2. `Protein_Weight = Protein × Weight`
3. `Protein_Percent_Min = Protein_Weight × 4 / Energy`
4. `Protein_Percent_Max`: tra từ Nutrient_KB.csv
5. `Protein = Protein_Percent × Energy / 4 + Add`

### Sắt (Iron)
- Hiển thị **cả 2 loại** hấp thu:
  - **Iron_10** (10%): Khẩu phần có thịt/cá 30-90g hoặc VitC 25-75mg/ngày
  - **Iron_15** (15%): Khẩu phần có thịt/cá >90g hoặc VitC >75mg/ngày
- Kiểm tra kinh nguyệt cho nữ ở độ tuổi: 10-14.999, 50-69.999, hoặc đang cho con bú

### Kẽm (Zinc)
- Hiển thị **cả 3 loại** hấp thu:
  - **Zinc_Poor** (15%): Ít/không có protein động vật hoặc cá
  - **Zinc_Moderate** (30%): Vừa phải protein động vật (tỷ số phytate-kẽm 5:15)
  - **Zinc_Good** (50%): Nhiều protein động vật hoặc cá

### Nước (Water)
- **Trẻ em (0-9.999 tuổi)**: Tra Water_Children.csv theo mức Weight
  - `Water = Lượng_cố_định + Water_mức × (Weight - mức_Weight)`
- **Người lớn (≥10 tuổi)**: Tra Water.csv theo Age
  - `Water = Water_Age × Weight`

## 🖥️ Thông tin đầu vào

| Đầu vào | Tùy chọn |
|---------|----------|
| Ngày sinh | DD/MM/YYYY |
| Giới tính | Nam / Nữ |
| Cân nặng | kg |
| Chiều cao | cm |
| Mức hoạt động | Nhẹ / Vừa / Nặng |
| Tình trạng sinh lý | Bình thường / Mang thai T1-T3 / Cho con bú T1-T2 |
| Kinh nguyệt | Có / Không (Nữ, độ tuổi phù hợp) |

## 🔧 Cấu hình

### Slider phân bổ chất đa lượng

Người dùng có thể điều chỉnh phân bổ năng lượng:
- **Protein**: Ngưỡng tính từ KB (tối thiểu 13%)
- **Lipid**: Theo độ tuổi (18-60% tùy tuổi)
- **Glucid**: 55-67% năng lượng

**Ràng buộc**: Tổng phải bằng 100%

### Theme

Hỗ trợ cả Light và Dark theme. Chuyển đổi trong: Menu ☰ → Settings → Choose app theme

## 📚 Tài liệu tham khảo

- **Nguồn chính**: Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016
- **Tổ chức**: Viện Dinh dưỡng Quốc gia Việt Nam
- **Tương thích**: Hướng dẫn dinh dưỡng WHO/FAO

## ⚠️ Lưu ý

Hệ thống này chỉ mang tính chất **tham khảo và giáo dục**. Kết quả không thay thế cho tư vấn y tế chuyên nghiệp. Vui lòng tham khảo ý kiến bác sĩ hoặc chuyên gia dinh dưỡng trước khi thay đổi chế độ ăn uống.

## 📄 Giấy phép

MIT License

---

**CS217 - Đồ án Trí tuệ Nhân tạo** | Trường Đại học Công nghệ Thông tin (UIT)
