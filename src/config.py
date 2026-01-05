"""
Cấu hình cho Hệ thống Chuyên gia Dinh dưỡng.
Chứa đường dẫn, hằng số và giá trị mặc định.
"""

import os
from pathlib import Path

# Đường dẫn cơ sở
BASE_DIR = Path(__file__).resolve().parent.parent
FACTS_DIR = BASE_DIR / "Facts"
RULES_DIR = BASE_DIR / "Rules"
CONCEPTS_DIR = BASE_DIR / "Concepts"

# File cơ sở tri thức
KB_FILES = {
    "nutrient_kb": FACTS_DIR / "Nutrient_KB.csv",
    "nutrient_add": FACTS_DIR / "Nutrient_Add.csv",
    "nutrient_details": FACTS_DIR / "Nutrient_Details.csv",
    "activity_level": FACTS_DIR / "Activity_Level.csv",
    "activity_level_details": FACTS_DIR / "Activity_Level_Details.csv",
    "condition_details": FACTS_DIR / "Condition_Details.csv",
    "water": FACTS_DIR / "Water.csv",
    "water_children": FACTS_DIR / "Water_Children.csv",
}

# Hằng số chuyển đổi năng lượng (kcal/gram)
ENERGY_CONVERSION = {
    "protein": 4.0,  # kcal/g
    "lipid": 9.0,    # kcal/g
    "glucid": 4.0,   # kcal/g
}

# Phân bổ chất đa lượng mặc định (%)
DEFAULT_MACRO_DISTRIBUTION = {
    "protein": 15.0,  # 13-20% khuyến nghị
    "lipid": 25.0,    # 20-30% khuyến nghị
    "glucid": 60.0,   # 55-65% khuyến nghị
}

# Giới hạn phần trăm chất đa lượng
MACRO_BOUNDS = {
    "protein": {"min": 13.0, "max": 20.0},
    "lipid": {"min": 18.0, "max": 30.0},
    "glucid": {"min": 55.0, "max": 67.0},
}

# Ánh xạ mức độ hoạt động
ACTIVITY_LEVELS = {
    1: "Low",
    2: "Moderate", 
    3: "High",
}

ACTIVITY_LEVEL_NAMES_VI = {
    "Low": "Nhẹ",
    "Moderate": "Vừa",
    "High": "Nặng",
}

ACTIVITY_LEVEL_DESCRIPTIONS = {
    "Low": {
        "Male": "Cán bộ/nhân viên văn phòng (luật sư, bác sỹ, kế toán, giáo viên...), nhân viên bán hàng.",
        "Female": "Cán bộ/nhân viên văn phòng, nội trợ cơ giới, giáo viên và hầu hết các nghề khác.",
        "general": "Công việc văn phòng, ít vận động thể lực"
    },
    "Moderate": {
        "Male": "Công nhân công nghiệp nhẹ, sinh viên, công nhân xây dựng, lao động nông nghiệp, chiến sĩ quân đội không trong chiến đấu luyện tập, đánh bắt cá/thuỷ sản.",
        "Female": "Công nhân công nghiệp nhẹ, nội trợ không cơ giới, sinh viên, công nhân cửa hàng bách hoá.",
        "general": "Tập thể dục nhẹ, di chuyển thường xuyên, 3-5 ngày/tuần"
    },
    "High": {
        "Male": "Lao động nông nghiệp trong vụ thu hoạch, công nhân lâm nghiệp, lao động thể lực giản đơn, chiến sĩ quân đội trong chiến đấu/luyện tập, công nhân mỏ, luyện thép, vận động viên thể thao.",
        "Female": "Lao động nông nghiệp trong vụ thu hoạch, vũ nữ, vận động viên thể thao, công nhân xây dựng.",
        "general": "Công việc nặng nhọc hoặc tập luyện cường độ cao"
    }
}

# Tình trạng sinh lý
CONDITIONS = {
    "Normal": "Bình thường",
    "Pregnant_T1": "Mang thai 3 tháng đầu",
    "Pregnant_T2": "Mang thai 3 tháng giữa",
    "Pregnant_T3": "Mang thai 3 tháng cuối",
    "Lactating_T1": "Cho con bú 6 tháng đầu",
    "Lactating_T2": "Cho con bú sau 6 tháng",
}

# Loại hấp thu sắt
IRON_TYPES = {
    "Iron_10": "Khẩu phần có giá trị sinh học sắt trung bình (khoảng 10% sắt được hấp thu): Khi khẩu phần có lượng thịt hoặc cá từ 30g-90g/ngày hoặc lượng vitamin C từ 25mg-75mg/ngày.",
    "Iron_15": "Khẩu phần có giá trị sinh học sắt cao (khoảng 15% sắt được hấp thu): Khi khẩu phần có lượng thịt hoặc cá > 90g/ngày hoặc lượng vitamin C > 75mg/ngày.",
}

# Loại hấp thu kẽm
ZINC_TYPES = {
    "Zinc_Poor": "Hấp thu kém: giá trị sinh học kẽm thấp = 15% (khẩu phần ít hoặc không có protein động vật hoặc cá).",
    "Zinc_Moderate": "Hấp thu vừa: giá trị sinh học kẽm trung bình = 30% (khẩu phần có vừa phải protid động vật hoặc cá).",
    "Zinc_Good": "Hấp thu tốt: giá trị sinh học kẽm tốt = 50% (khẩu phần có nhiều protid động vật hoặc cá).",
}

# Tên tiếng Việt cho các chất dinh dưỡng
NUTRIENT_NAMES_VI = {
    # Năng lượng
    "Energy": "Năng lượng",
    "Energy_Infant": "Năng lượng (trẻ sơ sinh)",
    
    # Chất đa lượng
    "Protein": "Protein (Đạm)",
    "Protein_Percent_Min": "Protein tối thiểu",
    "Protein_Percent_Max": "Protein tối đa",
    "Lipid": "Lipid (Chất béo)",
    "Lipid_Percent_Min": "Lipid tối thiểu",
    "Lipid_Percent_Max": "Lipid tối đa",
    "Glucid": "Glucid (Đường bột)",
    "Glucid_Percent_Min": "Glucid tối thiểu",
    "Glucid_Percent_Max": "Glucid tối đa",
    
    # Axit amin thiết yếu
    "Histidine": "Histidine",
    "Isoleucine": "Isoleucine",
    "Leucine": "Leucine",
    "Lysine": "Lysine",
    "Methionine+Cysteine": "Methionine + Cysteine",
    "Phenylalanine+Tyrosine": "Phenylalanine + Tyrosine",
    "Threonine": "Threonine",
    "Tryptophan": "Tryptophan",
    "Valine": "Valine",
    
    # Axit béo
    "LA": "Axit Linoleic (LA)",
    "ALA": "Axit Alpha-Linolenic (ALA)",
    
    # Chất xơ
    "Fiber": "Chất xơ",
    
    # Khoáng chất đa lượng
    "Calcium": "Canxi",
    "Phosphorus": "Phospho",
    "Magnesium": "Magie",
    
    # Khoáng chất vi lượng
    "Iron_10": "Sắt (hấp thu 10%)",
    "Iron_15": "Sắt (hấp thu 15%)",
    "Zinc_Poor": "Kẽm (hấp thu kém)",
    "Zinc_Moderate": "Kẽm (hấp thu vừa)",
    "Zinc_Good": "Kẽm (hấp thu tốt)",
    "Iodine": "I-ốt",
    "Selenium": "Selen",
    "Copper": "Đồng",
    "Chromium": "Crom",
    "Manganese": "Mangan",
    "Fluoride": "Fluor",
    
    # Vitamin tan trong dầu
    "VitaminA": "Vitamin A",
    "VitaminD": "Vitamin D",
    "VitaminE": "Vitamin E",
    "VitaminK": "Vitamin K",
    
    # Vitamin tan trong nước
    "VitaminB1": "Vitamin B1 (Thiamin)",
    "VitaminB2": "Vitamin B2 (Riboflavin)",
    "VitaminB3": "Vitamin B3 (Niacin)",
    "VitaminB5": "Vitamin B5 (Axit Pantothenic)",
    "VitaminB6": "Vitamin B6",
    "VitaminB7": "Vitamin B7 (Biotin)",
    "VitaminB9": "Vitamin B9 (Folate)",
    "VitaminB12": "Vitamin B12",
    "VitaminC": "Vitamin C",
    "Choline": "Choline",
    
    # Chất điện giải
    "Salt": "Muối",
    "Sodium": "Natri",
    "Potassium": "Kali",
    "Chloride": "Clorua",
    
    # Nước
    "Water": "Nước",
}

# Đơn vị tiếng Việt
UNIT_NAMES_VI = {
    "Kcal/day": "Kcal/ngày",
    "Kcal/kg/day": "Kcal/kg/ngày",
    "g/day": "g/ngày",
    "g/kg/day": "g/kg/ngày",
    "mg/day": "mg/ngày",
    "mg/kg/day": "mg/kg/ngày",
    "mcg/day": "mcg/ngày",
    "mcg/kg/day": "mcg/kg/ngày",
    "ml/day": "ml/ngày",
    "ml/kg": "ml/kg",
    "Percent_Kcal": "% năng lượng",
    "Percent_Energy": "% năng lượng",
}

# Phân loại chất dinh dưỡng
NUTRIENT_CATEGORIES = {
    "energy": {
        "name": "Năng lượng",
        "nutrients": ["Energy"]
    },
    "macronutrients": {
        "name": "Chất đa lượng",
        "nutrients": ["Protein", "Lipid", "Glucid"]
    },
    "amino_acids": {
        "name": "Axit amin thiết yếu",
        "nutrients": ["Histidine", "Isoleucine", "Leucine", "Lysine", 
                     "Methionine+Cysteine", "Phenylalanine+Tyrosine", 
                     "Threonine", "Tryptophan", "Valine"]
    },
    "fatty_acids": {
        "name": "Axit béo thiết yếu",
        "nutrients": ["LA", "ALA"]
    },
    "fiber": {
        "name": "Chất xơ",
        "nutrients": ["Fiber"]
    },
    "macro_minerals": {
        "name": "Khoáng chất đa lượng",
        "nutrients": ["Calcium", "Phosphorus", "Magnesium"]
    },
    "micro_minerals": {
        "name": "Khoáng chất vi lượng",
        "nutrients": ["Iron_10", "Iron_15", "Zinc_Poor", "Zinc_Moderate", "Zinc_Good",
                     "Iodine", "Selenium", "Copper", "Chromium", "Manganese", "Fluoride"]
    },
    "fat_soluble_vitamins": {
        "name": "Vitamin tan trong dầu",
        "nutrients": ["VitaminA", "VitaminD", "VitaminE", "VitaminK"]
    },
    "water_soluble_vitamins": {
        "name": "Vitamin tan trong nước",
        "nutrients": ["VitaminB1", "VitaminB2", "VitaminB3", "VitaminB5", 
                     "VitaminB6", "VitaminB7", "VitaminB9", "VitaminB12", 
                     "VitaminC", "Choline"]
    },
    "electrolytes": {
        "name": "Chất điện giải",
        "nutrients": ["Salt", "Sodium", "Potassium", "Chloride"]
    },
    "water": {
        "name": "Nước",
        "nutrients": ["Water"]
    }
}

# Danh sách chất dinh dưỡng cần tính (không bao gồm các chỉ số phần trăm)
NUTRIENTS_TO_CALCULATE = [
    # Axit amin
    "Histidine", "Isoleucine", "Leucine", "Lysine", 
    "Methionine+Cysteine", "Phenylalanine+Tyrosine", 
    "Threonine", "Tryptophan", "Valine",
    # Axit béo
    "LA", "ALA",
    # Chất xơ
    "Fiber",
    # Khoáng chất đa lượng
    "Calcium", "Phosphorus", "Magnesium",
    # Khoáng chất vi lượng
    "Iron_10", "Iron_15", "Zinc_Poor", "Zinc_Moderate", "Zinc_Good",
    "Iodine", "Selenium", "Copper", "Chromium", "Manganese", "Fluoride",
    # Vitamin tan trong dầu
    "VitaminA", "VitaminD", "VitaminE", "VitaminK",
    # Vitamin tan trong nước
    "VitaminB1", "VitaminB2", "VitaminB3", "VitaminB5", 
    "VitaminB6", "VitaminB7", "VitaminB9", "VitaminB12", 
    "VitaminC", "Choline",
    # Chất điện giải
    "Salt", "Sodium", "Potassium", "Chloride",
]

# Gợi ý mẫu người dùng
SAMPLE_PROFILES = {
    "Nam trưởng thành": {
        "day": 15,
        "month": 6,
        "year": 1995,
        "gender": "Nam",
        "weight": 65.0,
        "height": 170.0,
        "activity": "Vừa",
        "condition": "Bình thường",
    },
    "Nữ trưởng thành": {
        "day": 20,
        "month": 3,
        "year": 1998,
        "gender": "Nữ",
        "weight": 55.0,
        "height": 160.0,
        "activity": "Nhẹ",
        "condition": "Bình thường",
    },
    "Phụ nữ mang thai": {
        "day": 10,
        "month": 8,
        "year": 1996,
        "gender": "Nữ",
        "weight": 58.0,
        "height": 158.0,
        "activity": "Nhẹ",
        "condition": "Mang thai 3 tháng giữa",
    },
    "Sinh viên nam": {
        "day": 5,
        "month": 12,
        "year": 2003,
        "gender": "Nam",
        "weight": 62.0,
        "height": 172.0,
        "activity": "Vừa",
        "condition": "Bình thường",
    },
    "Người cao tuổi": {
        "day": 1,
        "month": 1,
        "year": 1955,
        "gender": "Nam",
        "weight": 60.0,
        "height": 165.0,
        "activity": "Nhẹ",
        "condition": "Bình thường",
    },
}

# Thông tin tham khảo
REFERENCE = {
    "source": "Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016",
    "organization": "Viện Dinh dưỡng Quốc gia Việt Nam",
}

# Cảnh báo
DISCLAIMER = """
LƯU Ý QUAN TRỌNG:
Hệ thống này chỉ mang tính chất tham khảo và giáo dục, dựa trên "Nhu cầu dinh dưỡng 
khuyến nghị cho người Việt Nam – 2016". Kết quả không thay thế cho tư vấn y tế 
chuyên nghiệp. Vui lòng tham khảo ý kiến bác sĩ hoặc chuyên gia dinh dưỡng trước 
khi thay đổi chế độ ăn uống, đặc biệt trong các trường hợp đặc biệt như mang thai, 
cho con bú, hoặc có bệnh lý nền.
"""
