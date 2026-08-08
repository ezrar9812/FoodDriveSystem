"""
views/analytics_view.py

The Analytics Dashboard: charts and alerts summarizing
inventory and distribution activity.
"""

import tkinter.ttk as ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from controllers.analytics_controller import AnalyticsController

# Matplotlib colors matching the app's dark theme.
DARK_BG = "#2b2b2b"
TEXT_COLOR = "white"


class AnalyticsView(ctk.CTkFrame):
    """Screen showing charts and alerts built from live database data."""

    def __init__(self, parent: ctk.CTkFrame) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")

        self.controller = AnalyticsController()

        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(1, weight=2)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_charts()
        self._build_alerts()
        self.refresh()

    # ---------- UI construction ----------

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="Analytics Dashboard", font=ctk.CTkFont(size=22, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(header, text="Refresh", width=100, command=self.refresh).grid(
            row=0, column=1, sticky="e"
        )

        self.total_label = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=14))
        self.total_label.grid(row=1, column=0, sticky="w", pady=(4, 0))

    def _build_charts(self) -> None:
        """Create two side-by-side chart panels: bar chart + pie chart."""
        self.bar_canvas = self._make_chart_canvas(row=1, column=0)
        self.pie_canvas = self._make_chart_canvas(row=1, column=1)

    def _make_chart_canvas(self, row: int, column: int) -> FigureCanvasTkAgg:
        """
        Create a Matplotlib Figure, embed it in a Tkinter canvas,
        and place that canvas in the grid.

        Returns:
            The FigureCanvasTkAgg — we keep a reference to this
            so refresh() can redraw the same figure later instead
            of creating a new one every time.
        """
        container = ctk.CTkFrame(self)
        container.grid(row=row, column=column, sticky="nsew", padx=20, pady=10)

        figure = Figure(figsize=(4, 3), dpi=100, facecolor=DARK_BG)
        canvas = FigureCanvasTkAgg(figure, master=container)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

        return canvas

    def _build_alerts(self) -> None:
        """Two side-by-side alert panels: low stock + expiring soon."""
        self.low_stock_box = ctk.CTkTextbox(self, wrap="word")
        self.low_stock_box.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))

        self.expiring_box = ctk.CTkTextbox(self, wrap="word")
        self.expiring_box.grid(row=2, column=1, sticky="nsew", padx=20, pady=(0, 20))

    # ---------- Data + drawing ----------

    def refresh(self) -> None:
        """Reload all analytics data and redraw charts + alerts."""
        self.total_label.configure(
            text=f"Total items in stock: {self.controller.get_total_inventory_count()}"
        )

        self._draw_bar_chart()
        self._draw_pie_chart()
        self._draw_alerts()

    def _draw_bar_chart(self) -> None:
        """Bar chart: most distributed items."""
        data = self.controller.get_most_distributed_items(limit=5)

        figure = self.bar_canvas.figure
        figure.clear()
        axes = figure.add_subplot(111, facecolor=DARK_BG)

        if data:
            names = [row["name"] for row in data]
            totals = [row["total_distributed"] for row in data]
            axes.bar(names, totals, color="#3a7ebf")
        else:
            axes.text(0.5, 0.5, "No distributions yet", ha="center", color=TEXT_COLOR)

        axes.set_title("Most Distributed Items", color=TEXT_COLOR, fontsize=10)
        self._style_axes(axes)
        figure.tight_layout()
        self.bar_canvas.draw()

    def _draw_pie_chart(self) -> None:
        """Pie chart: current inventory by category."""
        data = self.controller.get_inventory_by_category()

        figure = self.pie_canvas.figure
        figure.clear()
        axes = figure.add_subplot(111, facecolor=DARK_BG)

        if data:
            labels = [row["category"] for row in data]
            sizes = [row["total_quantity"] for row in data]
            axes.pie(
                sizes, labels=labels, autopct="%1.0f%%",
                textprops={"color": TEXT_COLOR, "fontsize": 8},
            )
        else:
            axes.text(0.5, 0.5, "No inventory yet", ha="center", color=TEXT_COLOR)

        axes.set_title("Inventory by Category", color=TEXT_COLOR, fontsize=10)
        figure.tight_layout()
        self.pie_canvas.draw()

    def _style_axes(self, axes) -> None:
        """Apply consistent dark-theme styling to a chart's axes."""
        axes.tick_params(colors=TEXT_COLOR, labelsize=8)
        for spine in axes.spines.values():
            spine.set_color(TEXT_COLOR)

    def _draw_alerts(self) -> None:
        """Populate the low-stock and expiring-soon text panels."""
        low_stock = self.controller.get_low_stock_items(threshold=5)
        self.low_stock_box.delete("1.0", "end")
        self.low_stock_box.insert("1.0", "⚠ Low Stock Items\n\n")
        if low_stock:
            for item in low_stock:
                self.low_stock_box.insert("end", f"• {item['name']}: {item['quantity']} left\n")
        else:
            self.low_stock_box.insert("end", "Nothing is currently low on stock.")

        expiring = self.controller.get_expiring_soon_items(days=7)
        self.expiring_box.delete("1.0", "end")
        self.expiring_box.insert("1.0", "⏰ Expiring Soon (7 days)\n\n")
        if expiring:
            for item in expiring:
                self.expiring_box.insert(
                    "end", f"• {item['name']}: expires {item['expiration_date']}\n"
                )
        else:
            self.expiring_box.insert("end", "Nothing is expiring in the next 7 days.")