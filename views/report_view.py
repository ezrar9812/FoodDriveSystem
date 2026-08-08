"""
views/report_view.py

The Reports screen: lets the user export inventory data
to Excel and PDF, and print it directly.
"""

from tkinter import filedialog, messagebox

import customtkinter as ctk

from controllers.report_controller import ReportController


class ReportView(ctk.CTkFrame):
    """Screen for generating, exporting, and printing reports."""

    def __init__(self, parent: ctk.CTkFrame) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")

        self.report_controller = ReportController()

        ctk.CTkLabel(
            self, text="Reports", font=ctk.CTkFont(size=22, weight="bold")
        ).pack(padx=20, pady=(20, 16), anchor="w")

        ctk.CTkButton(
            self, text="Export Inventory to Excel", command=self._on_export_excel
        ).pack(padx=20, pady=6, anchor="w")

        ctk.CTkButton(
            self, text="Export Inventory to PDF", command=self._on_export_pdf
        ).pack(padx=20, pady=6, anchor="w")

        ctk.CTkButton(
            self, text="Print Inventory", command=self._on_print
        ).pack(padx=20, pady=6, anchor="w")

    def _on_export_excel(self) -> None:
        """Ask the user where to save, then export inventory to that file."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
            initialfile="inventory_report.xlsx",
            title="Save Inventory Report",
        )
        if not file_path:
            return

        try:
            self.report_controller.export_inventory_to_excel(file_path)
        except Exception as error:
            messagebox.showerror("Export Failed", f"Could not save the report:\n{error}")
            return

        messagebox.showinfo("Export Complete", f"Inventory exported to:\n{file_path}")

    def _on_export_pdf(self) -> None:
        """Ask the user where to save, then export inventory to that file."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Document", "*.pdf")],
            initialfile="inventory_report.pdf",
            title="Save Inventory Report",
        )
        if not file_path:
            return

        try:
            self.report_controller.export_inventory_to_pdf(file_path)
        except Exception as error:
            messagebox.showerror("Export Failed", f"Could not save the report:\n{error}")
            return

        messagebox.showinfo("Export Complete", f"Inventory exported to:\n{file_path}")

    def _on_print(self) -> None:
        """Generate a PDF and send it directly to the default printer."""
        try:
            self.report_controller.print_inventory()
        except Exception as error:
            messagebox.showerror("Print Failed", f"Could not print the report:\n{error}")
            return

        messagebox.showinfo("Print Sent", "Inventory report sent to your default printer.")