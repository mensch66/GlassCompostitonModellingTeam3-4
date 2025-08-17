import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple


class NewOxideDialog(tk.Toplevel):
    """Dialog for entering constants for new oxide elements."""
    
    def __init__(self, parent, element: str, valence: str):
        super().__init__(parent)
        self.title(f"Enter Constants for {element}{valence}+")
        self.geometry("400x300")
        self.resizable(False, False)
        
        # Make dialog modal
        self.transient(parent)
        self.grab_set()
        
        self.element = element
        self.valence = valence
        self.result = None
        
        self._build_ui()
        self._center_on_parent(parent)
    
    def _build_ui(self):
        """Build the dialog UI."""
        # Main frame
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text=f"Enter constants for {self.element}{self.valence}+",
                               font=("Segoe UI", 12, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Instructions
        instructions = ttk.Label(main_frame, 
                               text="Please provide the ionic radius and bond dissociation energy for this element-valence combination.",
                               wraplength=350)
        instructions.pack(pady=(0, 20))
        
        # Input fields
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Ionic radius
        ttk.Label(input_frame, text="Ionic Radius (Å):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.ra_var = tk.StringVar()
        ra_entry = ttk.Entry(input_frame, textvariable=self.ra_var, width=15)
        ra_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Bond dissociation energy
        ttk.Label(input_frame, text="Bond Energy (kJ/mol):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.di_var = tk.StringVar()
        di_entry = ttk.Entry(input_frame, textvariable=self.di_var, width=15)
        di_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ok_button = ttk.Button(button_frame, text="OK", command=self._on_ok)
        ok_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_button = ttk.Button(button_frame, text="Cancel", command=self._on_cancel)
        cancel_button.pack(side=tk.RIGHT)
        
        # Focus on first entry
        ra_entry.focus_set()
        
        # Bind Enter key to OK
        self.bind('<Return>', lambda e: self._on_ok())
        self.bind('<Escape>', lambda e: self._on_cancel())
    
    def _center_on_parent(self, parent):
        """Center the dialog on its parent window."""
        self.update_idletasks()
        
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.geometry(f"+{x}+{y}")
    
    def _on_ok(self):
        """Handle OK button click."""
        try:
            ra = float(self.ra_var.get().strip())
            di = float(self.di_var.get().strip())
            
            if ra <= 0:
                raise ValueError("Ionic radius must be positive")
            if di <= 0:
                raise ValueError("Bond dissociation energy must be positive")
            
            self.result = (ra, di)
            self.destroy()
            
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        self.result = None
        self.destroy()
    
    def get_result(self) -> Optional[Tuple[float, float]]:
        """Get the dialog result."""
        return self.result


def show_new_oxide_dialog(parent, element: str, valence: str) -> Optional[Tuple[float, float]]:
    """
    Show dialog for entering new oxide constants.
    
    Args:
        parent: Parent window
        element: Element symbol
        valence: Valence state
    
    Returns:
        Tuple of (ionic_radius, bond_energy) if OK, None if cancelled
    """
    dialog = NewOxideDialog(parent, element, valence)
    parent.wait_window(dialog)
    return dialog.get_result() 