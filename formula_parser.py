import re
import json
import os
from typing import Dict, List, Tuple, Optional


class FormulaParser:
    """Handles parsing of chemical formulas and automatic molar mass calculation."""
    
    def __init__(self, periodic_table_file: str = "periodic_table.json"):
        self.periodic_table = self._load_periodic_table(periodic_table_file)
    
    def _load_periodic_table(self, filename: str) -> Dict[str, float]:
        """Load atomic weights from periodic table JSON file."""
        try:
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                raise FileNotFoundError(f"Periodic table file '{filename}' not found")
        except Exception as e:
            raise RuntimeError(f"Failed to load periodic table: {e}")
    
    def parse_formula(self, formula: str) -> Dict:
        """
        Parse a chemical formula and return composition data.
        
        Args:
            formula: Chemical formula (e.g., "SiO2", "Fe2O3", "MgAl2O4")
        
        Returns:
            Dictionary with parsed data:
            {
                'molar_mass': float,
                'oxygen_atoms': int,
                'cations': [{'element': str, 'count': int}],
                'composition': Dict[str, int]
            }
        """
        formula = formula.strip()
        if not formula:
            raise ValueError("Formula cannot be empty")
        
        # Parse the formula into elements and their counts
        composition = self._parse_elements(formula)
        
        # Calculate molar mass
        molar_mass = self._calculate_molar_mass(composition)
        
        # Count oxygen atoms
        oxygen_atoms = composition.get('O', 0)
        
        # Extract cations (all elements except oxygen)
        cations = []
        for element, count in composition.items():
            if element != 'O':
                cations.append({'element': element, 'count': count})
        
        return {
            'molar_mass': molar_mass,
            'oxygen_atoms': oxygen_atoms,
            'cations': cations,
            'composition': composition
        }
    
    def _parse_elements(self, formula: str) -> Dict[str, int]:
        """
        Parse formula into element counts.
        
        Args:
            formula: Chemical formula (e.g., "SiO2", "Fe2O3")
        
        Returns:
            Dictionary mapping elements to their counts
        """
        # Pattern to match elements and their counts
        # Matches: element symbol (1-2 letters) followed by optional count
        pattern = r'([A-Z][a-z]?)(\d*)'
        matches = re.findall(pattern, formula)
        
        composition = {}
        for element, count_str in matches:
            # Validate element exists in periodic table
            if element not in self.periodic_table:
                raise ValueError(f"Unknown element: {element}")
            
            # Parse count (default to 1 if no count specified)
            count = int(count_str) if count_str else 1
            composition[element] = count
        
        if not composition:
            raise ValueError(f"Could not parse formula: {formula}")
        
        return composition
    
    def _calculate_molar_mass(self, composition: Dict[str, int]) -> float:
        """
        Calculate molar mass from element composition.
        
        Args:
            composition: Dictionary mapping elements to their counts
        
        Returns:
            Molar mass in g/mol
        """
        molar_mass = 0.0
        for element, count in composition.items():
            atomic_weight = self.periodic_table.get(element)
            if atomic_weight is None:
                raise ValueError(f"Unknown element: {element}")
            molar_mass += atomic_weight * count
        
        return molar_mass
    
    def validate_oxide_formula(self, formula: str) -> bool:
        """
        Validate that a formula represents an oxide.
        
        Args:
            formula: Chemical formula to validate
        
        Returns:
            True if formula contains oxygen, False otherwise
        """
        try:
            composition = self._parse_elements(formula)
            return 'O' in composition
        except:
            return False
    
    def get_primary_cation(self, formula: str) -> Optional[str]:
        """
        Get the primary cation from an oxide formula.
        
        Args:
            formula: Chemical formula
        
        Returns:
            Primary cation element symbol, or None if no cations found
        """
        try:
            composition = self._parse_elements(formula)
            cations = [element for element in composition.keys() if element != 'O']
            return cations[0] if cations else None
        except:
            return None
    
    def format_formula(self, composition: Dict[str, int]) -> str:
        """
        Format composition back to chemical formula.
        
        Args:
            composition: Dictionary mapping elements to their counts
        
        Returns:
            Formatted chemical formula
        """
        # Sort elements: cations first, then oxygen
        cations = [(element, count) for element, count in composition.items() if element != 'O']
        oxygen = composition.get('O', 0)
        
        # Format cations
        formula_parts = []
        for element, count in cations:
            if count == 1:
                formula_parts.append(element)
            else:
                formula_parts.append(f"{element}{count}")
        
        # Add oxygen
        if oxygen == 1:
            formula_parts.append("O")
        elif oxygen > 1:
            formula_parts.append(f"O{oxygen}")
        
        return "".join(formula_parts) 