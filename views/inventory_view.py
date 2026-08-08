"""
views/inventory_view.py

The Inventory screen: displays inventory in a table and provides
a form to add, edit, and delete items with validation.
"""

import tkinter.ttk as ttk
from datetime import date, datetime
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from controllers.category_controller import CategoryController
from controllers.inventory_controller import InventoryController
from models.food_item import FoodItem


class InventoryView(ctk.CTkFrame):
    """Screen for viewing, adding, editing, and deleting inventory items."""

    COLUMNS = ("item_id", "name", "quantity", "unit", "expiration_date")
    COLUMN_LABELS = {
        "item_id": "ID",
        "name": "Item",
        "quantity": "Qty",
        "unit": "Unit",
        "expiration_date": "Expires",
    }

    def __init__(self, parent: ctk.CTkFrame) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")

        self.inventory_controller = InventoryController()
        self.category_controller = CategoryController()

        self.selected_item_id: Optional[int] = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_table()
        self._build_form()
        self.refresh()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header, text="Inventory", font=ctk.CTkFont(size=22, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")

        refresh_button = ctk.CTkButton(
            header, text="Refresh", width=100, command=self.refresh
        )
        refresh_button.grid(row=0, column=1, sticky="e")

    def _build_table(self) -> None:
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview", background="#2b2b2b", fieldbackground="#2b2b2b",
            foreground="white", rowheight=28, borderwidth=0,
        )
        style.configure(
            "Treeview.Heading", background="#1f1f1f", foreground="white", borderwidth=0,
        )
        style.map("Treeview", background=[("selected", "#144870")])

        self.tree = ttk.Treeview(
            self, columns=self.COLUMNS, show="headings", style="Treeview"
        )
        for col in self.COLUMNS:
            self.tree.heading(col, text=self.COLUMN_LABELS[col])
            self.tree.column(col, anchor="w", width=110)

        self.tree.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=(0, 20))
        self.tree.bind("<<TreeviewSelect>>", self._on_row_selected)

    def _build_form(self) -> None:
        """Build the add/edit form panel on the right side of the screen."""
        form = ctk.CTkFrame(self, width=260)
        form.grid(row=1, column=1, sticky="ns", padx=(0, 20), pady=(0, 20))
        form.grid_propagate(False)

        ctk.CTkLabel(form, text="Item Details", font=ctk.CTkFont(size=16, weight="bold")).pack(
            padx=16, pady=(16, 12), anchor="w"
        )

        self.name_entry = self._labeled_entry(form, "Name")
        self.quantity_entry = self._labeled_entry(form, "Quantity")
        self.unit_entry = self._labeled_entry(form, "Unit (e.g. cans)")
        self.expiration_entry = self._labeled_entry(form, "Expiration (YYYY-MM-DD)")

        ctk.CTkLabel(form, text="Category").pack(padx=16, pady=(8, 2), anchor="w")
        self.category_names = []
        self.category_combo = ctk.CTkComboBox(form, values=[], width=220)
        self.category_combo.pack(padx=16, pady=(0, 12))

        self.error_label = ctk.CTkLabel(form, text="", text_color="#e05252", wraplength=220)
        self.error_label.pack(padx=16, pady=(0, 8))

        ctk.CTkButton(form, text="Add New Item", command=self._on_add).pack(
            padx=16, pady=4, fill="x"
        )
        ctk.CTkButton(form, text="Update Selected", command=self._on_update).pack(
            padx=16, pady=4, fill="x"
        )
        ctk.CTkButton(
            form, text="Delete Selected", fg_color="#a03030",
            hover_color="#7a2424", command=self._on_delete,
        ).pack(padx=16, pady=4, fill="x")
        ctk.CTkButton(
            form, text="Clear Form", fg_color="transparent",
            border_width=1, command=self._clear_form,
        ).pack(padx=16, pady=(4, 16), fill="x")

    def _labeled_entry(self, parent: ctk.CTkFrame, label_text: str) -> ctk.CTkEntry:
        """Helper to create a label + entry pair, reducing repeated code."""
        ctk.CTkLabel(parent, text=label_text).pack(padx=16, pady=(8, 2), anchor="w")
        entry = ctk.CTkEntry(parent, width=220)
        entry.pack(padx=16, pady=(0, 4))
        return entry

    def refresh(self) -> None:
        """Reload inventory table and category dropdown from the database."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        items = self.inventory_controller.get_all_items()
        for item in items:
            expiration = item.expiration_date.isoformat() if item.expiration_date else "—"
            self.tree.insert(
                "", "end",
                values=(item.item_id, item.name, item.quantity, item.unit, expiration),
            )

        categories = self.category_controller.get_all_categories()
        self.category_names = {c.name: c.category_id for c in categories}
        self.category_combo.configure(values=list(self.category_names.keys()))

    def _on_row_selected(self, event) -> None:
        """When a table row is clicked, load its values into the form."""
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], "values")
        item_id, name, quantity, unit, expiration = values

        self.selected_item_id = int(item_id)
        self._set_entry(self.name_entry, name)
        self._set_entry(self.quantity_entry, quantity)
        self._set_entry(self.unit_entry, unit)
        self._set_entry(self.expiration_entry, "" if expiration == "—" else expiration)
        self.error_label.configure(text="")

    def _set_entry(self, entry: ctk.CTkEntry, value: str) -> None:
        entry.delete(0, "end")
        entry.insert(0, value)

    def _validate_and_build_item(self) -> Optional[FoodItem]:
        """
        Read the form fields, validate them, and build a FoodItem.

        Returns:
            A FoodItem if every field is valid, otherwise None
            (with self.error_label already updated to explain why).
        """
        name = self.name_entry.get().strip()
        unit = self.unit_entry.get().strip()
        quantity_text = self.quantity_entry.get().strip()
        expiration_text = self.expiration_entry.get().strip()
        category_name = self.category_combo.get().strip()

        if not name:
            self.error_label.configure(text="Name is required.")
            return None

        if not unit:
            self.error_label.configure(text="Unit is required.")
            return None

        if category_name not in self.category_names:
            self.error_label.configure(text="Please select a valid category.")
            return None

        if not quantity_text.isdigit():
            self.error_label.configure(text="Quantity must be a whole number (0 or more).")
            return None
        quantity = int(quantity_text)

        expiration_date = None
        if expiration_text:
            try:
                expiration_date = datetime.strptime(expiration_text, "%Y-%m-%d").date()
            except ValueError:
                self.error_label.configure(text="Expiration date must be in YYYY-MM-DD format.")
                return None

        self.error_label.configure(text="")
        return FoodItem(
            item_id=self.selected_item_id,
            name=name,
            category_id=self.category_names[category_name],
            quantity=quantity,
            unit=unit,
            expiration_date=expiration_date,
            date_added=date.today(),
        )

    def _on_add(self) -> None:
        self.selected_item_id = None
        item = self._validate_and_build_item()
        if item is None:
            return

        self.inventory_controller.add_item(item)
        self._clear_form()
        self.refresh()

    def _on_update(self) -> None:
        if self.selected_item_id is None:
            self.error_label.configure(text="Select a row in the table first.")
            return

        item = self._validate_and_build_item()
        if item is None:
            return

        self.inventory_controller.update_item(item)
        self._clear_form()
        self.refresh()

    def _on_delete(self) -> None:
        if self.selected_item_id is None:
            self.error_label.configure(text="Select a row in the table first.")
            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this item? This cannot be undone.",
        )
        if not confirmed:
            return

        self.inventory_controller.delete_item(self.selected_item_id)
        self._clear_form()
        self.refresh()

    def _clear_form(self) -> None:
        """Reset the form to empty, 'Add New Item' mode."""
        self.selected_item_id = None
        self._set_entry(self.name_entry, "")
        self._set_entry(self.quantity_entry, "")
        self._set_entry(self.unit_entry, "")
        self._set_entry(self.expiration_entry, "")
        self.category_combo.set("")
        self.error_label.configure(text="")