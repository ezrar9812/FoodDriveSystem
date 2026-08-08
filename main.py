"""
main.py

Entry point for the Smart Food Drive Inventory & Distribution
Management System. Run this file to launch the application.
"""

from tkinter import messagebox

import customtkinter as ctk

from database.db_setup import initialize_database
from utils.logger import get_logger
from views.analytics_view import AnalyticsView
from views.distribution_view import DistributionView
from views.inventory_view import InventoryView
from views.report_view import ReportView

logger = get_logger(__name__)


class FoodDriveApp(ctk.CTk):
    """
    Main application window.

    Contains a sidebar (navigation) and a main content area that
    switches between screens without opening new windows.
    """

    def __init__(self) -> None:
        super().__init__()

        self.title("Smart Food Drive Inventory & Distribution System")
        self.geometry("1100x650")
        self.minsize(900, 550)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Holds every screen frame, keyed by name, so we can
        # look any of them up later when switching screens.
        self.screens: dict[str, ctk.CTkFrame] = {}

        self._build_sidebar()
        self._build_main_content_area()
        self._build_screens()

        self.show_screen("Inventory")

    def report_callback_exception(self, exc_type, exc_value, exc_traceback) -> None:
        """
        Tkinter calls this automatically whenever an exception is
        raised inside a widget callback (e.g. a button command)
        that isn't already caught somewhere else. Overriding it
        replaces Tkinter's default "print to console and continue"
        behavior with proper logging plus a user-facing message.
        """
        logger.error(
            "Unhandled exception in GUI callback",
            exc_info=(exc_type, exc_value, exc_traceback),
        )
        messagebox.showerror(
            "Unexpected Error",
            "Something went wrong. The details have been logged.\n\n"
            f"{exc_type.__name__}: {exc_value}",
        )

    def _build_sidebar(self) -> None:
        """Create the left-hand navigation sidebar."""
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        title_label = ctk.CTkLabel(
            sidebar,
            text="Food Drive\nSystem",
            font=ctk.CTkFont(size=20, weight="bold"),
            justify="left",
        )
        title_label.pack(padx=20, pady=(24, 30), anchor="w")

        for screen_name in ("Inventory", "Distributions", "Analytics", "Reports"):
            button = ctk.CTkButton(
                sidebar,
                text=screen_name,
                anchor="w",
                fg_color="transparent",
                hover_color="#2b2b2b",
                command=lambda name=screen_name: self.show_screen(name),
            )
            button.pack(padx=12, pady=4, fill="x")

    def _build_main_content_area(self) -> None:
        """Create the container frame where all screens will be stacked."""
        self.main_content = ctk.CTkFrame(self, corner_radius=0)
        self.main_content.grid(row=0, column=1, sticky="nsew")

        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)

    def _build_screens(self) -> None:
        """Create each screen frame and stack them in the content area."""
        for screen_name in ("Inventory", "Distributions", "Analytics", "Reports"):
            if screen_name == "Inventory":
                frame = InventoryView(self.main_content)
            elif screen_name == "Distributions":
                frame = DistributionView(self.main_content)
            elif screen_name == "Analytics":
                frame = AnalyticsView(self.main_content)
            elif screen_name == "Reports":
                frame = ReportView(self.main_content)

            frame.grid(row=0, column=0, sticky="nsew")
            self.screens[screen_name] = frame

    def show_screen(self, screen_name: str) -> None:
        """
        Display the given screen and hide all others.

        Args:
            screen_name: Key matching one of the frames created
                in self.screens (e.g. "Inventory").
        """
        frame = self.screens.get(screen_name)
        if frame is None:
            raise ValueError(f"No screen registered with name '{screen_name}'")
        frame.tkraise()


def main() -> None:
    """Ensure the database exists, then launch the GUI."""
    initialize_database()

    app = FoodDriveApp()
    app.mainloop()


if __name__ == "__main__":
    main()