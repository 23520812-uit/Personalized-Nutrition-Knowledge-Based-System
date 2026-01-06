# Personalized Nutrition Knowledge-Based System

Hệ thống chuyên gia tư vấn dinh dưỡng cá nhân hóa dựa trên **Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016**.

## Tổng quan

Hệ thống sử dụng cơ sở tri thức dựa trên luật (rule-based) để tính toán nhu cầu dinh dưỡng cá nhân hóa, bao gồm:

- Tính toán năng lượng (BMR, PAL, TEE) với điều chỉnh theo tình trạng sinh lý
- Phân bổ chất đa lượng (Protein, Lipid, Glucid) với ngưỡng giới hạn từ KB
- Vi chất dinh dưỡng: Vitamin, Khoáng chất, Axit amin, Chất xơ, Nước
- Xử lý đặc biệt cho Sắt và Kẽm theo mức hấp thu
- Suy luận có thể giải thích (Explainable AI)

## Yêu cầu

- Python 3.8+
- Streamlit
- Pandas

## Cài đặt

```bash
# Clone repository
git clone https://github.com/23520812-uit/Personalized-Nutrition-Knowledge-Based-System.git
cd Personalized-Nutrition-Knowledge-Based-System

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy ứng dụng
streamlit run app.py
```

Truy cập `http://localhost:8501` để sử dụng.

## Cấu trúc dự án

```
├── app.py                      # Ứng dụng Streamlit
├── requirements.txt            
├── .streamlit/config.toml      # Cấu hình theme
├── src/
│   ├── config.py               # Hằng số và cấu hình
│   ├── knowledge_base.py       # Truy vấn cơ sở tri thức
│   ├── user_input.py           # Cấu trúc dữ liệu người dùng
│   └── reasoning_engine.py     # Engine suy luận
├── Facts/                      # Cơ sở tri thức (CSV)
│   ├── Nutrient_KB.csv         # Bảng tra nhu cầu dinh dưỡng
│   ├── Nutrient_Add.csv        # Bổ sung cho thai kỳ/cho con bú
│   ├── Nutrient_Details.csv    # Mô tả Sắt/Kẽm
│   ├── Activity_Level.csv      # Hệ số PAL
│   ├── Water.csv               # Nhu cầu nước (người lớn)
│   └── Water_Children.csv      # Nhu cầu nước (trẻ em)
├── Concepts/concept.txt        # Định nghĩa khái niệm
└── Rules/function.txt          # Định nghĩa luật tính toán
```

## Cơ sở tri thức

| File | Mô tả |
|------|-------|
| `Nutrient_KB.csv` | Nhu cầu dinh dưỡng theo tuổi, giới tính, tình trạng sinh lý |
| `Nutrient_Add.csv` | Giá trị bổ sung cho thai kỳ và cho con bú |
| `Nutrient_Details.csv` | Mô tả các loại hấp thu Sắt (10%, 15%) và Kẽm (15%, 30%, 50%) |
| `Activity_Level.csv` | Hệ số PAL theo mức hoạt động và độ tuổi |

## Các luật tính toán chính

### Energy
```
IF Age ∈ [0, 0.999] THEN Energy_KB = Energy_Infant
ELSE Energy_KB = Energy
Energy = Energy_KB × Weight × PAL + Add
```

### Protein
```
Protein_Weight = Protein_KB × Weight
Protein_Percent_Min = Protein_Weight × 4 / Energy
Protein = Protein_Percent × Energy / 4 + Add
```

### Sắt (Iron)
Hệ thống hiển thị cả 2 loại hấp thu:
- **Iron_10** (10%): Khẩu phần thịt/cá 30-90g hoặc VitC 25-75mg/ngày
- **Iron_15** (15%): Khẩu phần thịt/cá >90g hoặc VitC >75mg/ngày

Kiểm tra kinh nguyệt cho nữ ở độ tuổi: 10-14.999, 50-69.999, hoặc đang cho con bú.

### Kẽm (Zinc)
Hệ thống hiển thị cả 3 loại hấp thu:
- **Zinc_Poor** (15%): Ít/không có protein động vật
- **Zinc_Moderate** (30%): Vừa phải protein động vật
- **Zinc_Good** (50%): Nhiều protein động vật

### Water
```
IF Age ∈ [0, 9.999] THEN
    Water = Base_Amount + Water_Rate × (Weight - Weight_Threshold)
ELSE
    Water = Water_Age × Weight
```

## Đầu vào

| Trường | Giá trị |
|--------|---------|
| Ngày sinh | DD/MM/YYYY |
| Giới tính | Nam / Nữ |
| Cân nặng | kg |
| Chiều cao | cm |
| Mức hoạt động | Nhẹ / Vừa / Nặng |
| Tình trạng sinh lý | Bình thường / Mang thai T1-T3 / Cho con bú T1-T2 |
| Kinh nguyệt | Có / Không (Nữ, độ tuổi phù hợp) |

## Tài liệu tham khảo

- Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016
- Viện Dinh dưỡng Quốc gia Việt Nam

## Lưu ý

Hệ thống chỉ mang tính chất tham khảo và giáo dục. Vui lòng tham khảo ý kiến chuyên gia dinh dưỡng trước khi thay đổi chế độ ăn.

## License

MIT License

---

**CS217 - Các hệ cơ sở tri thức** | Đại học Công nghệ Thông tin (UIT)
