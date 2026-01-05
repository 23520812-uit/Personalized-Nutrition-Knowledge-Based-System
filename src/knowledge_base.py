"""
Knowledge Base Module for the Nutrition Expert System.
Handles loading and querying of fact tables from CSV files.
"""

import pandas as pd
from typing import Optional, Dict, Any, List, Union
from pathlib import Path
import logging

from .config import KB_FILES

logger = logging.getLogger(__name__)


class KnowledgeBase:
    """
    Knowledge Base class that loads and provides query methods for nutrition facts.
    Based on Vietnamese RNI 2016 data.
    """
    
    def __init__(self):
        """Initialize the knowledge base by loading all fact tables."""
        self._tables: Dict[str, pd.DataFrame] = {}
        self._load_all_tables()
    
    def _load_all_tables(self) -> None:
        """Load all CSV tables into memory."""
        for name, path in KB_FILES.items():
            try:
                self._tables[name] = pd.read_csv(path)
                logger.info(f"Loaded table: {name} ({len(self._tables[name])} rows)")
            except FileNotFoundError:
                logger.error(f"File not found: {path}")
                self._tables[name] = pd.DataFrame()
            except Exception as e:
                logger.error(f"Error loading {name}: {e}")
                self._tables[name] = pd.DataFrame()
    
    def get_table(self, table_name: str) -> pd.DataFrame:
        """Get a copy of a specific table."""
        return self._tables.get(table_name, pd.DataFrame()).copy()
    
    def query_nutrient(
        self,
        nutrient: str,
        gender: str,
        age: float,
        condition: str = "Normal",
        menses: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Query nutrient requirement from the knowledge base.
        
        Args:
            nutrient: Name of the nutrient (e.g., 'Energy', 'Protein', 'Iron_10')
            gender: 'Male' or 'Female'
            age: Age in decimal years
            condition: Physiological condition
            menses: Whether currently menstruating (female only)
            
        Returns:
            Dictionary with 'value' and 'unit' if found, None otherwise
        """
        df = self._tables.get("nutrient_kb")
        if df is None or df.empty:
            return None
        
        # Convert menses to string format used in CSV
        menses_str = "Yes" if menses else "No"
        
        # Build query conditions
        mask = (
            (df['Nutrient'] == nutrient) &
            (df['Gender'] == gender) &
            (df['Age_Min_Year'] <= age) &
            (df['Age_Max_Year'] >= age)
        )
        
        # Try to match condition exactly first
        condition_mask = mask & (df['Condition'] == condition)
        
        # For menstruating females, try to find menstruation-specific values
        if menses and gender == "Female":
            menses_mask = condition_mask & (df['Menses'] == "Yes")
            result = df[menses_mask]
            if not result.empty:
                row = result.iloc[0]
                return {"value": row['Value'], "unit": row['Unit'], "menses": True}
            # Fallback to Menses=No if no specific menses entry exists for this age range
            result = df[condition_mask & (df['Menses'] == "No")]
            if not result.empty:
                row = result.iloc[0]
                return {"value": row['Value'], "unit": row['Unit'], "menses": False}
        
        # Try condition-specific match
        result = df[condition_mask & (df['Menses'] == menses_str)]
        if not result.empty:
            row = result.iloc[0]
            return {"value": row['Value'], "unit": row['Unit'], "menses": menses}
        
        # Try "Any" condition
        any_condition_mask = mask & (df['Condition'] == "Any")
        result = df[any_condition_mask & (df['Menses'] == menses_str)]
        if not result.empty:
            row = result.iloc[0]
            return {"value": row['Value'], "unit": row['Unit']}
        
        # Final fallback: any menses value
        result = df[any_condition_mask]
        if not result.empty:
            row = result.iloc[0]
            return {"value": row['Value'], "unit": row['Unit']}
        
        # Try condition-specific without menses filter
        result = df[condition_mask]
        if not result.empty:
            row = result.iloc[0]
            return {"value": row['Value'], "unit": row['Unit']}
        
        return None
    
    def query_nutrient_addition(
        self,
        nutrient: str,
        condition: str
    ) -> Optional[Dict[str, Any]]:
        """
        Query additional nutrient requirements for special conditions.
        
        Args:
            nutrient: Name of the nutrient
            condition: Physiological condition (Pregnant_T1, Pregnant_T2, etc.)
            
        Returns:
            Dictionary with 'value' and 'unit' if found, None otherwise
        """
        df = self._tables.get("nutrient_add")
        if df is None or df.empty:
            return None
        
        # Try exact match first
        mask = (df['Nutrient'] == nutrient) & (df['Condition'] == condition)
        result = df[mask]
        
        if not result.empty:
            row = result.iloc[0]
            return {"value": row['Value'], "unit": row['Unit']}
        
        # Try partial match for Lactating (Lactating covers both Lactating_T1 and T2)
        if condition.startswith("Lactating"):
            mask = (df['Nutrient'] == nutrient) & (df['Condition'] == "Lactating")
            result = df[mask]
            if not result.empty:
                row = result.iloc[0]
                return {"value": row['Value'], "unit": row['Unit']}
        
        # Try partial match for Pregnant (Pregnant covers all trimesters for some nutrients)
        if condition.startswith("Pregnant"):
            mask = (df['Nutrient'] == nutrient) & (df['Condition'] == "Pregnant")
            result = df[mask]
            if not result.empty:
                row = result.iloc[0]
                return {"value": row['Value'], "unit": row['Unit']}
        
        return None
    
    def query_activity_level(
        self,
        level: str,
        age: float
    ) -> Optional[float]:
        """
        Query Physical Activity Level (PAL) value.
        
        Args:
            level: Activity level ('Low', 'Moderate', 'High')
            age: Age in decimal years
            
        Returns:
            PAL value if found, None otherwise
        """
        df = self._tables.get("activity_level")
        if df is None or df.empty:
            return None
        
        mask = (
            (df['Level'] == level) &
            (df['Age_Min_Year'] <= age) &
            (df['Age_Max_Year'] >= age)
        )
        result = df[mask]
        
        if not result.empty:
            return float(result.iloc[0]['Value'])
        
        return None
    
    def query_water_requirement(
        self,
        age: float,
        weight: float
    ) -> Optional[float]:
        """
        Calculate water requirement based on age and weight.
        
        Args:
            age: Age in decimal years
            weight: Body weight in kg
            
        Returns:
            Water requirement in ml/day
        """
        # For children (0-9.999 years), use weight-based calculation
        if age < 10:
            df = self._tables.get("water_children")
            if df is None or df.empty:
                return None
            
            # Calculate based on weight brackets
            if weight <= 10:
                return 100 * weight
            elif weight <= 20:
                return 1000 + 50 * (weight - 10)
            else:
                return 1500 + 20 * (weight - 20)
        
        # For adults, use age-based calculation
        df = self._tables.get("water")
        if df is None or df.empty:
            return None
        
        mask = (df['Age_Min_Year'] <= age) & (df['Age_Max_Year'] >= age)
        result = df[mask]
        
        if not result.empty:
            ml_per_kg = float(result.iloc[0]['Value'])
            return ml_per_kg * weight
        
        return None
    
    def get_activity_level_description(
        self,
        level: str,
        gender: str
    ) -> Optional[str]:
        """Get description for activity level."""
        df = self._tables.get("activity_level_details")
        if df is None or df.empty:
            return None
        
        mask = (df['Level'] == level) & (df['Gender'] == gender)
        result = df[mask]
        
        if not result.empty:
            return str(result.iloc[0]['Description'])
        
        return None
    
    def get_condition_description(self, condition: str) -> Optional[str]:
        """Get description for physiological condition."""
        df = self._tables.get("condition_details")
        if df is None or df.empty:
            return None
        
        mask = df['Condition'] == condition
        result = df[mask]
        
        if not result.empty:
            return str(result.iloc[0]['Description'])
        
        return None
    
    def get_nutrient_description(self, nutrient: str) -> Optional[str]:
        """Get description for nutrient type."""
        df = self._tables.get("nutrient_details")
        if df is None or df.empty:
            return None
        
        mask = df['Nutrient'] == nutrient
        result = df[mask]
        
        if not result.empty:
            return str(result.iloc[0]['Description'])
        
        return None
    
    def list_available_nutrients(self) -> List[str]:
        """List all available nutrients in the knowledge base."""
        df = self._tables.get("nutrient_kb")
        if df is None or df.empty:
            return []
        
        return sorted(df['Nutrient'].unique().tolist())


# Singleton instance
_kb_instance: Optional[KnowledgeBase] = None


def get_knowledge_base() -> KnowledgeBase:
    """Get or create the singleton knowledge base instance."""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
    return _kb_instance
