"""
User Input Data Structures for the Nutrition Expert System.
Handles user profile validation and processing.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional, Literal
from enum import Enum


class Gender(str, Enum):
    """Gender enumeration."""
    MALE = "Male"
    FEMALE = "Female"


class ActivityLevel(str, Enum):
    """Physical activity level enumeration."""
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"


class Condition(str, Enum):
    """Physiological condition enumeration."""
    NORMAL = "Normal"
    PREGNANT_T1 = "Pregnant_T1"
    PREGNANT_T2 = "Pregnant_T2"
    PREGNANT_T3 = "Pregnant_T3"
    LACTATING_T1 = "Lactating_T1"
    LACTATING_T2 = "Lactating_T2"


@dataclass
class UserProfile:
    """
    User profile data class containing all input information.
    
    Attributes:
        date_of_birth: User's date of birth (DD/MM/YYYY format)
        gender: User's gender (Male/Female)
        weight: Body weight in kilograms
        height: Height in centimeters
        activity_level: Physical activity level (Low/Moderate/High)
        condition: Physiological condition
        is_menstruating: Whether currently menstruating (females only)
        reference_date: Date to calculate age from (defaults to today)
    """
    date_of_birth: date
    gender: Gender
    weight: float
    height: float
    activity_level: ActivityLevel
    condition: Condition = Condition.NORMAL
    is_menstruating: bool = False
    reference_date: date = field(default_factory=date.today)
    
    def __post_init__(self):
        """Validate user input after initialization."""
        self._validate()
    
    def _validate(self) -> None:
        """Validate all user inputs."""
        # Validate date of birth
        if self.date_of_birth > self.reference_date:
            raise ValueError("Date of birth cannot be in the future")
        
        # Validate weight
        if self.weight <= 0:
            raise ValueError("Weight must be positive")
        if self.weight > 300:
            raise ValueError("Weight seems unrealistic (>300 kg)")
        
        # Validate height
        if self.height <= 0:
            raise ValueError("Height must be positive")
        if self.height > 300:
            raise ValueError("Height seems unrealistic (>300 cm)")
        
        # Validate gender-specific conditions
        if self.gender == Gender.MALE:
            if self.condition != Condition.NORMAL:
                raise ValueError("Pregnancy and lactation conditions are only applicable to females")
            if self.is_menstruating:
                raise ValueError("Menstruation status is only applicable to females")
        
        # Validate age for conditions
        age = self.calculate_decimal_age()
        if self.condition != Condition.NORMAL and age < 10:
            raise ValueError("Pregnancy/lactation conditions require age >= 10 years")
    
    def calculate_decimal_age(self) -> float:
        """
        Calculate age in decimal years from date of birth.
        
        Returns:
            Age in decimal years (e.g., 21.42 years)
        """
        delta = self.reference_date - self.date_of_birth
        days = delta.days
        # Use 365.25 to account for leap years
        decimal_age = days / 365.25
        return round(decimal_age, 2)
    
    def get_age_group(self) -> str:
        """Get human-readable age group description."""
        age = self.calculate_decimal_age()
        
        if age < 1:
            months = int(age * 12)
            return f"Infant ({months} months)"
        elif age < 3:
            return "Toddler (1-3 years)"
        elif age < 6:
            return "Preschool (3-6 years)"
        elif age < 10:
            return "School-age child (6-10 years)"
        elif age < 15:
            return "Early adolescent (10-15 years)"
        elif age < 20:
            return "Late adolescent (15-20 years)"
        elif age < 30:
            return "Young adult (20-30 years)"
        elif age < 50:
            return "Adult (30-50 years)"
        elif age < 70:
            return "Middle-aged adult (50-70 years)"
        else:
            return "Elderly (70+ years)"
    
    def calculate_bmi(self) -> float:
        """
        Calculate Body Mass Index.
        
        Returns:
            BMI value
        """
        height_m = self.height / 100
        return round(self.weight / (height_m ** 2), 2)
    
    def get_bmi_category(self) -> str:
        """Get BMI category according to WHO Asian standards."""
        bmi = self.calculate_bmi()
        
        if bmi < 18.5:
            return "Underweight (Thiếu cân)"
        elif bmi < 23:
            return "Normal (Bình thường)"
        elif bmi < 25:
            return "Overweight (Thừa cân)"
        elif bmi < 30:
            return "Obese I (Béo phì độ I)"
        else:
            return "Obese II (Béo phì độ II)"
    
    def is_pregnant(self) -> bool:
        """Check if user is pregnant."""
        return self.condition in [
            Condition.PREGNANT_T1,
            Condition.PREGNANT_T2,
            Condition.PREGNANT_T3
        ]
    
    def is_lactating(self) -> bool:
        """Check if user is lactating."""
        return self.condition in [
            Condition.LACTATING_T1,
            Condition.LACTATING_T2
        ]
    
    def get_condition_display(self) -> str:
        """Get human-readable condition description."""
        condition_map = {
            Condition.NORMAL: "Normal / Bình thường",
            Condition.PREGNANT_T1: "Pregnant - Trimester 1 / Mang thai 3 tháng đầu",
            Condition.PREGNANT_T2: "Pregnant - Trimester 2 / Mang thai 3 tháng giữa",
            Condition.PREGNANT_T3: "Pregnant - Trimester 3 / Mang thai 3 tháng cuối",
            Condition.LACTATING_T1: "Lactating 0-6 months / Cho con bú 6 tháng đầu",
            Condition.LACTATING_T2: "Lactating >6 months / Cho con bú 6 tháng sau",
        }
        return condition_map.get(self.condition, str(self.condition))
    
    def to_dict(self) -> dict:
        """Convert profile to dictionary."""
        return {
            "date_of_birth": self.date_of_birth.isoformat(),
            "decimal_age": self.calculate_decimal_age(),
            "age_group": self.get_age_group(),
            "gender": self.gender.value,
            "weight_kg": self.weight,
            "height_cm": self.height,
            "bmi": self.calculate_bmi(),
            "bmi_category": self.get_bmi_category(),
            "activity_level": self.activity_level.value,
            "condition": self.condition.value,
            "condition_display": self.get_condition_display(),
            "is_menstruating": self.is_menstruating,
            "is_pregnant": self.is_pregnant(),
            "is_lactating": self.is_lactating(),
        }


def parse_date(date_string: str) -> date:
    """
    Parse date string in DD/MM/YYYY format.
    
    Args:
        date_string: Date in DD/MM/YYYY format
        
    Returns:
        Python date object
    """
    try:
        return datetime.strptime(date_string, "%d/%m/%Y").date()
    except ValueError:
        # Try alternative formats
        for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"]:
            try:
                return datetime.strptime(date_string, fmt).date()
            except ValueError:
                continue
        raise ValueError(f"Cannot parse date: {date_string}. Use DD/MM/YYYY format.")
