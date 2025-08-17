import json
import os
import tkinter as tk
from tkinter import messagebox
from typing import Dict, List, Optional, Tuple


class ConstantsManager:
    """Handles loading and managing element reference data from JSON file."""
    
    # Lanthanide series elements
    LANTHANIDES = {
        'Sc', 'Y', 'La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 
        'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'
    }
    
    # Default valence states for lanthanides
    DEFAULT_LANTHANIDE_VALENCES = {
        'Sc': '3', 'Y': '3', 'La': '3', 'Ce': '3', 'Pr': '3', 'Nd': '3', 
        'Pm': '3', 'Sm': '3', 'Eu': '3', 'Gd': '3', 'Tb': '3', 'Dy': '3', 
        'Ho': '3', 'Er': '3', 'Tm': '3', 'Yb': '3', 'Lu': '3'
    }
    
    def __init__(self, filename: str):
        self.filename = filename
        self.elements_data: Dict = {}
        self.load_data()
    
    def load_data(self) -> None:
        """Load reference data from JSON file."""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as f:
                    self.elements_data = json.load(f)
            else:
                messagebox.showwarning("Reference Data", 
                    f"Reference data file '{self.filename}' not found. Using empty data.")
                self.elements_data = {}
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load reference data: {e}")
            self.elements_data = {}
    
    def save_data(self) -> None:
        """Save reference data to JSON file."""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.elements_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save reference data: {e}")
    
    def is_lanthanide(self, element: str) -> bool:
        """Check if an element is a lanthanide (including Sc and Y)."""
        return element in self.LANTHANIDES
    
    def get_default_lanthanide_valence(self, element: str) -> Optional[str]:
        """Get the default valence state for a lanthanide element."""
        return self.DEFAULT_LANTHANIDE_VALENCES.get(element)
    
    def get_element_valences(self, element: str) -> List[str]:
        """Get available valence states for an element."""
        element_data = self.elements_data.get(element, {})
        valences = sorted(element_data.keys())
        
        # For lanthanides, ensure default valence is first in the list
        if self.is_lanthanide(element):
            default_valence = self.get_default_lanthanide_valence(element)
            if default_valence in valences:
                valences.remove(default_valence)
                valences.insert(0, default_valence)
        
        return valences
    
    def get_element_constants(self, element: str, valence: str) -> Optional[Dict]:
        """Get constants for an element with specific valence state."""
        element_data = self.elements_data.get(element, {})
        return element_data.get(valence)
    
    def get_ionic_radius(self, element: str, valence: str) -> Optional[float]:
        """Get ionic radius for an element with specific valence."""
        constants = self.get_element_constants(element, valence)
        return constants.get('RA') if constants else None
    
    def get_bond_energy(self, element: str, valence: str) -> Optional[float]:
        """Get bond dissociation energy for an element with specific valence."""
        constants = self.get_element_constants(element, valence)
        return constants.get('Di') if constants else None
    
    def has_element_data(self, element: str) -> bool:
        """Check if element exists in the reference data."""
        return element in self.elements_data
    
    def has_valence_data(self, element: str, valence: str) -> bool:
        """Check if valence state exists for an element."""
        return valence in self.elements_data.get(element, {})
    
    def add_element_valence(self, element: str, valence: str, ra: float, di: float) -> None:
        """Add or update constants for an element-valence combination."""
        if element not in self.elements_data:
            self.elements_data[element] = {}
        
        self.elements_data[element][valence] = {
            'RA': ra,
            'Di': di
        }
        self.save_data()
    
    def get_all_elements(self) -> List[str]:
        """Get list of all elements in the reference data."""
        return sorted(self.elements_data.keys())
    
    def get_lanthanide_elements(self) -> List[str]:
        """Get list of lanthanide elements available in the reference data."""
        return sorted([elem for elem in self.elements_data.keys() if self.is_lanthanide(elem)])
    
    def get_element_summary(self, element: str) -> Dict:
        """Get summary of all valence states for an element."""
        element_data = self.elements_data.get(element, {})
        summary = {}
        for valence, constants in element_data.items():
            summary[valence] = {
                'RA': constants.get('RA'),
                'Di': constants.get('Di')
            }
        return summary
    
    def get_lanthanide_info(self, element: str) -> Dict:
        """Get comprehensive information about a lanthanide element."""
        if not self.is_lanthanide(element):
            return {}
        
        info = {
            'element': element,
            'default_valence': self.get_default_lanthanide_valence(element),
            'available_valences': self.get_element_valences(element),
            'constants': self.get_element_summary(element)
        }
        
        return info 