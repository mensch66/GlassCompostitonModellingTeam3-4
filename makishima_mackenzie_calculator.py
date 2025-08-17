import tkinter as tk
from tkinter import ttk, messagebox
from constants_manager import ConstantsManager
from calculations import MakishimaMackenzieCalculator
from formula_parser import FormulaParser
from new_oxide_dialog import show_new_oxide_dialog


ELEMENT_CONSTANTS_FILE = "element_constants.json"


class MakishimaMackenzieApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Makishima–Mackenzie Glass Model Calculator (SI Units)")
        self.geometry("1200x800")
        self.resizable(True, True)

        # Initialize managers and parsers
        self.constants_manager = ConstantsManager(ELEMENT_CONSTANTS_FILE)
        self.calc_engine = MakishimaMackenzieCalculator()
        self.formula_parser = FormulaParser()
        
        # Data model for oxides with coefficients
        self.oxides: list[dict] = []

        # UI State variables
        self.oxygen_radius_var = tk.StringVar(value="1.4")  # Global RO in Å
        self.density_var = tk.StringVar(value="2.5")  # Glass density in g/cm³
        
        # Entry variables for adding an oxide
        self.formula_var = tk.StringVar()
        self.coefficient_var = tk.StringVar()
        self.valence_var = tk.StringVar()
        self.molar_mass_var = tk.StringVar()
        self.ionic_radius_var = tk.StringVar()
        self.bond_energy_var = tk.StringVar()
        self.oxygen_atoms_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self) -> None:
        # Top controls: Oxygen radius and density
        top_frame = ttk.Frame(self, padding=(10, 10, 10, 0))
        top_frame.pack(fill=tk.X)

        ro_label = ttk.Label(top_frame, text="Oxygen ionic radius RO (Å):")
        ro_label.pack(side=tk.LEFT)
        ro_entry = ttk.Entry(top_frame, textvariable=self.oxygen_radius_var, width=10)
        ro_entry.pack(side=tk.LEFT, padx=(6, 18))

        density_label = ttk.Label(top_frame, text="Glass density (g/cm³):")
        density_label.pack(side=tk.LEFT)
        density_entry = ttk.Entry(top_frame, textvariable=self.density_var, width=10)
        density_entry.pack(side=tk.LEFT, padx=(6, 0))

        # Separator
        sep1 = ttk.Separator(self)
        sep1.pack(fill=tk.X, padx=10, pady=10)

        # Add oxide form
        form_frame = ttk.Frame(self, padding=(10, 0, 10, 0))
        form_frame.pack(fill=tk.X)

        # Row 1: Formula, coefficient, and valence
        ttk.Label(form_frame, text="Formula:").grid(row=0, column=0, sticky=tk.W, padx=(0, 6), pady=(0, 8))
        formula_entry = ttk.Entry(form_frame, textvariable=self.formula_var, width=15)
        formula_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 18), pady=(0, 8))
        formula_entry.bind('<KeyRelease>', self._on_formula_changed)

        ttk.Label(form_frame, text="Coefficient:").grid(row=0, column=2, sticky=tk.W, padx=(0, 6), pady=(0, 8))
        coeff_entry = ttk.Entry(form_frame, textvariable=self.coefficient_var, width=10)
        coeff_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 18), pady=(0, 8))

        ttk.Label(form_frame, text="Valence:").grid(row=0, column=4, sticky=tk.W, padx=(0, 6), pady=(0, 8))
        self.valence_combo = ttk.Combobox(form_frame, textvariable=self.valence_var, 
                                        state="readonly", width=8)
        self.valence_combo.grid(row=0, column=5, sticky=tk.W, padx=(0, 18), pady=(0, 8))
        self.valence_combo.bind('<<ComboboxSelected>>', self._on_valence_selected)

        add_button = ttk.Button(form_frame, text="Add Oxide", command=self._handle_add_oxide)
        add_button.grid(row=0, column=6, sticky=tk.W, padx=(10, 0), pady=(0, 8))

        # Row 2: Element info label
        self.element_info_label = ttk.Label(form_frame, text="", foreground="blue")
        self.element_info_label.grid(row=1, column=0, columnspan=7, sticky=tk.W, pady=(0, 8))

        # Row 3: Constants (read-only display, editable if needed)
        constants_frame = ttk.LabelFrame(form_frame, text="Oxide Constants", padding=(5, 5, 5, 5))
        constants_frame.grid(row=2, column=0, columnspan=7, sticky=tk.EW, pady=(0, 8))

        # Constants grid
        self._add_constant_field(constants_frame, "Molar Mass (g/mol):", self.molar_mass_var, 0, 0)
        self._add_constant_field(constants_frame, "Ionic Radius (Å):", self.ionic_radius_var, 0, 2)
        self._add_constant_field(constants_frame, "Bond Energy (kJ/mol):", self.bond_energy_var, 0, 4)
        self._add_constant_field(constants_frame, "Oxygen Atoms:", self.oxygen_atoms_var, 1, 0)

        # Table
        table_frame = ttk.Frame(self, padding=(10, 10, 10, 0))
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("formula", "coefficient", "valence", "molar_mass", "ionic_radius", "bond_energy", "oxygen_atoms")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        self.tree.heading("formula", text="Formula")
        self.tree.heading("coefficient", text="Coefficient")
        self.tree.heading("valence", text="Valence")
        self.tree.heading("molar_mass", text="M (g/mol)")
        self.tree.heading("ionic_radius", text="RA (Å)")
        self.tree.heading("bond_energy", text="Di (kJ/mol)")
        self.tree.heading("oxygen_atoms", text="O atoms")

        self.tree.column("formula", width=100, anchor=tk.CENTER)
        self.tree.column("coefficient", width=100, anchor=tk.E)
        self.tree.column("valence", width=80, anchor=tk.CENTER)
        self.tree.column("molar_mass", width=100, anchor=tk.E)
        self.tree.column("ionic_radius", width=100, anchor=tk.E)
        self.tree.column("bond_energy", width=120, anchor=tk.E)
        self.tree.column("oxygen_atoms", width=80, anchor=tk.CENTER)

        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Row actions
        actions_frame = ttk.Frame(self, padding=(10, 8, 10, 0))
        actions_frame.pack(fill=tk.X)
        remove_btn = ttk.Button(actions_frame, text="Remove Selected", command=self._handle_remove_selected)
        remove_btn.pack(side=tk.LEFT)
        clear_btn = ttk.Button(actions_frame, text="Clear All", command=self._handle_clear_all)
        clear_btn.pack(side=tk.LEFT, padx=(8, 0))

        # Separator
        sep2 = ttk.Separator(self)
        sep2.pack(fill=tk.X, padx=10, pady=10)

        # Results section
        results_frame = ttk.LabelFrame(self, text="Results (SI Units)", padding=(10, 10, 10, 10))
        results_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Buttons
        button_frame = ttk.Frame(results_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        calc_btn = ttk.Button(button_frame, text="Calculate", command=self._handle_calculate)
        calc_btn.pack(side=tk.LEFT, padx=(0, 8))
        clear_results_btn = ttk.Button(button_frame, text="Clear Results", command=self._clear_results)
        clear_results_btn.pack(side=tk.LEFT)

        # Results display
        results_display_frame = ttk.Frame(results_frame)
        results_display_frame.pack(fill=tk.X)

        # Output variables
        self.result_vt = tk.StringVar(value="-")
        self.result_gt = tk.StringVar(value="-")
        self.result_em = tk.StringVar(value="-")
        self.result_km = tk.StringVar(value="-")
        self.result_gm = tk.StringVar(value="-")
        self.result_sigma_m = tk.StringVar(value="-")

        # Results grid
        self._add_result_row(results_display_frame, "Packing Density (Vt):", self.result_vt, 0, 0)
        self._add_result_row(results_display_frame, "Energy Density (Gt):", self.result_gt, 0, 2)
        self._add_result_row(results_display_frame, "Young's Modulus (E):", self.result_em, 1, 0)
        self._add_result_row(results_display_frame, "Bulk Modulus (K):", self.result_km, 1, 2)
        self._add_result_row(results_display_frame, "Shear Modulus (G):", self.result_gm, 2, 0)
        self._add_result_row(results_display_frame, "Poisson's Ratio (ν):", self.result_sigma_m, 2, 2)

    def _add_constant_field(self, parent: ttk.Frame, label: str, var: tk.StringVar, row: int, col: int) -> None:
        """Add a labeled entry field for constants."""
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky=tk.W, padx=(0, 6), pady=2)
        entry = ttk.Entry(parent, textvariable=var, width=12)
        entry.grid(row=row, column=col + 1, sticky=tk.W, padx=(0, 12), pady=2)

    def _add_result_row(self, parent: ttk.Frame, label: str, var: tk.StringVar, row: int, col: int) -> None:
        """Add a result display row."""
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky=tk.W, pady=2)
        val = ttk.Label(parent, textvariable=var, font=("Segoe UI", 10, "bold"))
        val.grid(row=row, column=col + 1, sticky=tk.W, pady=2, padx=(8, 0))

    def _on_formula_changed(self, event=None) -> None:
        """Handle formula input changes."""
        formula = self.formula_var.get().strip()
        if not formula:
            self._clear_constants()
            self.element_info_label.config(text="")
            return
        
        try:
            # Parse the formula
            parsed_data = self.formula_parser.parse_formula(formula)
            
            # Update constants
            self.molar_mass_var.set(f"{parsed_data['molar_mass']:.3f}")
            self.oxygen_atoms_var.set(str(parsed_data['oxygen_atoms']))
            
            # Get primary cation and update valence dropdown
            primary_cation = parsed_data['cations'][0]['element'] if parsed_data['cations'] else None
            if primary_cation:
                # Check if it's a lanthanide
                is_lanthanide = self.constants_manager.is_lanthanide(primary_cation)
                
                # Update element info label
                if is_lanthanide:
                    default_valence = self.constants_manager.get_default_lanthanide_valence(primary_cation)
                    self.element_info_label.config(
                        text=f"Lanthanide element: {primary_cation} (default: {primary_cation}{default_valence}+)",
                        foreground="green"
                    )
                else:
                    self.element_info_label.config(
                        text=f"Element: {primary_cation}",
                        foreground="blue"
                    )
                
                # Get available valences
                valences = self.constants_manager.get_element_valences(primary_cation)
                self.valence_combo['values'] = valences
                
                if valences:
                    # For lanthanides, set default valence first
                    if is_lanthanide:
                        default_valence = self.constants_manager.get_default_lanthanide_valence(primary_cation)
                        if default_valence in valences:
                            self.valence_combo.set(default_valence)
                        else:
                            self.valence_combo.set(valences[0])
                    else:
                        self.valence_combo.set(valences[0])
                    
                    self._on_valence_selected()
                else:
                    # No valence data available - clear fields
                    self.ionic_radius_var.set("")
                    self.bond_energy_var.set("")
                    if is_lanthanide:
                        self.element_info_label.config(
                            text=f"Lanthanide {primary_cation} - no constants available. Please add them.",
                            foreground="orange"
                        )
            
        except Exception as e:
            # Invalid formula - clear constants
            self._clear_constants()
            self.element_info_label.config(text="")

    def _on_valence_selected(self, event=None) -> None:
        """Handle valence selection from dropdown."""
        formula = self.formula_var.get().strip()
        valence = self.valence_var.get()
        
        if not formula or not valence:
            return
        
        try:
            # Get primary cation
            primary_cation = self.formula_parser.get_primary_cation(formula)
            if not primary_cation:
                return
            
            # Check if we have constants for this element-valence combination
            if self.constants_manager.has_valence_data(primary_cation, valence):
                # Get constants from backend
                ra = self.constants_manager.get_ionic_radius(primary_cation, valence)
                di = self.constants_manager.get_bond_energy(primary_cation, valence)
                
                if ra is not None:
                    self.ionic_radius_var.set(f"{ra:.3f}")
                if di is not None:
                    self.bond_energy_var.set(f"{di:.1f}")
                
                # Update element info for lanthanides
                if self.constants_manager.is_lanthanide(primary_cation):
                    self.element_info_label.config(
                        text=f"Lanthanide {primary_cation}{valence}+ - constants loaded from database",
                        foreground="green"
                    )
            else:
                # Ask user for constants
                result = show_new_oxide_dialog(self, primary_cation, valence)
                if result:
                    ra, di = result
                    self.ionic_radius_var.set(f"{ra:.3f}")
                    self.bond_energy_var.set(f"{di:.1f}")
                    
                    # Save to backend
                    self.constants_manager.add_element_valence(primary_cation, valence, ra, di)
                    
                    # Update element info
                    if self.constants_manager.is_lanthanide(primary_cation):
                        self.element_info_label.config(
                            text=f"Lanthanide {primary_cation}{valence}+ - constants saved to database",
                            foreground="green"
                        )
                else:
                    # User cancelled - clear valence selection
                    self.valence_var.set("")
                    self.ionic_radius_var.set("")
                    self.bond_energy_var.set("")
                    
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get constants: {e}")

    def _clear_constants(self) -> None:
        """Clear all constant fields."""
        self.molar_mass_var.set("")
        self.ionic_radius_var.set("")
        self.bond_energy_var.set("")
        self.oxygen_atoms_var.set("")
        self.valence_var.set("")
        self.valence_combo['values'] = []

    def _handle_add_oxide(self) -> None:
        """Add an oxide with coefficient to the list."""
        try:
            formula = self.formula_var.get().strip()
            if not formula:
                raise ValueError("Please enter a formula.")

            if not self.formula_parser.validate_oxide_formula(formula):
                raise ValueError("Formula must contain oxygen (O).")

            coefficient = self._parse_positive_float(self.coefficient_var.get(), name="Coefficient")
            valence_str = self.valence_var.get()
            if not valence_str:
                raise ValueError("Please select a valence state.")
            valence = int(valence_str)
            
            molar_mass = self._parse_positive_float(self.molar_mass_var.get(), name="Molar mass")
            ionic_radius = self._parse_positive_float(self.ionic_radius_var.get(), name="Ionic radius")
            bond_energy = self._parse_positive_float(self.bond_energy_var.get(), name="Bond dissociation energy")
            oxygen_atoms = int(self._parse_positive_float(self.oxygen_atoms_var.get(), name="Oxygen atoms"))

            # Add to model and table
            item = {
                "formula": formula,
                "coefficient": coefficient,
                "valence": valence,
                "molar_mass": molar_mass,
                "ionic_radius": ionic_radius,
                "bond_energy": bond_energy,
                "oxygen_atoms": oxygen_atoms,
            }
            self.oxides.append(item)
            
            self.tree.insert("", tk.END, values=(
                item["formula"],
                f"{item['coefficient']:.6g}",
                f"{item['valence']}",
                f"{item['molar_mass']:.3f}",
                f"{item['ionic_radius']:.3f}",
                f"{item['bond_energy']:.1f}",
                item["oxygen_atoms"],
            ))

            # Clear form
            self.formula_var.set("")
            self.coefficient_var.set("")
            self.valence_var.set("")
            self._clear_constants()
            self.element_info_label.config(text="")

        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))

    def _handle_remove_selected(self) -> None:
        """Remove selected oxides from the table."""
        selection = self.tree.selection()
        if not selection:
            return
        # Delete in descending index order to avoid shifting issues
        items_with_index = sorted(((self.tree.index(iid), iid) for iid in selection), 
                                key=lambda t: t[0], reverse=True)
        for index, item_id in items_with_index:
            self.tree.delete(item_id)
            if 0 <= index < len(self.oxides):
                self.oxides.pop(index)

    def _handle_clear_all(self) -> None:
        """Clear all oxides from the table."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.oxides.clear()
        self._clear_results()

    def _clear_results(self) -> None:
        """Clear all result displays."""
        self.result_vt.set("-")
        self.result_gt.set("-")
        self.result_em.set("-")
        self.result_km.set("-")
        self.result_gm.set("-")
        self.result_sigma_m.set("-")

    def _handle_calculate(self) -> None:
        """Perform the Makishima-Mackenzie calculations."""
        if not self.oxides:
            messagebox.showerror("No Data", "Add at least one oxide before calculating.")
            return

        try:
            ro_value = self._parse_positive_float(self.oxygen_radius_var.get(), name="RO (Å)")
            density_value = self._parse_positive_float(self.density_var.get(), name="Density (g/cm³)")
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        try:
            # Calculate all parameters using SI units
            results = self.calc_engine.calculate_all(self.oxides, ro_value, density_value)
            
            # Display results with proper formatting and units
            self.result_vt.set(self.calc_engine.format_result(results['vt']))  # dimensionless
            self.result_gt.set(self.calc_engine.format_result(results['gt_pa'], convert_pa_to_gpa=True))  # GPa
            self.result_em.set(self.calc_engine.format_result(results['em_pa'], convert_pa_to_gpa=True))  # GPa
            self.result_km.set(self.calc_engine.format_result(results['km_pa'], convert_pa_to_gpa=True))  # GPa
            self.result_gm.set(self.calc_engine.format_result(results['gm_pa'], convert_pa_to_gpa=True))  # GPa
            self.result_sigma_m.set(self.calc_engine.format_result(results['sigma_m']))  # dimensionless

        except ValueError as exc:
            messagebox.showerror("Calculation Error", str(exc))
        except Exception as exc:
            messagebox.showerror("Unexpected Error", f"An unexpected error occurred: {exc}")

    @staticmethod
    def _parse_positive_float(value_str: str, name: str) -> float:
        """Parse a string to a positive float value."""
        value_str = value_str.strip()
        if not value_str:
            raise ValueError(f"{name} is required.")
        try:
            value = float(value_str)
        except ValueError as exc:
            raise ValueError(f"{name} must be a number.") from exc
        if not value > 0.0:
            raise ValueError(f"{name} must be > 0.")
        return value


if __name__ == "__main__":
    app = MakishimaMackenzieApp()
    app.mainloop() 