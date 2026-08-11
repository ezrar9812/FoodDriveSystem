Installation Guide

This guide walks through setting up the Smart Food Drive Inventory & Distribution Management System from scratch, assuming no prior Python experience.

1. Install Python

The application requires Python 3.10 or newer.

Go to python.org/downloads
Download the latest version for your operating system
Windows users: on the first install screen, check the box labeled "Add Python to PATH" before clicking Install — this step is easy to miss and causes most setup problems if skipped
Verify the install worked by opening a terminal (Command Prompt on Windows, Terminal on macOS) and running:
bash
python --version

You should see something like Python 3.12.4. If you instead see an error like 'python' is not recognized, Python either isn't installed or wasn't added to PATH — reinstall and make sure that checkbox is checked.

2. Get the project files

If you have Git installed:

bash
git clone https://github.com/<your-username>/FoodDriveSystem.git
cd FoodDriveSystem

If you don't have Git: download the project as a ZIP file from GitHub (green "Code" button → "Download ZIP"), extract it, then open a terminal inside the extracted FoodDriveSystem folder.

3. Create a virtual environment (recommended)

A virtual environment keeps this project's dependencies separate from anything else on your computer, avoiding version conflicts with other Python projects.

bash
python -m venv venv

Activate it:

Windows (PowerShell):
powershell
  venv\Scripts\Activate.ps1
macOS/Linux:
bash
  source venv/bin/activate

You'll know it worked if your terminal prompt now starts with (venv).

Windows PowerShell note: if activation fails with a message about execution policies, run this once, then try activating again:

powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
4. Install dependencies

With your virtual environment active:

bash
pip install -r requirements.txt

This installs everything the project needs: CustomTkinter, Matplotlib, OpenPyXL, ReportLab, and Pillow.

5. Run the application
bash
python main.py

On first launch, the application automatically creates its database (database/food_drive.db) — no manual database setup is required. You should see a dark-themed window open with a sidebar and an Inventory screen.

Troubleshooting

ModuleNotFoundError: No module named 'customtkinter' (or similar) Your virtual environment likely isn't active, or dependencies weren't installed. Re-run step 3 (activate) and step 4 (install).

The app window opens but looks unstyled / like an old-fashioned gray interface This usually means CustomTkinter didn't install correctly. Try:

bash
pip install --upgrade customtkinter

sqlite3.OperationalError: unable to open database file The database/ folder may be missing, or you're running the app from the wrong directory. Make sure you're running python main.py from inside the FoodDriveSystem folder itself, not from a subfolder.

Printing doesn't work The Print feature currently relies on Windows-specific functionality (see Known Limitations in the README). On macOS or Linux, Excel and PDF export will still work normally.

Still stuck? Open an issue on the project's GitHub page with the exact error message and which step you were on.