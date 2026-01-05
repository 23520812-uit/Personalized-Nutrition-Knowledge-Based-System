"""
Ứng dụng Hệ thống Chuyên gia Tư vấn Dinh dưỡng.
Giao diện tương tác để đưa ra khuyến nghị dinh dưỡng cá nhân hóa.
"""

import streamlit as st
from datetime import date, datetime
import sys
from pathlib import Path
import pandas as pd

# Thêm src vào path
sys.path.insert(0, str(Path(__file__).parent))

from src.user_input import UserProfile, Gender, ActivityLevel, Condition, parse_date
from src.reasoning_engine import ReasoningEngine, NutritionRecommendation
from src.knowledge_base import get_knowledge_base
from src.config import (
    ACTIVITY_LEVEL_DESCRIPTIONS,
    ACTIVITY_LEVEL_NAMES_VI,
    CONDITIONS,
    IRON_TYPES, ZINC_TYPES,
    REFERENCE,
    DEFAULT_MACRO_DISTRIBUTION,
    NUTRIENT_NAMES_VI,
    NUTRIENT_CATEGORIES,
    UNIT_NAMES_VI,
    MACRO_BOUNDS,
)

# Cấu hình trang
st.set_page_config(
    page_title="Hệ thống Tư vấn Dinh dưỡng",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS tùy chỉnh - Tương thích cả Light và Dark theme
st.markdown("""
<style>
    /* CSS Variables cho theme */
    :root {
        --primary-color: #1E88E5;
        --success-color: #4CAF50;
        --warning-color: #FF9800;
        --text-primary: inherit;
        --text-secondary: rgba(128, 128, 128, 0.8);
        --bg-card: rgba(30, 136, 229, 0.08);
        --bg-card-hover: rgba(30, 136, 229, 0.12);
        --border-color: rgba(30, 136, 229, 0.2);
        --border-light: rgba(128, 128, 128, 0.15);
        --bg-step: rgba(128, 128, 128, 0.05);
        --bg-rule: rgba(76, 175, 80, 0.08);
        --bg-warning: rgba(255, 152, 0, 0.1);
        --bg-detail: rgba(128, 128, 128, 0.08);
        --bg-table-header: rgba(245, 245, 245, 0.8);
    }
    
    /* Dark theme adjustments */
    @media (prefers-color-scheme: dark) {
        :root {
            --bg-card: rgba(30, 136, 229, 0.15);
            --bg-card-hover: rgba(30, 136, 229, 0.2);
            --border-color: rgba(30, 136, 229, 0.3);
            --border-light: rgba(128, 128, 128, 0.25);
            --bg-step: rgba(128, 128, 128, 0.1);
            --bg-rule: rgba(76, 175, 80, 0.12);
            --bg-warning: rgba(255, 152, 0, 0.15);
            --bg-detail: rgba(128, 128, 128, 0.12);
            --bg-table-header: rgba(60, 60, 60, 0.8);
        }
    }
    
    /* Streamlit dark theme detection */
    [data-testid="stAppViewContainer"][data-theme="dark"] {
        --bg-card: rgba(30, 136, 229, 0.15);
        --bg-card-hover: rgba(30, 136, 229, 0.2);
        --border-color: rgba(30, 136, 229, 0.3);
        --border-light: rgba(128, 128, 128, 0.25);
        --bg-step: rgba(128, 128, 128, 0.1);
        --bg-rule: rgba(76, 175, 80, 0.12);
        --bg-warning: rgba(255, 152, 0, 0.15);
        --bg-detail: rgba(128, 128, 128, 0.12);
        --bg-table-header: rgba(60, 60, 60, 0.8);
    }

    .main-header {
        font-size: 2.2rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 0.5rem;
        color: var(--primary-color);
    }
    .sub-header {
        font-size: 1rem;
        opacity: 0.8;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: var(--bg-card);
        padding: 1rem;
        border-radius: 0.75rem;
        margin: 0.5rem 0;
        border: 1px solid var(--border-color);
        transition: background 0.2s ease;
    }
    .metric-card:hover {
        background: var(--bg-card-hover);
    }
    .metric-card h3 {
        margin: 0 0 0.5rem 0;
        color: var(--primary-color);
        font-size: 1rem;
    }
    .metric-card h2 {
        margin: 0.3rem 0;
        font-size: 1.5rem;
    }
    .nutrient-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 0.5rem;
    }
    .nutrient-table th {
        text-align: left;
        padding: 0.5rem;
        border-bottom: 2px solid var(--border-color);
        font-weight: 600;
    }
    .nutrient-table td {
        padding: 0.4rem 0.5rem;
        border-bottom: 1px solid var(--border-light);
    }
    .nutrient-table tr td[style*="background"] {
        background: var(--bg-table-header) !important;
    }
    .nutrient-value {
        color: var(--primary-color);
        font-weight: bold;
        text-align: right;
    }
    .step-card {
        background: var(--bg-step);
        border-left: 4px solid var(--primary-color);
        padding: 1rem;
        margin: 0.75rem 0;
        border-radius: 0 0.5rem 0.5rem 0;
    }
    .step-card h4 {
        margin: 0 0 0.5rem 0;
        color: var(--primary-color);
    }
    .rule-card {
        background: var(--bg-rule);
        border: 1px solid rgba(76, 175, 80, 0.3);
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .rule-card h4 {
        margin: 0 0 0.5rem 0;
        color: var(--success-color);
    }
    .rule-card p {
        margin: 0.2rem 0;
        font-size: 0.9rem;
    }
    .detail-box {
        background: var(--bg-detail);
        padding: 0.6rem;
        border-radius: 0.4rem;
        margin: 0.3rem 0;
        font-size: 0.85rem;
        border: 1px solid var(--border-light);
    }
    .detail-box p {
        margin: 0.2rem 0;
    }
    .disclaimer-text {
        background: var(--bg-warning);
        border: 1px solid rgba(255, 152, 0, 0.3);
        padding: 1rem;
        border-radius: 0.5rem;
        font-size: 0.9rem;
    }
    /* Macro bounds visualization */
    .macro-bounds-bar {
        position: relative;
        height: 8px;
        background: var(--border-light);
        border-radius: 4px;
        margin: 8px 0;
    }
    .macro-bounds-segment {
        position: absolute;
        height: 100%;
        border-radius: 4px;
    }
    .macro-bounds-label {
        font-size: 0.7rem;
        color: var(--text-secondary);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Khởi tạo các biến session state."""
    if 'recommendation' not in st.session_state:
        st.session_state.recommendation = None
    if 'profile' not in st.session_state:
        st.session_state.profile = None
    if 'show_results' not in st.session_state:
        st.session_state.show_results = False
    if 'protein_percent' not in st.session_state:
        st.session_state.protein_percent = DEFAULT_MACRO_DISTRIBUTION["protein"]
    if 'lipid_percent' not in st.session_state:
        st.session_state.lipid_percent = DEFAULT_MACRO_DISTRIBUTION["lipid"]
    if 'glucid_percent' not in st.session_state:
        st.session_state.glucid_percent = DEFAULT_MACRO_DISTRIBUTION["glucid"]


def get_macro_bounds(gender: str, age: float, weight: float, energy: float):
    """
    Tra cứu giới hạn min/max cho các chất đa lượng từ Nutrient_KB.
    
    Tính Protein_Percent_Min theo công thức:
    1. Tra Protein tương ứng từ Nutrient_KB.csv
    2. Tính Protein_Weight = Protein × Weight
    3. Tính Protein_Weight_Percent_Min = Protein_Weight × 4 / Energy
    4. Protein_Percent_Min = Protein_Weight_Percent_Min
    """
    kb = get_knowledge_base()
    
    # Protein bounds
    protein_per_kg = kb.query_nutrient("Protein", gender, age)
    protein_max_kb = kb.query_nutrient("Protein_Percent_Max", gender, age)
    
    # Tính Protein_Percent_Min từ cân nặng theo công thức mới
    # Protein_Weight = Protein × Weight
    # Protein_Weight_Percent_Min = Protein_Weight × 4 / Energy
    if protein_per_kg and energy > 0:
        protein_weight = protein_per_kg["value"] * weight  # g
        protein_min_calc = (protein_weight * 4 / energy) * 100  # %
        # Đảm bảo protein_min không nhỏ hơn 10% (ngưỡng tối thiểu khuyến nghị)
        protein_min = max(protein_min_calc, MACRO_BOUNDS["protein"]["min"])
    else:
        protein_min = MACRO_BOUNDS["protein"]["min"]
    
    protein_max = protein_max_kb["value"] if protein_max_kb else MACRO_BOUNDS["protein"]["max"]
    
    # Lipid bounds
    lipid_min_kb = kb.query_nutrient("Lipid_Percent_Min", gender, age)
    lipid_max_kb = kb.query_nutrient("Lipid_Percent_Max", gender, age)
    lipid_min = lipid_min_kb["value"] if lipid_min_kb else MACRO_BOUNDS["lipid"]["min"]
    lipid_max = lipid_max_kb["value"] if lipid_max_kb else MACRO_BOUNDS["lipid"]["max"]
    
    # Glucid bounds
    glucid_min_kb = kb.query_nutrient("Glucid_Percent_Min", gender, age)
    glucid_max_kb = kb.query_nutrient("Glucid_Percent_Max", gender, age)
    glucid_min = glucid_min_kb["value"] if glucid_min_kb else MACRO_BOUNDS["glucid"]["min"]
    glucid_max = glucid_max_kb["value"] if glucid_max_kb else MACRO_BOUNDS["glucid"]["max"]
    
    return {
        "protein": {"min": round(protein_min, 1), "max": round(protein_max, 1)},
        "lipid": {"min": round(lipid_min, 1), "max": round(lipid_max, 1)},
        "glucid": {"min": round(glucid_min, 1), "max": round(glucid_max, 1)}
    }


def render_sidebar():
    """Hiển thị thanh nhập liệu bên trái."""
    st.sidebar.markdown("## Thông tin cá nhân")
    
    # Ngày sinh
    st.sidebar.markdown("#### 1. Ngày sinh")
    col1, col2, col3 = st.sidebar.columns(3)
    with col1:
        day = st.number_input("Ngày", min_value=1, max_value=31, value=1, label_visibility="collapsed")
    with col2:
        month = st.number_input("Tháng", min_value=1, max_value=12, value=1, label_visibility="collapsed")
    with col3:
        year = st.number_input("Năm", min_value=1920, max_value=2026, value=2000, label_visibility="collapsed")
    st.sidebar.caption("Ngày / Tháng / Năm")
    
    try:
        dob = date(year, month, day)
    except ValueError:
        st.sidebar.error("Ngày không hợp lệ")
        dob = date(2000, 1, 1)
    
    # Giới tính
    st.sidebar.markdown("#### 2. Giới tính")
    gender = st.sidebar.radio("Giới tính", ["Nam", "Nữ"], horizontal=True, label_visibility="collapsed")
    gender_enum = Gender.MALE if gender == "Nam" else Gender.FEMALE
    
    # Cân nặng và chiều cao
    st.sidebar.markdown("#### 3. Thể trạng")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        weight = st.number_input("Cân nặng (kg)", min_value=1.0, max_value=300.0, value=60.0, step=0.5)
    with col2:
        height = st.number_input("Chiều cao (cm)", min_value=30.0, max_value=250.0, value=165.0, step=0.5)
    
    # Mức độ hoạt động
    st.sidebar.markdown("#### 4. Mức độ hoạt động")
    activity_options = {"Nhẹ": ActivityLevel.LOW, "Vừa": ActivityLevel.MODERATE, "Nặng": ActivityLevel.HIGH}
    activity_choice = st.sidebar.selectbox("Hoạt động", list(activity_options.keys()), index=1, label_visibility="collapsed")
    activity_level = activity_options[activity_choice]
    
    # Chi tiết mức hoạt động
    level_name = activity_level.value
    st.sidebar.markdown(f"""<div class="detail-box">
        <p><b>{ACTIVITY_LEVEL_DESCRIPTIONS[level_name]['general']}</b></p>
        <p><i>Nam:</i> {ACTIVITY_LEVEL_DESCRIPTIONS[level_name]['Male']}</p>
        <p><i>Nữ:</i> {ACTIVITY_LEVEL_DESCRIPTIONS[level_name]['Female']}</p>
    </div>""", unsafe_allow_html=True)
    
    # Tình trạng sinh lý
    condition = Condition.NORMAL
    is_menstruating = False
    
    if gender_enum == Gender.FEMALE:
        st.sidebar.markdown("#### 5. Tình trạng sinh lý")
        condition_map = {
            "Bình thường": Condition.NORMAL,
            "Mang thai 3 tháng đầu": Condition.PREGNANT_T1,
            "Mang thai 3 tháng giữa": Condition.PREGNANT_T2,
            "Mang thai 3 tháng cuối": Condition.PREGNANT_T3,
            "Cho con bú 6 tháng đầu": Condition.LACTATING_T1,
            "Cho con bú sau 6 tháng": Condition.LACTATING_T2
        }
        condition_choice = st.sidebar.selectbox("Tình trạng", list(condition_map.keys()), label_visibility="collapsed")
        condition = condition_map[condition_choice]
        
        # Tính tuổi để kiểm tra điều kiện kinh nguyệt
        ref_date_check = date.today()
        age_check = (ref_date_check - dob).days / 365.25
        
        # Khi mang thai thì không có kinh nguyệt
        is_pregnant = condition in [Condition.PREGNANT_T1, Condition.PREGNANT_T2, Condition.PREGNANT_T3]
        is_lactating = condition in [Condition.LACTATING_T1, Condition.LACTATING_T2]
        
        # Cho phép tick kinh nguyệt ở:
        # - Độ tuổi có trong KB: 10-14.999 và 50-69.999 (theo Nutrient_KB.csv có Menses=Yes)
        # - Hoặc đang cho con bú (Lactating cũng có Menses=Yes trong KB)
        is_menstruating_age = (10 <= age_check < 15) or (50 <= age_check < 70)
        can_menstruate = not is_pregnant and (is_menstruating_age or is_lactating)
        
        # Xác định help text
        if is_pregnant:
            help_text = "Không áp dụng khi mang thai"
        elif is_lactating:
            help_text = "Chọn nếu đang có kinh nguyệt (khi cho con bú)"
        elif not is_menstruating_age:
            help_text = "Chỉ áp dụng cho độ tuổi 10-14 hoặc 50-69"
        else:
            help_text = "Chọn nếu đang có kinh nguyệt"
        
        is_menstruating = st.sidebar.checkbox(
            "Đang có kinh nguyệt",
            disabled=not can_menstruate,
            help=help_text
        )
        # Đảm bảo không check khi không đủ điều kiện
        if not can_menstruate:
            is_menstruating = False
    
    # Sử dụng tất cả loại hấp thu (sẽ hiển thị trong output)
    iron_type = "Iron_10"  # Mặc định, nhưng sẽ hiển thị tất cả trong output
    zinc_type = "Zinc_Moderate"  # Mặc định, nhưng sẽ hiển thị tất cả trong output
    
    # Phân bổ chất đa lượng
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Phân bổ chất đa lượng")
    
    # Tính tuổi để tra cứu bounds
    ref_date = date.today()
    age = (ref_date - dob).days / 365.25
    gender_str = "Male" if gender_enum == Gender.MALE else "Female"
    
    # Tính năng lượng ước tính để tra cứu protein bounds
    kb = get_knowledge_base()
    energy_per_kg = kb.query_nutrient("Energy", gender_str, age)
    pal = kb.query_activity_level(activity_level.value, age) or 1.75
    estimated_energy = (energy_per_kg["value"] if energy_per_kg else 30) * weight * pal
    
    # Lấy giới hạn từ KB
    bounds = get_macro_bounds(gender_str, age, weight, estimated_energy)
    
    # Tính các ngưỡng giới hạn cho slider
    p_min, p_max = bounds["protein"]["min"], bounds["protein"]["max"]
    l_min, l_max = bounds["lipid"]["min"], bounds["lipid"]["max"]
    g_min, g_max = bounds["glucid"]["min"], bounds["glucid"]["max"]
    
    st.sidebar.caption(f"Điều chỉnh phân bổ (tổng phải = 100%)")
    
    # Hiển thị ngưỡng khuyến nghị
    st.sidebar.markdown(f"""
    <div style="font-size: 0.7rem; color: #666; display: flex; justify-content: space-between; margin-bottom: 2px;">
        <span style="color: #e74c3c;">P: {p_min:.0f}-{p_max:.0f}%</span>
        <span style="color: #f39c12;">L: {l_min:.0f}-{l_max:.0f}%</span>
        <span style="color: #3498db;">G: {g_min:.0f}-{g_max:.0f}%</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Lấy giá trị mặc định từ session state
    default_p = st.session_state.protein_percent
    default_l = st.session_state.lipid_percent
    default_g = st.session_state.glucid_percent
    
    # Clamp giá trị mặc định theo ngưỡng
    default_p = max(p_min, min(p_max, default_p))
    default_l = max(l_min, min(l_max, default_l))
    default_g = max(g_min, min(g_max, default_g))
    
    # Đảm bảo min < max cho slider (thêm 0.1 nếu bằng nhau)
    p_max_slider = p_max if p_max > p_min else p_min + 1
    l_max_slider = l_max if l_max > l_min else l_min + 1
    g_max_slider = g_max if g_max > g_min else g_min + 1
    
    # Slider cho Protein
    protein_percent = st.sidebar.slider(
        f"Protein ({p_min:.0f}% - {p_max:.0f}%)",
        min_value=float(p_min),
        max_value=float(p_max_slider),
        value=float(default_p),
        step=1.0,
        key="protein_slider"
    )
    
    # Slider cho Lipid
    lipid_percent = st.sidebar.slider(
        f"Lipid ({l_min:.0f}% - {l_max:.0f}%)",
        min_value=float(l_min),
        max_value=float(l_max_slider),
        value=float(default_l),
        step=1.0,
        key="lipid_slider"
    )
    
    # Slider cho Glucid
    glucid_percent = st.sidebar.slider(
        f"Glucid ({g_min:.0f}% - {g_max:.0f}%)",
        min_value=float(g_min),
        max_value=float(g_max_slider),
        value=float(default_g),
        step=1.0,
        key="glucid_slider"
    )
    
    # Kiểm tra tổng = 100%
    total = protein_percent + lipid_percent + glucid_percent
    
    if abs(total - 100) > 0.1:
        st.sidebar.warning(f"Tổng = {total:.0f}% (phải = 100%)")
    else:
        st.sidebar.success(f"Tổng = {total:.0f}%")
    
    # Cập nhật session state
    st.session_state.protein_percent = protein_percent
    st.session_state.lipid_percent = lipid_percent
    st.session_state.glucid_percent = glucid_percent
    
    # Nút tính toán
    st.sidebar.markdown("---")
    if st.sidebar.button("Tính toán khuyến nghị", type="primary", use_container_width=True):
        st.session_state.show_results = True
    
    return {
        "dob": dob, "gender": gender_enum, "weight": weight, "height": height,
        "activity_level": activity_level, "condition": condition,
        "is_menstruating": is_menstruating, "iron_type": iron_type, "zinc_type": zinc_type,
        "protein_percent": protein_percent, "lipid_percent": lipid_percent, "glucid_percent": glucid_percent,
        "bounds": bounds
    }


def render_intro():
    """Hiển thị trang giới thiệu."""
    st.markdown('<p class="main-header">Hệ thống Tư vấn Dinh dưỡng</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Dựa trên Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam 2016</p>', unsafe_allow_html=True)
    
    st.markdown("""
    ### Hệ thống Chuyên gia Dinh dưỡng
    
    Hệ thống này sử dụng cơ sở tri thức từ **"Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016"** 
    để tính toán và đưa ra khuyến nghị dinh dưỡng cá nhân hóa.
    
    **Hệ thống sẽ tính toán:**
    - Nhu cầu năng lượng (BMR, TEE)
    - Phân bổ chất đa lượng (Protein, Lipid, Glucid)
    - Nhu cầu vi chất dinh dưỡng (Vitamin, Khoáng chất, Axit amin)
    - Nhu cầu nước hàng ngày
    
    **Nhập thông tin cá nhân ở thanh bên trái và nhấn "Tính toán khuyến nghị" để bắt đầu.**
    """)
    
    st.info(f"**Nguồn:** {REFERENCE['source']} | {REFERENCE['organization']}")


def render_user_summary(profile: UserProfile):
    """Hiển thị tóm tắt thông tin người dùng."""
    cols = st.columns(4)
    with cols[0]:
        st.metric("Tuổi", f"{profile.calculate_decimal_age():.1f} năm")
    with cols[1]:
        st.metric("Giới tính", "Nam" if profile.gender == Gender.MALE else "Nữ")
    with cols[2]:
        st.metric("BMI", f"{profile.calculate_bmi():.1f}", help=profile.get_bmi_category())
    with cols[3]:
        st.metric("Tình trạng", CONDITIONS.get(profile.condition.value, "Bình thường"))


def render_energy_results(rec: NutritionRecommendation):
    """Hiển thị kết quả năng lượng."""
    st.markdown("### Nhu cầu năng lượng")
    cols = st.columns(4)
    with cols[0]:
        st.metric("BMR", f"{rec.bmr:.0f} kcal/ngày", help="Năng lượng cơ bản")
    with cols[1]:
        st.metric("PAL", f"{rec.pal:.2f}", help="Hệ số hoạt động")
    with cols[2]:
        st.metric("TEE", f"{rec.tee:.0f} kcal/ngày", help="Tổng năng lượng tiêu hao")
    with cols[3]:
        delta = f"+{rec.energy_adjustment:.0f}" if rec.energy_adjustment > 0 else None
        st.metric("Khuyến nghị", f"{rec.final_energy:.0f} kcal/ngày", delta=delta)


def render_macro_results(rec: NutritionRecommendation, inputs: dict):
    """Hiển thị kết quả chất đa lượng (không có slider - slider đã ở sidebar)."""
    st.markdown("### Phân bổ chất đa lượng")
    
    # Lấy phần trăm từ inputs (đã nhập từ sidebar)
    protein_percent = inputs["protein_percent"]
    lipid_percent = inputs["lipid_percent"]
    glucid_percent = inputs["glucid_percent"]
    bounds = inputs["bounds"]
    
    # Hiển thị thông tin giới hạn
    st.caption(f"""
    Giới hạn đã tra cứu từ Nutrient_KB: 
    Protein: {bounds['protein']['min']:.0f}%-{bounds['protein']['max']:.0f}% | 
    Lipid: {bounds['lipid']['min']:.0f}%-{bounds['lipid']['max']:.0f}% | 
    Glucid: {bounds['glucid']['min']:.0f}%-{bounds['glucid']['max']:.0f}%
    """)
    
    # Tính gram
    energy = rec.final_energy
    protein_g = (protein_percent / 100) * energy / 4
    lipid_g = (lipid_percent / 100) * energy / 9
    glucid_g = (glucid_percent / 100) * energy / 4
    
    # Hiển thị kết quả
    cols = st.columns(3)
    with cols[0]:
        st.markdown(f"""<div class="metric-card">
            <h3>Protein</h3>
            <h2>{protein_g:.1f} g/ngày</h2>
            <p>{protein_percent:.1f}% ({protein_g * 4:.0f} kcal)</p>
        </div>""", unsafe_allow_html=True)
    with cols[1]:
        st.markdown(f"""<div class="metric-card">
            <h3>Lipid</h3>
            <h2>{lipid_g:.1f} g/ngày</h2>
            <p>{lipid_percent:.1f}% ({lipid_g * 9:.0f} kcal)</p>
        </div>""", unsafe_allow_html=True)
    with cols[2]:
        st.markdown(f"""<div class="metric-card">
            <h3>Glucid</h3>
            <h2>{glucid_g:.1f} g/ngày</h2>
            <p>{glucid_percent:.1f}% ({glucid_g * 4:.0f} kcal)</p>
        </div>""", unsafe_allow_html=True)


def get_unit_vi(unit: str) -> str:
    """Chuyển đổi đơn vị sang tiếng Việt."""
    return UNIT_NAMES_VI.get(unit, unit) if unit else ""


def render_nutrients(rec: NutritionRecommendation):
    """Hiển thị tất cả chất dinh dưỡng theo nhóm."""
    st.markdown("### Vi chất dinh dưỡng")
    
    if not hasattr(rec, 'all_nutrients') or not rec.all_nutrients:
        st.warning("Không có dữ liệu vi chất.")
        return
    
    # Lấy KB để tra cứu description
    kb = get_knowledge_base()
    
    # Nước
    st.markdown(f"""<div class="metric-card">
        <h3>Nước</h3>
        <h2>{rec.water_ml:.0f} ml/ngày ({rec.water_ml/1000:.1f} lít)</h2>
    </div>""", unsafe_allow_html=True)
    
    # Các nhóm chất
    categories_to_show = [
        ("amino_acids", "Axit amin thiết yếu"),
        ("fatty_acids", "Axit béo thiết yếu"),
        ("fiber", "Chất xơ"),
        ("macro_minerals", "Khoáng chất đa lượng"),
        ("micro_minerals", "Khoáng chất vi lượng"),
        ("fat_soluble_vitamins", "Vitamin tan trong dầu"),
        ("water_soluble_vitamins", "Vitamin tan trong nước"),
        ("electrolytes", "Chất điện giải")
    ]
    
    for cat_key, cat_display in categories_to_show:
        if cat_key not in NUTRIENT_CATEGORIES:
            continue
        
        cat_nutrients = NUTRIENT_CATEGORIES[cat_key]["nutrients"]
        available = [n for n in cat_nutrients if n in rec.all_nutrients]
        
        if not available:
            continue
        
        # Xử lý đặc biệt cho khoáng chất vi lượng (hiển thị tất cả Iron và Zinc với chú thích)
        if cat_key == "micro_minerals":
            rows = []
            iron_types = ["Iron_10", "Iron_15"]
            zinc_types = ["Zinc_Poor", "Zinc_Moderate", "Zinc_Good"]
            
            # Hiển thị tất cả loại Sắt với chú thích
            iron_available = [n for n in iron_types if n in rec.all_nutrients]
            if iron_available:
                rows.append('<tr><td colspan="3" style="background:#f5f5f5;font-weight:bold;padding-top:10px;">Sắt (theo mức hấp thu)</td></tr>')
                for nutrient in iron_available:
                    result = rec.all_nutrients[nutrient]
                    # Lấy mô tả từ Nutrient_Details.csv
                    description = kb.get_nutrient_description(nutrient)
                    if description:
                        note = description
                    else:
                        # Fallback nếu không có trong KB
                        note = nutrient
                    value_str = f"{result.value:.1f}"
                    unit_vi = get_unit_vi(result.unit)
                    # Hiển thị ghi chú kinh nguyệt nếu được tính với menses=True
                    menses_note = " <b>(có kinh nguyệt)</b>" if hasattr(result, 'menses') and result.menses else ""
                    rows.append(f'<tr><td style="padding-left:15px;font-size:0.85rem;">{note}{menses_note}</td><td class="nutrient-value">{value_str}</td><td>{unit_vi}</td></tr>')
            
            # Hiển thị tất cả loại Kẽm với chú thích
            zinc_available = [n for n in zinc_types if n in rec.all_nutrients]
            if zinc_available:
                rows.append('<tr><td colspan="3" style="background:#f5f5f5;font-weight:bold;padding-top:10px;">Kẽm (theo mức hấp thu)</td></tr>')
                for nutrient in zinc_available:
                    result = rec.all_nutrients[nutrient]
                    # Lấy mô tả từ Nutrient_Details.csv
                    description = kb.get_nutrient_description(nutrient)
                    if description:
                        note = description
                    else:
                        # Fallback nếu không có trong KB
                        note = nutrient
                    value_str = f"{result.value:.1f}"
                    unit_vi = get_unit_vi(result.unit)
                    rows.append(f'<tr><td style="padding-left:15px;font-size:0.85rem;">{note}</td><td class="nutrient-value">{value_str}</td><td>{unit_vi}</td></tr>')
            
            # Các khoáng chất khác
            other_minerals = [n for n in available if n not in iron_types and n not in zinc_types]
            for nutrient in other_minerals:
                result = rec.all_nutrients[nutrient]
                name_vi = NUTRIENT_NAMES_VI.get(nutrient, nutrient)
                unit_vi = get_unit_vi(result.unit)
                value_str = f"{result.value:.1f}" if result.value >= 1 else f"{result.value:.3f}"
                rows.append(f'<tr><td>{name_vi}</td><td class="nutrient-value">{value_str}</td><td>{unit_vi}</td></tr>')
            
            st.markdown(f"""<div class="metric-card">
                <h3>{cat_display}</h3>
                <table class="nutrient-table">
                    <thead><tr><th>Chất</th><th style="text-align:right">Giá trị</th><th>Đơn vị</th></tr></thead>
                    <tbody>{"".join(rows)}</tbody>
                </table>
            </div>""", unsafe_allow_html=True)
        else:
            # Tạo bảng HTML cho các nhóm khác
            rows = []
            for nutrient in available:
                result = rec.all_nutrients[nutrient]
                name_vi = NUTRIENT_NAMES_VI.get(nutrient, nutrient)
                unit_vi = get_unit_vi(result.unit)
                value_str = f"{result.value:.1f}" if result.value >= 1 else f"{result.value:.3f}"
                rows.append(f'<tr><td>{name_vi}</td><td class="nutrient-value">{value_str}</td><td>{unit_vi}</td></tr>')
            
            st.markdown(f"""<div class="metric-card">
                <h3>{cat_display}</h3>
                <table class="nutrient-table">
                    <thead><tr><th>Chất</th><th style="text-align:right">Giá trị</th><th>Đơn vị</th></tr></thead>
                    <tbody>{"".join(rows)}</tbody>
                </table>
            </div>""", unsafe_allow_html=True)


def render_reasoning_steps(rec: NutritionRecommendation):
    """Hiển thị các bước tính toán."""
    st.markdown("### Các bước tính toán")
    
    for step in rec.reasoning_steps:
        formula_html = f'<p><b>Công thức:</b> <code>{step.formula}</code></p>' if step.formula else ''
        inputs_html = f'<p><b>Đầu vào:</b> {step.inputs}</p>' if step.inputs else ''
        calc_html = f'<p><b>Tính:</b> <code>{step.calculation}</code></p>' if step.calculation else ''
        explain_html = f'<p><i>{step.explanation}</i></p>' if step.explanation else ''
        
        st.markdown(f"""<div class="step-card">
            <h4>Bước {step.step_number}: {step.title}</h4>
            <p>{step.description}</p>
            {formula_html}{inputs_html}{calc_html}
            <p><b>Kết quả:</b> <span style="color:#1E88E5;font-weight:bold">{step.result} {step.unit or ''}</span></p>
            {explain_html}
        </div>""", unsafe_allow_html=True)


def render_rules():
    """Hiển thị tất cả các luật được áp dụng."""
    st.markdown("### Các luật trong hệ thống")
    
    rules = [
        ("Tính lượng Add cho Condition đặc biệt", [
            "Tra obj (NGOẠI TRỪ CÁC OBJ Percent) đang xét trong Nutrient_Add.csv",
            "Trả về nếu tìm thấy, không thì trả về 0"
        ]),
        ("Tính Energy", [
            "Xét Age có nằm trong độ tuổi 0-0.999 hay không?",
            "Nếu có thì tra Nutrient_KB.csv lấy Energy_Infant tương ứng",
            "Nếu không thì tra Nutrient_KB.csv lấy Energy tương ứng",
            "Tra value ứng với Activity_Level từ Activity_Level.csv",
            "Tính Energy = Energy tra từ Nutrient_KB × Weight × value ứng với Activity_Level + Add"
        ]),
        ("Tính Protein_Percent_Min", [
            "Tra Protein tương ứng từ Nutrient_KB.csv",
            "Tính Protein_Weight = Protein tương ứng từ Nutrient_KB.csv × Weight",
            "Tính Protein_Weight_Percent_Min = Protein_Weight × 4 / Energy x 100",
            "Protein_Percent_Min = Protein_Weight_Percent_Min"
        ]),
        ("Tính Protein_Percent_Max", [
            "Tra Protein_Percent_Max tương ứng từ Nutrient_KB.csv"
        ]),
        ("Tính Protein", [
            "Protein = Protein_Percent × Energy / 4 + Add"
        ]),
        ("Tính các Amino_Acid", [
            "Tra Amino_Acid cụ thể tương ứng từ Nutrient_KB.csv",
            "Amino_Acid cụ thể = Giá trị tra được × Weight + Add"
        ]),
        ("Tính Lipid_Percent_Min", [
            "Tra Lipid_Percent_Min tương ứng từ Nutrient_KB.csv"
        ]),
        ("Tính Lipid_Percent_Max", [
            "Tra Lipid_Percent_Max tương ứng từ Nutrient_KB.csv"
        ]),
        ("Tính Lipid", [
            "Lipid = Lipid_Percent × Energy / 9 + Add"
        ]),
        ("Tính LA", [
            "Tra LA tương ứng từ Nutrient_KB.csv",
            "LA = Giá trị tra được + Add"
        ]),
        ("Tính ALA", [
            "Tra ALA tương ứng từ Nutrient_KB.csv",
            "ALA = Giá trị tra được + Add"
        ]),
        ("Tính Glucid_Percent_Min", [
            "Tra Glucid_Percent_Min tương ứng từ Nutrient_KB.csv"
        ]),
        ("Tính Glucid_Percent_Max", [
            "Tra Glucid_Percent_Max tương ứng từ Nutrient_KB.csv"
        ]),
        ("Tính Glucid", [
            "Glucid = Glucid_Percent × Energy / 4 + Add"
        ]),
        ("Tính Fiber", [
            "Tra Fiber tương ứng từ Nutrient_KB.csv",
            "Fiber = Giá trị tra được + Add"
        ]),
        ("Tính các Macro_Mineral", [
            "Tra Macro_Mineral cụ thể tương ứng từ Nutrient_KB.csv",
            "Macro_Mineral cụ thể = Giá trị tra được + Add"
        ]),
        ("Tính các Micro_Mineral", [
            "Tra Micro_Mineral cụ thể tương ứng từ Nutrient_KB.csv",
            "Micro_Mineral cụ thể = Giá trị tra được + Add"
        ]),
        ("Tính các Fat-soluble_Vitamin", [
            "Tra Fat-soluble_Vitamin cụ thể tương ứng từ Nutrient_KB.csv",
            "Fat-soluble_Vitamin cụ thể = Giá trị tra được + Add"
        ]),
        ("Tính các Water-soluble_Vitamin", [
            "Tra Water-soluble_Vitamin cụ thể tương ứng từ Nutrient_KB.csv",
            "Water-soluble_Vitamin cụ thể = Giá trị tra được + Add"
        ]),
        ("Tính các Electrolyte", [
            "Tra Electrolyte cụ thể tương ứng từ Nutrient_KB.csv",
            "Electrolyte cụ thể = Giá trị tra được + Add"
        ]),
        ("Tính Water", [
            "Xét Age có thuộc 0.0-9.999 hay không?",
            "Nếu có thì tra Water tương ứng với mức Weight từ Water_Children.csv",
            "Water = Lượng Water tính sẵn từ các mức trước đó + Water tương ứng với mức Weight × (Weight - mức Weight)",
            "  → 0 + Water × (Weight - 0) nếu Weight < 10",
            "  → 1000 + Water × (Weight - 10) nếu 10 ≤ Weight < 20",
            "  → 1500 + Water × (Weight - 20) nếu Weight ≥ 20",
            "  (Hiệu số Weight lấy phần nguyên)",
            "Nếu không thì tra Water tương ứng với Age từ Water.csv",
            "Water = Water tương ứng với Age từ Water.csv × Weight"
        ])
    ]
    
    for title, steps in rules:
        steps_html = "".join([f"<p>{i+1}. {s}</p>" for i, s in enumerate(steps)])
        st.markdown(f"""<div class="rule-card">
            <h4>{title}</h4>
            {steps_html}
        </div>""", unsafe_allow_html=True)


def render_disclaimer():
    """Hiển thị cảnh báo."""
    st.markdown("---")
    disclaimer_text = """**LƯU Ý QUAN TRỌNG:** Hệ thống này chỉ mang tính chất tham khảo và giáo dục, 
    dựa trên "Nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam – 2016". 
    Kết quả không thay thế cho tư vấn y tế chuyên nghiệp. 
    Vui lòng tham khảo ý kiến bác sĩ hoặc chuyên gia dinh dưỡng trước khi thay đổi chế độ ăn uống."""
    st.warning(disclaimer_text)
    st.caption(f"Nguồn: {REFERENCE['source']} | {REFERENCE['organization']}")


def main():
    """Điểm khởi đầu của ứng dụng."""
    init_session_state()
    
    # Sidebar
    inputs = render_sidebar()
    
    # Nếu chưa có kết quả, hiển thị intro
    if not st.session_state.show_results:
        render_intro()
        return
    
    # Tính toán
    try:
        profile = UserProfile(
            date_of_birth=inputs["dob"],
            gender=inputs["gender"],
            weight=inputs["weight"],
            height=inputs["height"],
            activity_level=inputs["activity_level"],
            condition=inputs["condition"],
            is_menstruating=inputs["is_menstruating"]
        )
        
        engine = ReasoningEngine()
        rec = engine.calculate_recommendation(
            profile=profile,
            protein_percent=inputs["protein_percent"],
            lipid_percent=inputs["lipid_percent"],
            glucid_percent=inputs["glucid_percent"],
            iron_type=inputs["iron_type"],
            zinc_type=inputs["zinc_type"]
        )
        
        st.session_state.profile = profile
        st.session_state.recommendation = rec
        
    except Exception as e:
        st.error(f"Lỗi: {str(e)}")
        return
    
    # Header
    st.markdown('<p class="main-header">Kết quả Tư vấn Dinh dưỡng</p>', unsafe_allow_html=True)
    
    # Tabs chính
    tab1, tab2 = st.tabs(["Khuyến nghị Dinh dưỡng", "Chi tiết Suy luận"])
    
    with tab1:
        render_user_summary(profile)
        st.markdown("---")
        render_energy_results(rec)
        st.markdown("---")
        render_macro_results(rec, inputs)
        st.markdown("---")
        render_nutrients(rec)
        render_disclaimer()
    
    with tab2:
        sub_tab1, sub_tab2 = st.tabs(["Các bước tính toán", "Luật áp dụng"])
        with sub_tab1:
            render_reasoning_steps(rec)
        with sub_tab2:
            render_rules()


if __name__ == "__main__":
    main()
