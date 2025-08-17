import math
import logging
from typing import List, Dict, Tuple

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
AVOGADRO_NUMBER = 6.02214076e23  # mol^-1
FOUR_PI_OVER_THREE = 4.0 * math.pi / 3.0

# SI unit conversions
ANGSTROM_TO_METER = 1e-10  # Å → m
KJ_TO_J = 1e3  # kJ/mol → J/mol
G_TO_KG = 1e-3  # g/mol → kg/mol
G_CM3_TO_KG_M3 = 1e3  # g/cm³ → kg/m³
PA_TO_GPA = 1e-9  # Pa → GPa


class MakishimaMackenzieCalculator:
    """Handles the Makishima-Mackenzie glass model calculations using strict SI units."""
    
    @staticmethod
    def calculate_vi(valence: int, ra_angstrom: float, oxygen_atoms: int, ro_angstrom: float) -> float:
        """
        Calculate Vi for an oxide component.
        
        Args:
            valence: Cation valence state
            ra_angstrom: Cation ionic radius (Å)
            oxygen_atoms: Number of oxygen atoms in the oxide
            ro_angstrom: Oxygen ionic radius (Å)
        
        Returns:
            Vi value (m³/mol)
        """
        # Convert Å to m
        ra_m = ra_angstrom * ANGSTROM_TO_METER
        ro_m = ro_angstrom * ANGSTROM_TO_METER
        
        # Calculate volume in m³/mol: Vi = NA * (4π/3) * (x*RA³ + y*RO³)
        vi = AVOGADRO_NUMBER * FOUR_PI_OVER_THREE * (valence * (ra_m ** 3) + oxygen_atoms * (ro_m ** 3))
        
        # Assert Vi > 0
        assert vi > 0, f"Vi must be positive, got {vi}"
        logger.info(f"Vi = {vi:.6e} m³/mol")
        
        return vi
    
    @staticmethod
    def calculate_mixture_molar_volume(oxides: List[Dict], density_g_cm3: float = 2.5) -> float:
        """
        Calculate mixture molar volume Vm.
        
        Args:
            oxides: List of oxide dictionaries with 'coefficient' and 'molar_mass' keys
            density_g_cm3: Glass density (g/cm³), default 2.5 for typical glass
        
        Returns:
            Vm value (m³/mol)
        """
        # Normalize coefficients to mole fractions
        mole_fractions = MakishimaMackenzieCalculator.normalize_coefficients(oxides)
        
        # Convert molar masses from g/mol to kg/mol
        total_molar_mass_kg = sum(
            mole_fractions[i] * (oxides[i]["molar_mass"] * G_TO_KG)
            for i in range(len(oxides))
        )
        
        # Convert density from g/cm³ to kg/m³
        density_kg_m3 = density_g_cm3 * G_CM3_TO_KG_M3
        
        # Calculate Vm = (Σ Xi*Mi) / ρ
        vm = total_molar_mass_kg / density_kg_m3
        
        # Assert Vm > 0
        assert vm > 0, f"Vm must be positive, got {vm}"
        logger.info(f"Vm = {vm:.6e} m³/mol")
        
        return vm
    
    @staticmethod
    def calculate_packing_density(oxides: List[Dict], ro_angstrom: float, density_g_cm3: float = 2.5) -> float:
        """
        Calculate packing density Vt.
        
        Args:
            oxides: List of oxide dictionaries
            ro_angstrom: Oxygen ionic radius (Å)
            density_g_cm3: Glass density (g/cm³)
        
        Returns:
            Vt value (dimensionless)
        """
        # Calculate mixture molar volume
        vm = MakishimaMackenzieCalculator.calculate_mixture_molar_volume(oxides, density_g_cm3)
        
        # Normalize coefficients to mole fractions
        mole_fractions = MakishimaMackenzieCalculator.normalize_coefficients(oxides)
        
        # Calculate weighted sum of Vi values
        total_vi = sum(
            mole_fractions[i] * MakishimaMackenzieCalculator.calculate_vi(
                oxides[i]["valence"],
                oxides[i]["ionic_radius"],
                oxides[i]["oxygen_atoms"],
                ro_angstrom
            )
            for i in range(len(oxides))
        )
        
        # Calculate Vt = (Σ Xi*Vi) / Vm
        vt = total_vi / vm
        
        # Assert 0 < Vt < 1.5
        assert 0 < vt < 1.5, f"Vt must be between 0 and 1.5, got {vt}"
        logger.info(f"Vt = {vt:.6f} (dimensionless)")
        
        return vt
    
    @staticmethod
    def calculate_gi(bond_energy_kj_mol: float, vi: float) -> float:
        """
        Calculate Gi for an oxide component.
        
        Args:
            bond_energy_kj_mol: Bond dissociation energy (kJ/mol)
            vi: Vi value (m³/mol)
        
        Returns:
            Gi value (Pa)
        """
        # Convert bond energy from kJ/mol to J/mol
        bond_energy_j_mol = bond_energy_kj_mol * KJ_TO_J
        
        # Calculate Gi in Pa: Gi = Di / Vi
        gi = bond_energy_j_mol / vi
        
        # Assert Gi > 0
        assert gi > 0, f"Gi must be positive, got {gi}"
        logger.info(f"Gi = {gi:.6e} Pa")
        
        return gi
    
    @staticmethod
    def calculate_mixture_energy_density(oxides: List[Dict], ro_angstrom: float) -> float:
        """
        Calculate mixture energy density Gt.
        
        Args:
            oxides: List of oxide dictionaries
            ro_angstrom: Oxygen ionic radius (Å)
        
        Returns:
            Gt value (Pa)
        """
        # Normalize coefficients to mole fractions
        mole_fractions = MakishimaMackenzieCalculator.normalize_coefficients(oxides)
        
        # Calculate weighted sum of Gi values
        total_gi = sum(
            mole_fractions[i] * MakishimaMackenzieCalculator.calculate_gi(
                oxides[i]["bond_energy"],
                MakishimaMackenzieCalculator.calculate_vi(
                    oxides[i]["valence"],
                    oxides[i]["ionic_radius"],
                    oxides[i]["oxygen_atoms"],
                    ro_angstrom
                )
            )
            for i in range(len(oxides))
        )
        
        # Assert Gt > 0
        assert total_gi > 0, f"Gt must be positive, got {total_gi}"
        logger.info(f"Gt = {total_gi:.6e} Pa")
        
        return total_gi
    
    @staticmethod
    def normalize_coefficients(oxides: List[Dict]) -> List[float]:
        """
        Normalize stoichiometric coefficients to mole fractions.
        
        Args:
            oxides: List of oxide dictionaries with 'coefficient' key
        
        Returns:
            List of mole fractions
        """
        total_coefficient = sum(item["coefficient"] for item in oxides)
        if total_coefficient <= 0:
            raise ValueError("Total coefficient must be > 0")
        
        mole_fractions = [item["coefficient"] / total_coefficient for item in oxides]
        logger.info(f"Mole fractions: {[f'{x:.6f}' for x in mole_fractions]}")
        
        return mole_fractions
    
    @staticmethod
    def calculate_moduli(vt: float, gt_pa: float) -> Dict[str, float]:
        """
        Calculate all elastic moduli from Vt and Gt.
        
        Args:
            vt: Packing density (dimensionless)
            gt_pa: Mixture energy density (Pa)
        
        Returns:
            Dictionary with all calculated moduli (Pa)
        """
        # Young's modulus (Pa): E = 2*Vt*Gt
        em_pa = 2.0 * vt * gt_pa
        
        # Bulk modulus (Pa): K = 1.2*Vt*Gt
        km_pa = 1.2 * vt * gt_pa
        
        # Shear modulus (Pa): G = (3*E*K)/(9*K - E)
        denom = (9.0 * km_pa - em_pa)
        if abs(denom) < 1e-18:
            raise ValueError("Denominator (9*K - E) is too small or zero; cannot compute G")
        
        gm_pa = (3.0 * em_pa * km_pa) / denom
        
        # Poisson's ratio (dimensionless): ν = E/(2*G) - 1
        if abs(gm_pa) < 1e-18:
            raise ValueError("G is too small or zero; cannot compute ν")
        
        sigma_m = (em_pa / (2.0 * gm_pa)) - 1.0
        
        # Assert 0 < ν < 0.35
        if not (0 < sigma_m < 0.35):
            logger.warning(f"Poisson's ratio ν = {sigma_m:.6f} is outside expected range (0, 0.35)")
        
        logger.info(f"Moduli calculated: E={em_pa:.6e} Pa, K={km_pa:.6e} Pa, G={gm_pa:.6e} Pa, ν={sigma_m:.6f}")
        
        return {
            'vt': vt,  # dimensionless
            'gt_pa': gt_pa,  # Pa
            'em_pa': em_pa,  # Pa
            'km_pa': km_pa,  # Pa
            'gm_pa': gm_pa,  # Pa
            'sigma_m': sigma_m  # dimensionless
        }
    
    @staticmethod
    def calculate_all(oxides: List[Dict], ro_angstrom: float, density_g_cm3: float = 2.5) -> Dict[str, float]:
        """
        Calculate all Makishima-Mackenzie parameters.
        
        Args:
            oxides: List of oxide dictionaries
            ro_angstrom: Oxygen ionic radius (Å)
            density_g_cm3: Glass density (g/cm³)
        
        Returns:
            Dictionary with all calculated parameters
        """
        # Calculate packing density
        vt = MakishimaMackenzieCalculator.calculate_packing_density(oxides, ro_angstrom, density_g_cm3)
        
        # Calculate mixture energy density
        gt_pa = MakishimaMackenzieCalculator.calculate_mixture_energy_density(oxides, ro_angstrom)
        
        # Calculate all moduli
        return MakishimaMackenzieCalculator.calculate_moduli(vt, gt_pa)
    
    @staticmethod
    def format_result(value: float, unit: str = "", convert_pa_to_gpa: bool = False) -> str:
        """
        Format result to 2 decimal places with unit.
        
        Args:
            value: Numeric value
            unit: Unit string (optional)
            convert_pa_to_gpa: Whether to convert Pa to GPa
        
        Returns:
            Formatted string
        """
        if convert_pa_to_gpa:
            value_gpa = value * PA_TO_GPA
            return f"{value_gpa:.2f} GPa"
        elif unit:
            return f"{value:.2f} {unit}"
        else:
            return f"{value:.2f}" 