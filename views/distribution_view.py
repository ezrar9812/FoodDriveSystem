"""
views/distribution_view.py

The Distribution screen: lets a user record food being
distributed, and shows a history of past distributions.
"""

import tkinter.ttk as ttk
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from controllers.distribution_controller import DistributionController
from controllers.inventory_controller import InventoryController
from models.distribution import Distribution
from utils.exceptions import InsufficientInventoryError


class DistributionView(ctk.CTkFrame):
    """Screen for recording distributions and viewing distribution history."""

    HISTORY_COLUMNS = ("item_name", "quantity_distributed", "date_distributed", "recipient")
    HISTORY_LABELS = {
        "item_name": "Item",
        "quantity_distributed": "Qty",
        "date_distributed": "Date",
        "recipient": "Recipient",
    }

    def __init__(self, parent: ctk.CTkFrame) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")

        self.distribution_controller = DistributionController()
        self.inventory_controller = InventoryController()

        # Maps displayed item names to their item_id, so the
        # dropdown can show names while we still work with IDs.
        self.item_ids: dict[str, int] = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_form()
        self._build_history_table()
        self.refresh()

    # ---------- UI construction ----------

    def _build_header(self) -> None:
        title = ctk.CTkLabel(
            self, text="Distributions", font=ctk.CTkFont(size=22, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def _build_form(self) -> None:
        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 16))
        form.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(form, text="Item").grid(row=0, column=0, sticky="w", padx=12, pady=(12, 2))
        self.item_combo = ctk.CTkComboBox(form, values=[])
        self.item_combo.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))

        ctk.CTkLabel(form, text="Quantity").grid(row=0, column=1, sticky="w", padx=12, pady=(12, 2))
        self.quantity_entry = ctk.CTkEntry(form)
        self.quantity_entry.grid(row=1, column=1, sticky="ew", padx=12, pady=(0, 12))

        ctk.CTkLabel(form, text="Recipient (optional)").grid(
            row=0, column=2, sticky="w", padx=12, pady=(12, 2)
        )
        self.recipient_entry = ctk.CTkEntry(form)
        self.recipient_entry.grid(row=1, column=2, sticky="ew", padx=12, pady=(0, 12))

        self.error_label = ctk.CTkLabel(form, text="", text_color="#e05252")
        self.error_label.grid(row=2, column=0, columnspan=3, sticky="w", padx=12)

        record_button = ctk.CTkButton(
            form, text="Record Distribution", command=self._on_record
        )
        record_button.grid(row=3, column=0, columnspan=3, sticky="ew", padx=12, pady=(4, 12))

    def _build_history_table(self) -> None:
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview", background="#2b2b2b", fieldbackground="#2b2b2b",
            foreground="white", rowheight=28, borderwidth=0,
        )
        style.configure(
            "Treeview.Heading", background="#1f1f1f", foreground="white", borderwidth=0,
        )

        self.history_tree = ttk.Treeview(
            self, columns=self.HISTORY_COLUMNS, show="headings", style="Treeview"
        )
        for col in self.HISTORY_COLUMNS:
            self.history_tree.heading(col, text=self.HISTORY_LABELS[col])
            self.history_tree.column(col, anchor="w", width=140)

        self.history_tree.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))

    # ---------- Data loading ----------

    def refresh(self) -> None:
        """Reload the item dropdown and the distribution history table."""
        items = self.inventory_controller.get_all_items()
        self.item_ids = {item.name: item.item_id for item in items}
        self.item_combo.configure(values=list(self.item_ids.keys()))

        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        for record in self.distribution_controller.get_all_distributions():
            self.history_tree.insert(
                "", "end",
                values=(
                    record["item_name"],
                    record["quantity_distributed"],
                    record["date_distributed"],
                    record["recipient"],
                ),
            )

    # ---------- Validation + submission ----------

    def _validate_and_build_distribution(self) -> Optional[Distribution]:
        """Read and validate the form; return a Distribution or None."""
        item_name = self.item_combo.get().strip()
        quantity_text = self.quantity_entry.get().strip()
        recipient = self.recipient_entry.get().strip() or None

        if item_name not in self.item_ids:
            self.error_label.configure(text="Please select a valid item.")
            return None

        if not quantity_text.isdigit() or int(quantity_text) <= 0:
            self.error_label.configure(text="Quantity must be a whole number greater than 0.")
            return None

        self.error_label.configure(text="")
        return Distribution(
            item_id=self.item_ids[item_name],
            quantity_distributed=int(quantity_text),
            recipient=recipient,
        )

    def _on_record(self) -> None:
        distribution = self._validate_and_build_distribution()
        if distribution is None:
            return

        confirmed = messagebox.askyesno(
            "Confirm Distribution",
            f"Record distribution of {distribution.quantity_distributed} unit(s)?",
        )
        if not confirmed:
            return

        try:
            self.distribution_controller.record_distribution(distribution)
        except InsufficientInventoryError as error:
            # Caught specifically, thanks to the custom exception
            # from Phase 3 — this is exactly the scenario it exists for.
            messagebox.showerror("Not Enough Stock", str(error))
            return

        self.quantity_entry.delete(0, "end")
        self.recipient_entry.delete(0, "end")
        self.error_label.configure(text="")
        self.refresh()