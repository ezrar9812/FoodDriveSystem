"""
controllers/report_controller.py

Generates exportable reports (Excel, PDF) and handles printing
from inventory and distribution data.
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from controllers.inventory_controller import InventoryController
from utils.logger import get_logger

logger = get_logger(__name__)


class ReportController:
    """Builds report files (Excel, PDF, etc.) from current data."""

    def __init__(self) -> None:
        self.inventory_controller = InventoryController()

    def export_inventory_to_excel(self, file_path: str) -> None:
        """
        Write the current inventory to a formatted .xlsx file.

        Args:
            file_path: Full path (including filename) to save to.
        """
        items = self.inventory_controller.get_all_items()

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Inventory"

        headers = ["ID", "Name", "Quantity", "Unit", "Expiration Date"]
        sheet.append(headers)

        header_fill = PatternFill(start_color="1F1F1F", end_color="1F1F1F", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for col_index in range(1, len(headers) + 1):
            cell = sheet.cell(row=1, column=col_index)
            cell.fill = header_fill
            cell.font = header_font

        for item in items:
            expiration = item.expiration_date.isoformat() if item.expiration_date else ""
            sheet.append([item.item_id, item.name, item.quantity, item.unit, expiration])

        for col_index, header in enumerate(headers, start=1):
            column_letter = get_column_letter(col_index)
            max_length = len(header)
            for row in sheet.iter_rows(min_col=col_index, max_col=col_index):
                for cell in row:
                    if cell.value is not None:
                        max_length = max(max_length, len(str(cell.value)))
            sheet.column_dimensions[column_letter].width = max_length + 4

        workbook.save(file_path)
        logger.info(f"Exported inventory to Excel: {file_path}")

    def export_inventory_to_pdf(self, file_path: str) -> None:
        """
        Write the current inventory to a formatted PDF file.

        Args:
            file_path: Full path (including filename) to save to.
        """
        from datetime import datetime

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import (
            Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
        )

        items = self.inventory_controller.get_all_items()

        document = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("Smart Food Drive — Inventory Report", styles["Title"]))
        elements.append(
            Paragraph(
                f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
                styles["Normal"],
            )
        )
        elements.append(Spacer(1, 20))

        table_data = [["ID", "Name", "Quantity", "Unit", "Expiration Date"]]
        for item in items:
            expiration = item.expiration_date.isoformat() if item.expiration_date else "—"
            table_data.append([item.item_id, item.name, item.quantity, item.unit, expiration])

        table = Table(table_data, repeatRows=1)
        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F1F1F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f0f0")]),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )
        elements.append(table)

        document.build(elements)
        logger.info(f"Exported inventory to PDF: {file_path}")

    def print_inventory(self) -> str:
        """
        Generate a temporary PDF of the current inventory and send
        it to the system's default printer (Windows only).

        Returns:
            The path of the temporary PDF file that was printed.
        """
        import os
        import tempfile

        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, "food_drive_inventory_print.pdf")

        self.export_inventory_to_pdf(temp_path)
        os.startfile(temp_path, "print")

        logger.info(f"Sent inventory to printer via temp file: {temp_path}")
        return temp_path