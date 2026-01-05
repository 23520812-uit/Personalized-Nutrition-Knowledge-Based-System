"""
Bộ máy suy luận cho Hệ thống Chuyên gia Dinh dưỡng.
Thực hiện suy luận dựa trên luật, có thể giải thích, từng bước.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
import logging

from .knowledge_base import get_knowledge_base, KnowledgeBase
from .user_input import UserProfile, Gender, ActivityLevel, Condition
from .config import (
    ENERGY_CONVERSION, DEFAULT_MACRO_DISTRIBUTION, MACRO_BOUNDS,
    NUTRIENTS_TO_CALCULATE, NUTRIENT_NAMES_VI, NUTRIENT_CATEGORIES
)

logger = logging.getLogger(__name__)


@dataclass
class ReasoningStep:
    """Đại diện cho một bước trong quá trình suy luận."""
    step_number: int
    title: str
    description: str
    formula: Optional[str] = None
    inputs: Dict[str, Any] = field(default_factory=dict)
    calculation: Optional[str] = None
    result: Any = None
    unit: Optional[str] = None
    explanation: Optional[str] = None


@dataclass
class NutrientResult:
    """Kết quả tính toán cho một chất dinh dưỡng."""
    name: str
    name_vi: str
    value: float
    unit: str
    category: str
    menses: bool = False  # Có tính với kinh nguyệt không


@dataclass
class NutritionRecommendation:
    """Kết quả khuyến nghị dinh dưỡng đầy đủ."""
    # Thông tin người dùng
    user_profile: Dict[str, Any]
    
    # Năng lượng
    bmr: float
    pal: float
    tee: float
    energy_adjustment: float
    final_energy: float
    
    # Chất đa lượng
    protein_g: float
    protein_percent: float
    lipid_g: float
    lipid_percent: float
    glucid_g: float
    glucid_percent: float
    
    # Tất cả chất dinh dưỡng khác
    all_nutrients: Dict[str, NutrientResult]
    
    # Nước
    water_ml: float
    
    # Lịch sử suy luận
    reasoning_steps: List[ReasoningStep]
    
    # Giới hạn chất đa lượng
    protein_min_percent: float
    protein_max_percent: float
    lipid_min_percent: float
    lipid_max_percent: float
    glucid_min_percent: float
    glucid_max_percent: float


class ReasoningEngine:
    """
    Bộ máy suy luận dựa trên luật cho khuyến nghị dinh dưỡng.
    Tuân theo hướng dẫn Vietnamese RNI 2016.
    """
    
    def __init__(self, kb: Optional[KnowledgeBase] = None):
        """Khởi tạo bộ máy suy luận."""
        self.kb = kb or get_knowledge_base()
        self.reasoning_steps: List[ReasoningStep] = []
        self.step_counter = 0
    
    def _add_step(
        self,
        title: str,
        description: str,
        formula: Optional[str] = None,
        inputs: Optional[Dict[str, Any]] = None,
        calculation: Optional[str] = None,
        result: Any = None,
        unit: Optional[str] = None,
        explanation: Optional[str] = None
    ) -> ReasoningStep:
        """Thêm một bước suy luận vào lịch sử."""
        self.step_counter += 1
        step = ReasoningStep(
            step_number=self.step_counter,
            title=title,
            description=description,
            formula=formula,
            inputs=inputs or {},
            calculation=calculation,
            result=result,
            unit=unit,
            explanation=explanation
        )
        self.reasoning_steps.append(step)
        return step
    
    def _get_nutrient_category(self, nutrient: str) -> str:
        """Lấy phân loại của chất dinh dưỡng."""
        for cat_key, cat_info in NUTRIENT_CATEGORIES.items():
            if nutrient in cat_info["nutrients"]:
                return cat_info["name"]
        return "Khác"
    
    def calculate_recommendation(
        self,
        profile: UserProfile,
        protein_percent: Optional[float] = None,
        lipid_percent: Optional[float] = None,
        glucid_percent: Optional[float] = None,
        iron_type: str = "Iron_10",
        zinc_type: str = "Zinc_Moderate"
    ) -> NutritionRecommendation:
        """
        Tính toán khuyến nghị dinh dưỡng đầy đủ cho người dùng.
        
        Args:
            profile: Hồ sơ người dùng với tất cả dữ liệu đầu vào
            protein_percent: Tỷ lệ protein tùy chỉnh
            lipid_percent: Tỷ lệ lipid tùy chỉnh
            glucid_percent: Tỷ lệ glucid tùy chỉnh
            iron_type: Loại hấp thu sắt ('Iron_10' hoặc 'Iron_15')
            zinc_type: Loại hấp thu kẽm
            
        Returns:
            Khuyến nghị dinh dưỡng đầy đủ với lịch sử suy luận
        """
        # Reset lịch sử suy luận
        self.reasoning_steps = []
        self.step_counter = 0
        
        # Trích xuất dữ liệu người dùng
        age = profile.calculate_decimal_age()
        gender = profile.gender.value
        weight = profile.weight
        height = profile.height
        activity_level = profile.activity_level.value
        condition = profile.condition.value
        is_menstruating = profile.is_menstruating
        
        # Bước 1: Tính tuổi thập phân
        self._add_step(
            title="Tính tuổi thập phân",
            description="Tính tuổi chính xác từ ngày sinh đến ngày hiện tại",
            formula="Tuổi = (Ngày_tham_chiếu - Ngày_sinh) / 365.25",
            inputs={
                "ngày_sinh": profile.date_of_birth.strftime("%d/%m/%Y"),
                "ngày_tham_chiếu": profile.reference_date.strftime("%d/%m/%Y")
            },
            calculation=f"Tuổi = ({profile.reference_date.strftime('%d/%m/%Y')} - {profile.date_of_birth.strftime('%d/%m/%Y')}) / 365.25",
            result=age,
            unit="năm",
            explanation="Sử dụng 365.25 ngày để tính trung bình năm nhuận"
        )
        
        # Bước 2: Tính BMR/Năng lượng cơ bản
        bmr, energy_per_kg = self._calculate_bmr(age, gender, weight, condition)
        
        # Bước 3: Xác định PAL
        pal = self._determine_pal(activity_level, age)
        
        # Bước 4: Tính TEE (Tổng năng lượng tiêu hao)
        tee = bmr * pal
        self._add_step(
            title="Tính tổng năng lượng tiêu hao (TEE)",
            description="Nhân BMR với hệ số hoạt động thể lực (PAL)",
            formula="TEE = BMR × PAL",
            inputs={"bmr": bmr, "pal": pal},
            calculation=f"TEE = {bmr:.1f} × {pal:.2f}",
            result=round(tee, 1),
            unit="kcal/ngày",
            explanation="TEE là năng lượng cần thiết để duy trì cân nặng với mức hoạt động hiện tại"
        )
        
        # Bước 5: Tính điều chỉnh sinh lý
        energy_adjustment = self._calculate_energy_adjustment(condition)
        
        # Bước 6: Năng lượng cuối cùng
        final_energy = tee + energy_adjustment
        self._add_step(
            title="Năng lượng khuyến nghị cuối cùng",
            description="Cộng thêm năng lượng điều chỉnh theo tình trạng sinh lý",
            formula="Năng_lượng_cuối = TEE + Điều_chỉnh",
            inputs={"tee": round(tee, 1), "điều_chỉnh": energy_adjustment},
            calculation=f"Năng_lượng_cuối = {tee:.1f} + {energy_adjustment}",
            result=round(final_energy, 1),
            unit="kcal/ngày",
            explanation=self._get_adjustment_explanation(condition)
        )
        
        # Lấy giới hạn chất đa lượng
        protein_min, protein_max = self._get_protein_bounds(age, gender, weight, final_energy)
        lipid_bounds = self._get_lipid_bounds(age, gender)
        glucid_bounds = self._get_glucid_bounds(age, gender)
        
        # Bước 7-9: Tính chất đa lượng
        if protein_percent is None or lipid_percent is None or glucid_percent is None:
            protein_percent = DEFAULT_MACRO_DISTRIBUTION["protein"]
            lipid_percent = DEFAULT_MACRO_DISTRIBUTION["lipid"]
            glucid_percent = DEFAULT_MACRO_DISTRIBUTION["glucid"]
        
        # Kiểm tra tổng phần trăm = 100
        total_percent = protein_percent + lipid_percent + glucid_percent
        if abs(total_percent - 100) > 0.1:
            raise ValueError(f"Tổng phần trăm chất đa lượng phải bằng 100%, hiện tại: {total_percent}%")
        
        # Tính gram
        protein_g, protein_adj = self._calculate_macronutrient(
            "Protein", protein_percent, final_energy, 
            ENERGY_CONVERSION["protein"], condition, weight, age, gender
        )
        
        lipid_g, lipid_adj = self._calculate_macronutrient(
            "Lipid", lipid_percent, final_energy,
            ENERGY_CONVERSION["lipid"], condition, weight, age, gender
        )
        
        glucid_g, glucid_adj = self._calculate_macronutrient(
            "Glucid", glucid_percent, final_energy,
            ENERGY_CONVERSION["glucid"], condition, weight, age, gender
        )
        
        # Bước 10+: Tính tất cả các chất dinh dưỡng khác
        all_nutrients = self._calculate_all_nutrients(
            age, gender, weight, condition, is_menstruating,
            iron_type, zinc_type
        )
        
        # Tính nhu cầu nước
        water_ml = self._calculate_water(age, weight)
        
        return NutritionRecommendation(
            user_profile=profile.to_dict(),
            bmr=round(bmr, 1),
            pal=round(pal, 2),
            tee=round(tee, 1),
            energy_adjustment=energy_adjustment,
            final_energy=round(final_energy, 1),
            protein_g=round(protein_g, 1),
            protein_percent=protein_percent,
            lipid_g=round(lipid_g, 1),
            lipid_percent=lipid_percent,
            glucid_g=round(glucid_g, 1),
            glucid_percent=glucid_percent,
            all_nutrients=all_nutrients,
            water_ml=round(water_ml, 0),
            reasoning_steps=self.reasoning_steps,
            protein_min_percent=protein_min,
            protein_max_percent=protein_max,
            lipid_min_percent=lipid_bounds["min"],
            lipid_max_percent=lipid_bounds["max"],
            glucid_min_percent=glucid_bounds["min"],
            glucid_max_percent=glucid_bounds["max"]
        )
    
    def _calculate_all_nutrients(
        self,
        age: float,
        gender: str,
        weight: float,
        condition: str,
        is_menstruating: bool,
        iron_type: str,
        zinc_type: str
    ) -> Dict[str, NutrientResult]:
        """Tính toán tất cả các chất dinh dưỡng."""
        results = {}
        gender_vi = "Nam" if gender == "Male" else "Nữ"
        condition_vi = self._get_condition_vi(condition)
        
        for nutrient in NUTRIENTS_TO_CALCULATE:
            # Tính toán TẤT CẢ các loại sắt/kẽm (không bỏ qua)
            # Chúng sẽ được hiển thị với chú thích trong output
            
            # Lấy tên tiếng Việt và phân loại
            name_vi = NUTRIENT_NAMES_VI.get(nutrient, nutrient)
            category = self._get_nutrient_category(nutrient)
            rule_name = self._get_rule_name_for_nutrient(nutrient)
            
            # Xác định condition cho lookup trong Nutrient_KB
            # Logic: Hầu hết các chất tra cứu với "Normal"
            # Iron và Zinc có condition đặc biệt: Normal, Lactating, Pregnant
            # Riêng Iron còn có cột Menses (Yes/No) để xét kinh nguyệt
            lookup_condition = "Normal"  # Mặc định tra cứu Normal
            use_menses = False  # Mặc định không xét kinh nguyệt
            
            if nutrient.startswith("Iron_"):
                # Iron có Condition: Normal, Lactating
                # Và cột Menses: Yes/No (chỉ áp dụng cho nữ ở độ tuổi có kinh nguyệt)
                if condition.startswith("Lactating"):
                    lookup_condition = "Lactating"
                    # Cho con bú cũng có thể có kinh nguyệt
                    use_menses = is_menstruating
                else:
                    lookup_condition = "Normal"
                    use_menses = is_menstruating
            elif nutrient.startswith("Zinc_"):
                # Zinc có condition: Normal, Lactating, Pregnant trong KB
                if condition.startswith("Lactating"):
                    lookup_condition = "Lactating"
                elif condition.startswith("Pregnant"):
                    lookup_condition = "Pregnant"
                else:
                    lookup_condition = "Normal"
            # Các chất khác luôn dùng "Normal"
            
            # Query giá trị cơ sở - BƯỚC 1: Tra bảng Nutrient_KB
            result = self.kb.query_nutrient(
                nutrient, gender, age, lookup_condition, 
                use_menses  # Truyền tham số menses cho Iron
            )
            
            if result is None:
                continue
            
            base_value = result["value"]
            unit = result["unit"]
            is_per_kg = "/kg" in unit
            
            # Tạo reasoning step cho việc tra bảng Nutrient_KB
            step_inputs = {
                "chất_dinh_dưỡng": nutrient,
                "giới_tính": gender_vi,
                "tuổi": age
            }
            if lookup_condition != "Normal":
                step_inputs["tình_trạng"] = self._get_condition_vi(lookup_condition) if lookup_condition != "Menstruating" else "Có kinh nguyệt"
            
            self._add_step(
                title=f"Tra cứu {name_vi}",
                description=f"Áp dụng luật: {rule_name}",
                formula=f"Tra {nutrient} từ Nutrient_KB.csv theo giới tính, độ tuổi" + 
                        (f", tình trạng sinh lý" if lookup_condition != "Normal" else ""),
                inputs=step_inputs,
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max" + 
                           (f", Condition={lookup_condition}" if lookup_condition != "Normal" else ", Condition=Normal"),
                result=base_value,
                unit=unit,
                explanation=f"Nguồn: Nutrient_KB.csv - Giá trị cơ sở cho {name_vi}"
            )
            
            # Xử lý đơn vị theo kg - BƯỚC 2 (nếu có)
            if is_per_kg:
                calculated_value = base_value * weight
                clean_unit = unit.replace("/kg", "").replace("//", "/")
                
                self._add_step(
                    title=f"Tính {name_vi} theo cân nặng",
                    description=f"Áp dụng luật: {rule_name} (nhân với cân nặng)",
                    formula=f"{nutrient} = Giá_trị_tra_được × Cân_nặng",
                    inputs={
                        "giá_trị_tra_được": base_value,
                        "đơn_vị_gốc": unit,
                        "cân_nặng": weight
                    },
                    calculation=f"{nutrient} = {base_value} × {weight}",
                    result=round(calculated_value, 2),
                    unit=clean_unit,
                    explanation=f"Chuyển đổi từ {unit} sang {clean_unit} bằng cách nhân với cân nặng"
                )
                value = calculated_value
                unit = clean_unit
            else:
                value = base_value
            
            # Cộng thêm cho điều kiện đặc biệt - BƯỚC 3 (nếu có)
            # Tra cứu Nutrient_Add.csv cho các condition đặc biệt (Pregnant, Lactating)
            if condition != "Normal":
                adj_result = self.kb.query_nutrient_addition(nutrient, condition)
                if adj_result and adj_result["value"] != 0:
                    adj_value = adj_result["value"]
                    final_value = value + adj_value
                    
                    self._add_step(
                        title=f"Bổ sung {name_vi} cho {condition_vi}",
                        description=f"Áp dụng luật: Tính lượng Add cho Condition đặc biệt",
                        formula=f"{nutrient}_final = {nutrient}_base + Add",
                        inputs={
                            "chất_dinh_dưỡng": nutrient,
                            "tình_trạng": condition_vi,
                            "giá_trị_cơ_bản": round(value, 2),
                            "giá_trị_bổ_sung": adj_value
                        },
                        calculation=f"{nutrient} = {value:.2f} + {adj_value}",
                        result=round(final_value, 2),
                        unit=unit.replace("/day", "/ngày"),
                        explanation=f"Nguồn: Nutrient_Add.csv - Bổ sung cho {condition_vi}"
                    )
                    value = final_value
            
            # Lấy thông tin menses từ kết quả query (nếu có)
            result_menses = result.get("menses", False) if isinstance(result, dict) else False
            
            results[nutrient] = NutrientResult(
                name=nutrient,
                name_vi=name_vi,
                value=round(value, 2),
                unit=unit.replace("/day", "/ngày"),
                category=category,
                menses=result_menses if nutrient.startswith("Iron_") else False
            )
        
        return results
    
    def _get_rule_name_for_nutrient(self, nutrient: str) -> str:
        """Lấy tên luật tương ứng với chất dinh dưỡng."""
        # Axit amin
        amino_acids = ["Histidine", "Isoleucine", "Leucine", "Lysine", 
                      "Methionine+Cysteine", "Phenylalanine+Tyrosine", 
                      "Threonine", "Tryptophan", "Valine"]
        if nutrient in amino_acids:
            return "Tính các Amino_Acid"
        
        # Khoáng chất đa lượng
        macro_minerals = ["Calcium", "Phosphorus", "Magnesium"]
        if nutrient in macro_minerals:
            return "Tính các Macro_Mineral"
        
        # Khoáng chất vi lượng
        micro_minerals = ["Iron_10", "Iron_15", "Zinc_Poor", "Zinc_Moderate", "Zinc_Good",
                         "Iodine", "Selenium", "Copper", "Chromium", "Manganese", "Fluoride"]
        if nutrient in micro_minerals:
            return "Tính các Micro_Mineral"
        
        # Vitamin tan trong dầu
        fat_vitamins = ["VitaminA", "VitaminD", "VitaminE", "VitaminK"]
        if nutrient in fat_vitamins:
            return "Tính các Fat-soluble_Vitamin"
        
        # Vitamin tan trong nước
        water_vitamins = ["VitaminB1", "VitaminB2", "VitaminB3", "VitaminB5", 
                         "VitaminB6", "VitaminB7", "VitaminB9", "VitaminB12", 
                         "VitaminC", "Choline"]
        if nutrient in water_vitamins:
            return "Tính các Water-soluble_Vitamin"
        
        # Chất điện giải
        electrolytes = ["Salt", "Sodium", "Potassium", "Chloride"]
        if nutrient in electrolytes:
            return "Tính các Electrolyte"
        
        # Các chất khác
        rule_map = {
            "LA": "Tính LA",
            "ALA": "Tính ALA",
            "Fiber": "Tính Fiber"
        }
        return rule_map.get(nutrient, f"Tính {nutrient}")
    
    def _calculate_bmr(
        self, 
        age: float, 
        gender: str, 
        weight: float,
        condition: str
    ) -> Tuple[float, float]:
        """
        Tính năng lượng cơ bản (BMR) theo phương pháp Vietnamese RNI 2016.
        
        Returns:
            Tuple của (BMR kcal/ngày, năng lượng theo kg sử dụng)
        """
        gender_vi = "Nam" if gender == "Male" else "Nữ"
        
        # Đối với trẻ sơ sinh (0-1 tuổi), sử dụng giá trị cố định
        if age < 1:
            result = self.kb.query_nutrient("Energy_Infant", gender, age, condition)
            if result:
                bmr = result["value"]
                self._add_step(
                    title="Tra cứu năng lượng cơ bản cho trẻ sơ sinh",
                    description="Áp dụng luật: Tính Energy (trẻ 0-1 tuổi)",
                    formula="Tra Energy_Infant từ Nutrient_KB.csv",
                    inputs={
                        "chất_dinh_dưỡng": "Energy_Infant",
                        "tuổi_tháng": int(age * 12),
                        "giới_tính": gender_vi
                    },
                    calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                    result=bmr,
                    unit="kcal/ngày",
                    explanation="Nguồn: Nutrient_KB.csv - Trẻ sơ sinh có nhu cầu năng lượng cố định theo giai đoạn"
                )
                return bmr, bmr / weight if weight > 0 else 0
        
        # Đối với người khác, sử dụng phương pháp năng lượng/kg
        result = self.kb.query_nutrient("Energy", gender, age, condition)
        if result is None:
            raise ValueError(f"Không tìm thấy nhu cầu năng lượng cho tuổi {age}, giới tính {gender_vi}")
        
        energy_per_kg = result["value"]
        
        # Bước 1: Tra bảng giá trị năng lượng/kg
        self._add_step(
            title="Tra cứu năng lượng cơ bản theo kg",
            description="Áp dụng luật: Tính Energy (tra Nutrient_KB)",
            formula="Tra Energy từ Nutrient_KB.csv theo giới tính, độ tuổi",
            inputs={
                "chất_dinh_dưỡng": "Energy",
                "giới_tính": gender_vi,
                "tuổi": age
            },
            calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
            result=energy_per_kg,
            unit="kcal/kg/ngày",
            explanation="Nguồn: Nutrient_KB.csv - Giá trị năng lượng theo kg cân nặng"
        )
        
        # Bước 2: Tính BMR từ giá trị tra được
        bmr = energy_per_kg * weight
        
        self._add_step(
            title="Tính năng lượng cơ bản (BMR)",
            description="Áp dụng luật: Tính Energy (nhân với cân nặng)",
            formula="BMR = Năng_lượng_theo_kg × Cân_nặng",
            inputs={
                "năng_lượng_theo_kg": energy_per_kg,
                "cân_nặng": weight
            },
            calculation=f"BMR = {energy_per_kg} × {weight}",
            result=round(bmr, 1),
            unit="kcal/ngày",
            explanation="Chuyển đổi từ kcal/kg/ngày sang kcal/ngày bằng cách nhân với cân nặng"
        )
        
        return bmr, energy_per_kg
    
    def _determine_pal(self, activity_level: str, age: float) -> float:
        """Xác định hệ số hoạt động thể lực (PAL)."""
        pal = self.kb.query_activity_level(activity_level, age)
        
        if pal is None:
            # Giá trị PAL mặc định nếu không tìm thấy trong KB
            default_pals = {"Low": 1.5, "Moderate": 1.75, "High": 2.0}
            pal = default_pals.get(activity_level, 1.5)
        
        activity_vi = {"Low": "Nhẹ", "Moderate": "Vừa", "High": "Nặng"}
        
        self._add_step(
            title="Tra cứu hệ số hoạt động thể lực (PAL)",
            description="Áp dụng luật: Tính Energy (tra Activity_Level)",
            formula="Tra PAL từ Activity_Level.csv theo mức hoạt động và độ tuổi",
            inputs={
                "mức_hoạt_động": activity_vi.get(activity_level, activity_level),
                "tuổi": age
            },
            calculation=f"Tìm hàng có: Activity_Level={activity_level}, Age_Min≤{age:.2f}≤Age_Max",
            result=pal,
            unit="hệ số",
            explanation=f"Nguồn: Activity_Level.csv - {self._get_pal_explanation(activity_level)}"
        )
        
        return pal
    
    def _get_pal_explanation(self, activity_level: str) -> str:
        """Lấy giải thích cho giá trị PAL."""
        explanations = {
            "Low": "Mức hoạt động nhẹ: Công việc văn phòng, ít vận động thể lực",
            "Moderate": "Mức hoạt động vừa: Công việc đòi hỏi di chuyển, tập thể dục 3-5 ngày/tuần",
            "High": "Mức hoạt động nặng: Công việc nặng nhọc, tập luyện thể thao cường độ cao"
        }
        return explanations.get(activity_level, "")
    
    def _calculate_energy_adjustment(self, condition: str) -> float:
        """Tính năng lượng bổ sung cho các tình trạng đặc biệt."""
        if condition == "Normal":
            return 0
        
        result = self.kb.query_nutrient_addition("Energy", condition)
        adjustment = result["value"] if result else 0
        
        if adjustment > 0:
            self._add_step(
                title="Tra cứu năng lượng bổ sung cho tình trạng đặc biệt",
                description="Áp dụng luật: Tính lượng Add cho Condition đặc biệt",
                formula="Tra Energy từ Nutrient_Add.csv theo tình trạng sinh lý",
                inputs={
                    "chất_dinh_dưỡng": "Energy",
                    "tình_trạng": self._get_condition_vi(condition)
                },
                calculation=f"Tìm hàng có: Nutrient=Energy, Condition={condition}",
                result=adjustment,
                unit="kcal/ngày",
                explanation=f"Nguồn: Nutrient_Add.csv - {self._get_adjustment_explanation(condition)}"
            )
        
        return adjustment
    
    def _get_condition_vi(self, condition: str) -> str:
        """Lấy tên tiếng Việt cho tình trạng sinh lý."""
        conditions_vi = {
            "Normal": "Bình thường",
            "Pregnant_T1": "Mang thai 3 tháng đầu",
            "Pregnant_T2": "Mang thai 3 tháng giữa",
            "Pregnant_T3": "Mang thai 3 tháng cuối",
            "Lactating_T1": "Cho con bú 6 tháng đầu",
            "Lactating_T2": "Cho con bú sau 6 tháng"
        }
        return conditions_vi.get(condition, condition)
    
    def _get_adjustment_explanation(self, condition: str) -> str:
        """Lấy giải thích cho điều chỉnh năng lượng."""
        explanations = {
            "Normal": "Không cần điều chỉnh năng lượng",
            "Pregnant_T1": "Thai kỳ 3 tháng đầu: +50 kcal để hỗ trợ sự phát triển thai nhi ban đầu",
            "Pregnant_T2": "Thai kỳ 3 tháng giữa: +250 kcal do thai nhi phát triển nhanh",
            "Pregnant_T3": "Thai kỳ 3 tháng cuối: +450 kcal do nhu cầu cao nhất của thai nhi",
            "Lactating_T1": "Cho con bú 6 tháng đầu: +500 kcal để sản xuất sữa mẹ",
            "Lactating_T2": "Cho con bú sau 6 tháng: +500 kcal (bổ sung từ thức ăn dặm cho bé)"
        }
        return explanations.get(condition, "")
    
    def _get_protein_bounds(
        self, 
        age: float, 
        gender: str, 
        weight: float,
        energy: float
    ) -> Tuple[float, float]:
        """
        Lấy giới hạn phần trăm protein.
        
        Tính Protein_Percent_Min theo công thức:
        1. Tra Protein tương ứng từ Nutrient_KB.csv
        2. Tính Protein_Weight = Protein × Weight
        3. Tính Protein_Weight_Percent_Min = Protein_Weight × 4 / Energy
        4. Protein_Percent_Min = Protein_Weight_Percent_Min
        """
        gender_vi = "Nam" if gender == "Male" else "Nữ"
        
        protein_per_kg = self.kb.query_nutrient("Protein", gender, age)
        protein_max_kb = self.kb.query_nutrient("Protein_Percent_Max", gender, age)
        
        # Bước 1: Tra cứu Protein theo kg
        if protein_per_kg:
            protein_value = protein_per_kg["value"]
            self._add_step(
                title="Tra cứu Protein từ Nutrient_KB",
                description="Áp dụng luật: Tính Protein_Percent_Min (bước 1)",
                formula="Tra Protein từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Protein",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=protein_value,
                unit="g/kg/ngày",
                explanation="Nguồn: Nutrient_KB.csv - Protein theo kg cân nặng"
            )
        
        # Bước 2-4: Tính Protein_Percent_Min từ cân nặng
        if protein_per_kg and energy > 0:
            # Bước 2: Protein_Weight = Protein × Weight
            protein_weight = protein_per_kg["value"] * weight
            
            self._add_step(
                title="Tính Protein_Weight",
                description="Áp dụng luật: Tính Protein_Percent_Min (bước 2)",
                formula="Protein_Weight = Protein × Weight",
                inputs={
                    "protein_per_kg": protein_per_kg["value"],
                    "cân_nặng": weight
                },
                calculation=f"Protein_Weight = {protein_per_kg['value']} × {weight}",
                result=round(protein_weight, 2),
                unit="g",
                explanation="Tính tổng lượng protein tối thiểu theo cân nặng"
            )
            
            # Bước 3-4: Protein_Weight_Percent_Min = Protein_Weight × 4 / Energy
            min_percent = (protein_weight * ENERGY_CONVERSION["protein"] / energy) * 100
            
            self._add_step(
                title="Tính Protein_Percent_Min",
                description="Áp dụng luật: Tính Protein_Percent_Min (bước 3-4)",
                formula="Protein_Percent_Min = Protein_Weight × 4 / Energy × 100",
                inputs={
                    "protein_weight": round(protein_weight, 2),
                    "năng_lượng": energy
                },
                calculation=f"Protein_Percent_Min = {protein_weight:.2f} × 4 / {energy:.1f} × 100",
                result=round(min_percent, 1),
                unit="%",
                explanation="Chuyển đổi protein (g) sang phần trăm năng lượng"
            )
        else:
            min_percent = MACRO_BOUNDS["protein"]["min"]
        
        # Tra cứu Protein_Percent_Max
        if protein_max_kb:
            self._add_step(
                title="Tra cứu Protein_Percent_Max",
                description="Áp dụng luật: Tính Protein_Percent_Max",
                formula="Tra Protein_Percent_Max từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Protein_Percent_Max",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=protein_max_kb["value"],
                unit="%",
                explanation="Nguồn: Nutrient_KB.csv - Giới hạn trên phần trăm protein"
            )
        
        max_percent = protein_max_kb["value"] if protein_max_kb else MACRO_BOUNDS["protein"]["max"]
        
        return round(min_percent, 1), round(max_percent, 1)
    
    def _get_lipid_bounds(self, age: float, gender: str) -> Dict[str, float]:
        """Lấy giới hạn phần trăm lipid."""
        gender_vi = "Nam" if gender == "Male" else "Nữ"
        
        min_result = self.kb.query_nutrient("Lipid_Percent_Min", gender, age)
        max_result = self.kb.query_nutrient("Lipid_Percent_Max", gender, age)
        
        if min_result:
            self._add_step(
                title="Tra cứu Lipid_Percent_Min",
                description="Áp dụng luật: Tính Lipid_Percent_Min",
                formula="Tra Lipid_Percent_Min từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Lipid_Percent_Min",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=min_result["value"],
                unit="%",
                explanation="Nguồn: Nutrient_KB.csv - Giới hạn dưới phần trăm lipid"
            )
        
        if max_result:
            self._add_step(
                title="Tra cứu Lipid_Percent_Max",
                description="Áp dụng luật: Tính Lipid_Percent_Max",
                formula="Tra Lipid_Percent_Max từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Lipid_Percent_Max",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=max_result["value"],
                unit="%",
                explanation="Nguồn: Nutrient_KB.csv - Giới hạn trên phần trăm lipid"
            )
        
        return {
            "min": min_result["value"] if min_result else MACRO_BOUNDS["lipid"]["min"],
            "max": max_result["value"] if max_result else MACRO_BOUNDS["lipid"]["max"]
        }
    
    def _get_glucid_bounds(self, age: float, gender: str) -> Dict[str, float]:
        """Lấy giới hạn phần trăm glucid."""
        gender_vi = "Nam" if gender == "Male" else "Nữ"
        
        min_result = self.kb.query_nutrient("Glucid_Percent_Min", gender, age)
        max_result = self.kb.query_nutrient("Glucid_Percent_Max", gender, age)
        
        if min_result:
            self._add_step(
                title="Tra cứu Glucid_Percent_Min",
                description="Áp dụng luật: Tính Glucid_Percent_Min",
                formula="Tra Glucid_Percent_Min từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Glucid_Percent_Min",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=min_result["value"],
                unit="%",
                explanation="Nguồn: Nutrient_KB.csv - Giới hạn dưới phần trăm glucid"
            )
        
        if max_result:
            self._add_step(
                title="Tra cứu Glucid_Percent_Max",
                description="Áp dụng luật: Tính Glucid_Percent_Max",
                formula="Tra Glucid_Percent_Max từ Nutrient_KB.csv",
                inputs={
                    "chất_dinh_dưỡng": "Glucid_Percent_Max",
                    "giới_tính": gender_vi,
                    "tuổi": age
                },
                calculation=f"Tìm hàng có: Gender={gender}, Age_Min≤{age:.2f}≤Age_Max",
                result=max_result["value"],
                unit="%",
                explanation="Nguồn: Nutrient_KB.csv - Giới hạn trên phần trăm glucid"
            )
        
        return {
            "min": min_result["value"] if min_result else MACRO_BOUNDS["glucid"]["min"],
            "max": max_result["value"] if max_result else MACRO_BOUNDS["glucid"]["max"]
        }
    
    def _calculate_macronutrient(
        self,
        nutrient: str,
        percent: float,
        energy: float,
        kcal_per_g: float,
        condition: str,
        weight: float,
        age: float,
        gender: str
    ) -> Tuple[float, float]:
        """Tính chất đa lượng theo gram."""
        base_g = (percent / 100) * energy / kcal_per_g
        
        nutrient_vi = {"Protein": "Protein (Đạm)", "Lipid": "Lipid (Chất béo)", "Glucid": "Glucid (Đường bột)"}
        
        # Bước 1: Tính giá trị cơ bản từ phần trăm năng lượng
        self._add_step(
            title=f"Tính {nutrient_vi.get(nutrient, nutrient)} từ phần trăm năng lượng",
            description=f"Áp dụng luật: Tính {nutrient}",
            formula=f"{nutrient} (g) = Phần_trăm × Năng_lượng / {kcal_per_g}",
            inputs={
                "phần_trăm": percent,
                "năng_lượng": energy,
                "kcal_mỗi_g": kcal_per_g
            },
            calculation=f"{nutrient} = {percent}% × {energy:.1f} / {kcal_per_g}",
            result=round(base_g, 1),
            unit="g/ngày",
            explanation=f"{percent}% năng lượng được chuyển thành {nutrient.lower()}"
        )
        
        # Bước 2: Kiểm tra và cộng thêm bổ sung cho tình trạng đặc biệt
        adjustment = self.kb.query_nutrient_addition(nutrient, condition)
        adj_g = adjustment["value"] if adjustment else 0
        
        if adj_g > 0:
            total_g = base_g + adj_g
            self._add_step(
                title=f"Bổ sung {nutrient_vi.get(nutrient, nutrient)} cho {self._get_condition_vi(condition)}",
                description="Áp dụng luật: Tính lượng Add cho Condition đặc biệt",
                formula=f"{nutrient}_final = {nutrient}_base + Add",
                inputs={
                    "chất_dinh_dưỡng": nutrient,
                    "tình_trạng": self._get_condition_vi(condition),
                    "giá_trị_cơ_bản": round(base_g, 1),
                    "giá_trị_bổ_sung": adj_g
                },
                calculation=f"{nutrient} = {base_g:.1f} + {adj_g}",
                result=round(total_g, 1),
                unit="g/ngày",
                explanation=f"Nguồn: Nutrient_Add.csv - Bổ sung cho {self._get_condition_vi(condition)}"
            )
        else:
            total_g = base_g
        
        return total_g, adj_g
    
    def _calculate_water(self, age: float, weight: float) -> float:
        """Tính nhu cầu nước."""
        water_ml = self.kb.query_water_requirement(age, weight)
        
        if water_ml is None:
            water_ml = 35 * weight
        
        # Xác định nguồn dữ liệu theo luật
        if age < 10:
            source = "Water_Children.csv"
            rule_description = "Áp dụng luật: Tính Water (trẻ em < 10 tuổi)"
            formula = "Kiểm tra mức cân nặng và tính: Water = Lượng_cơ_bản + Water_theo_mức × (Weight - mức_Weight)"
        else:
            source = "Water.csv"
            rule_description = "Áp dụng luật: Tính Water (người lớn ≥ 10 tuổi)"
            formula = "Water = Water_theo_tuổi × Weight"
        
        self._add_step(
            title="Tra cứu nhu cầu nước",
            description=rule_description,
            formula=formula,
            inputs={"tuổi": age, "cân_nặng": weight},
            calculation=f"Tra bảng {source} với tuổi={age:.2f}, cân nặng={weight}kg",
            result=round(water_ml, 0),
            unit="ml/ngày",
            explanation=f"Nguồn: {source} - Nhu cầu nước điều chỉnh theo độ tuổi và cân nặng"
        )
        
        return water_ml
    
    def recalculate_macros(
        self,
        recommendation: NutritionRecommendation,
        protein_percent: float,
        lipid_percent: float,
        glucid_percent: float
    ) -> NutritionRecommendation:
        """
        Tính lại chất đa lượng với tỷ lệ mới.
        KHÔNG tính lại BMR hoặc TEE.
        """
        total = protein_percent + lipid_percent + glucid_percent
        if abs(total - 100) > 0.1:
            raise ValueError(f"Tổng phần trăm phải bằng 100%, hiện tại: {total}%")
        
        energy = recommendation.final_energy
        
        protein_g = (protein_percent / 100) * energy / ENERGY_CONVERSION["protein"]
        lipid_g = (lipid_percent / 100) * energy / ENERGY_CONVERSION["lipid"]
        glucid_g = (glucid_percent / 100) * energy / ENERGY_CONVERSION["glucid"]
        
        return NutritionRecommendation(
            user_profile=recommendation.user_profile,
            bmr=recommendation.bmr,
            pal=recommendation.pal,
            tee=recommendation.tee,
            energy_adjustment=recommendation.energy_adjustment,
            final_energy=recommendation.final_energy,
            protein_g=round(protein_g, 1),
            protein_percent=protein_percent,
            lipid_g=round(lipid_g, 1),
            lipid_percent=lipid_percent,
            glucid_g=round(glucid_g, 1),
            glucid_percent=glucid_percent,
            all_nutrients=recommendation.all_nutrients,
            water_ml=recommendation.water_ml,
            reasoning_steps=recommendation.reasoning_steps,
            protein_min_percent=recommendation.protein_min_percent,
            protein_max_percent=recommendation.protein_max_percent,
            lipid_min_percent=recommendation.lipid_min_percent,
            lipid_max_percent=recommendation.lipid_max_percent,
            glucid_min_percent=recommendation.glucid_min_percent,
            glucid_max_percent=recommendation.glucid_max_percent
        )
