import tkinter as tk
from tkinter import messagebox, ttk, filedialog, Toplevel
import sqlite3
import csv
import matplotlib
# Use TkAgg backend explicitly before importing pyplot
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect("blood_donors.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    blood_group TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT NOT NULL
)
""")
conn.commit()

# ---------------- STYLING CONSTANTS ----------------
COLORS = {
    "primary": "#c62828",
    "secondary": "#d32f2f",
    "accent": "#ff5252",
    "success": "#4caf50",
    "warning": "#ff9800",
    "danger": "#d32f2f",
    "light": "#ffffff",
    "dark": "#212121",
    "background": "#ffebee",
    "card_bg": "#ffffff",
    "header_bg": "#c62828",
    "table_header": "#d32f2f",
    "input_bg": "#ffe6e6"
}

FONTS = {
    "title": ("Segoe UI", 24, "bold"),
    "heading": ("Segoe UI", 16, "bold"),
    "subheading": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 10),
    "button": ("Segoe UI", 10, "bold")
}

# ---------------- FUNCTIONS FOR ID RESEQUENCING ----------------
def resequence_ids():
    """Resequence all donor IDs to maintain proper sequence after deletions"""
    try:
        cursor.execute("SELECT * FROM donors ORDER BY id")
        all_donors = cursor.fetchall()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS donors_temp (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            blood_group TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL
        )
        """)
        # Clear donors_temp in case it already exists
        cursor.execute("DELETE FROM donors_temp")
        for donor in all_donors:
            cursor.execute("""
            INSERT INTO donors_temp (name, age, blood_group, phone, email) 
            VALUES (?, ?, ?, ?, ?)
            """, (donor[1], donor[2], donor[3], donor[4], donor[5]))
        cursor.execute("DROP TABLE donors")
        cursor.execute("ALTER TABLE donors_temp RENAME TO donors")
        conn.commit()
        return True
    except Exception as e:
        print(f"Error resequencing IDs: {e}")
        return False

def delete_donor():
    selected = donor_table.focus()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a donor to delete.")
        return
    donor_data = donor_table.item(selected)["values"]
    if not donor_data:
        return
    donor_id = donor_data[0]
    donor_name = donor_data[1]
    confirm = messagebox.askyesno(
        "Confirm Deletion",
        f"Are you sure you want to delete donor:\n{donor_name} (ID: {donor_id})?"
    )
    if confirm:
        try:
            cursor.execute("DELETE FROM donors WHERE id=?", (donor_id,))
            conn.commit()
            if resequence_ids():
                messagebox.showinfo("Deleted", "Donor deleted successfully and IDs resequenced.")
            else:
                messagebox.showinfo("Deleted", "Donor deleted successfully.")
            load_donors()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete donor: {str(e)}")

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Blood Donor Management System")
root.geometry("900x700")
root.config(bg=COLORS["background"])
root.resizable(True, True)

# Center the window (safe-guard against older Tk versions)
try:
    root.eval('tk::PlaceWindow . center')
except Exception:
    pass

# ---------------- HEADER SECTION ----------------
header_frame = tk.Frame(root, bg=COLORS["header_bg"], height=80)
header_frame.pack(fill=tk.X, padx=0, pady=0)
header_frame.pack_propagate(False)

tk.Label(header_frame, text="🩸 BLOOD DONOR MANAGEMENT SYSTEM", 
         font=FONTS["title"], bg=COLORS["header_bg"], fg="white").pack(expand=True)

# ---------------- MAIN CONTENT FRAME ----------------
main_frame = tk.Frame(root, bg=COLORS["background"])
main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# ---------------- LEFT SIDEBAR (Form) ----------------
sidebar_frame = tk.Frame(main_frame, bg=COLORS["card_bg"], relief=tk.RAISED, bd=1)
sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))

tk.Label(sidebar_frame, text="Donor Registration", font=FONTS["heading"], 
         bg=COLORS["card_bg"], fg=COLORS["primary"]).pack(pady=20)

form_container = tk.Frame(sidebar_frame, bg=COLORS["card_bg"])
form_container.pack(padx=20, pady=10, fill=tk.X)

fields = ["Name", "Age", "Phone", "Email"]
entries = {}

for field in fields:
    field_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
    field_frame.pack(fill=tk.X, pady=8)
    tk.Label(field_frame, text=field + ":", font=FONTS["body"], 
             bg=COLORS["card_bg"], fg=COLORS["dark"], width=12, anchor="w").pack(side=tk.LEFT)
    entry = tk.Entry(field_frame, font=FONTS["body"], bg=COLORS["input_bg"], 
                    relief=tk.FLAT, bd=2, width=20, highlightthickness=1,
                    highlightbackground=COLORS["accent"], highlightcolor=COLORS["accent"])
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
    entries[field] = entry

# Blood Group Dropdown
blood_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
blood_frame.pack(fill=tk.X, pady=8)

tk.Label(blood_frame, text="Blood Group:", font=FONTS["body"], 
         bg=COLORS["card_bg"], fg=COLORS["dark"], width=12, anchor="w").pack(side=tk.LEFT)

blood_groups = ["A+", "A−", "B+", "B−", "AB+", "AB−", "O+", "O−"]
blood_group_var = tk.StringVar()

style = ttk.Style()
style.configure("Custom.TCombobox", 
                fieldbackground=COLORS["input_bg"], 
                background=COLORS["input_bg"],
                foreground=COLORS["dark"],
                selectbackground=COLORS["accent"])

blood_dropdown = ttk.Combobox(blood_frame, textvariable=blood_group_var, 
                             values=blood_groups, width=18, state="readonly", 
                             style="Custom.TCombobox")
blood_dropdown.pack(side=tk.LEFT, fill=tk.X, expand=True)
blood_dropdown.set("Select Blood Group")

# Form Buttons
form_buttons_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
form_buttons_frame.pack(fill=tk.X, pady=20)

tk.Button(form_buttons_frame, text="➕ Register Donor", font=FONTS["button"],
          bg=COLORS["success"], fg="white", relief=tk.FLAT, bd=0, height=2,
          width=15, command=lambda: register_donor()).pack(fill=tk.X, pady=5)

tk.Button(form_buttons_frame, text="🗑 Delete Donor", font=FONTS["button"],
          bg=COLORS["danger"], fg="white", relief=tk.FLAT, bd=0, height=2,
          width=15, command=delete_donor).pack(fill=tk.X, pady=5)

# ---------------- RIGHT CONTENT (Table & Controls) ----------------
content_frame = tk.Frame(main_frame, bg=COLORS["background"])
content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

controls_frame = tk.Frame(content_frame, bg=COLORS["card_bg"], relief=tk.RAISED, bd=1)
controls_frame.pack(fill=tk.X, pady=(0, 15))

filter_frame = tk.Frame(controls_frame, bg=COLORS["card_bg"])
filter_frame.pack(padx=15, pady=10, fill=tk.X)

tk.Label(filter_frame, text="Filter by Blood Group:", font=FONTS["subheading"], 
         bg=COLORS["card_bg"], fg=COLORS["dark"]).pack(side=tk.LEFT)

filter_var = tk.StringVar(value="All")
filter_dropdown = ttk.Combobox(filter_frame, textvariable=filter_var, 
                              values=["All"] + blood_groups, width=12, 
                              state="readonly", style="Custom.TCombobox")
filter_dropdown.pack(side=tk.LEFT, padx=10)

tk.Button(filter_frame, text="🔍 Search", font=FONTS["button"],
          bg=COLORS["primary"], fg="white", relief=tk.FLAT, bd=0,
          command=lambda: load_donors(filter_var.get())).pack(side=tk.LEFT, padx=5)

action_buttons_frame = tk.Frame(controls_frame, bg=COLORS["card_bg"])
action_buttons_frame.pack(padx=15, pady=10, fill=tk.X)

tk.Button(action_buttons_frame, text="📤 Export CSV", font=FONTS["button"],
          bg=COLORS["success"], fg="white", relief=tk.FLAT, bd=0,
          width=12, command=lambda: export_data()).pack(side=tk.LEFT, padx=5)

tk.Button(action_buttons_frame, text="ℹ About", font=FONTS["button"],
          bg=COLORS["secondary"], fg="white", relief=tk.FLAT, bd=0,
          width=12, command=lambda: show_about()).pack(side=tk.LEFT, padx=5)

table_container = tk.Frame(content_frame, bg=COLORS["card_bg"], relief=tk.RAISED, bd=1)
table_container.pack(fill=tk.BOTH, expand=True)

table_header = tk.Frame(table_container, bg=COLORS["table_header"], height=40)
table_header.pack(fill=tk.X)
table_header.pack_propagate(False)

tk.Label(table_header, text="📋 REGISTERED DONORS", font=FONTS["subheading"],
         bg=COLORS["table_header"], fg="white").pack(expand=True)

table_frame = tk.Frame(table_container, bg=COLORS["card_bg"])
table_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)

columns = ("ID", "Name", "Age", "Blood Group", "Phone", "Email")
donor_table = ttk.Treeview(table_frame, columns=columns, show="headings",
                          yscrollcommand=v_scrollbar.set, height=12)

v_scrollbar.config(command=donor_table.yview)

column_widths = {"ID": 60, "Name": 150, "Age": 80, "Blood Group": 100, "Phone": 120, "Email": 180}
for col in columns:
    donor_table.heading(col, text=col)
    donor_table.column(col, width=column_widths[col], anchor="center")

donor_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# ---------------- STATUS BAR ----------------
status_frame = tk.Frame(root, bg=COLORS["primary"], height=30)
status_frame.pack(fill=tk.X, side=tk.BOTTOM)
status_frame.pack_propagate(False)

donor_count_label = tk.Label(status_frame, text="Total Donors: 0", font=FONTS["body"],
                            bg=COLORS["primary"], fg="white")
donor_count_label.pack(side=tk.LEFT, padx=10)

tk.Label(status_frame, text="Developed by Ritika Kumari & Karan Kumar Kaibarta | MCA (AI & ML)", 
         font=FONTS["body"], bg=COLORS["primary"], fg="white").pack(side=tk.RIGHT, padx=10)

# ---------------- REMAINING FUNCTIONS ----------------
def load_donors(filter_group=None):
    for row in donor_table.get_children():
        donor_table.delete(row)
    if filter_group and filter_group != "All":
        cursor.execute("SELECT * FROM donors WHERE blood_group=?", (filter_group,))
    else:
        cursor.execute("SELECT * FROM donors ORDER BY id")
    rows = cursor.fetchall()
    for row in rows:
        donor_table.insert("", tk.END, values=row)
    update_count()

def register_donor():
    name = entries["Name"].get().strip()
    age = entries["Age"].get().strip()
    blood = blood_group_var.get().strip()
    phone = entries["Phone"].get().strip()
    email = entries["Email"].get().strip()

    if not (name and age and blood and phone and email) or blood == "Select Blood Group":
        messagebox.showwarning("Input Error", "Please fill all fields correctly!")
        return
    try:
        age_val = int(age)
        if age_val < 18 or age_val > 65:
            messagebox.showwarning("Age Restriction", "Donors must be between 18 and 65 years old.")
            return
        cursor.execute("INSERT INTO donors (name, age, blood_group, phone, email) VALUES (?, ?, ?, ?, ?)",
                       (name, age_val, blood, phone, email))
        conn.commit()
        messagebox.showinfo("Success", "Donor registered successfully!")
        for field in fields:
            entries[field].delete(0, tk.END)
        blood_dropdown.set("Select Blood Group")
        load_donors()
    except ValueError:
        messagebox.showerror("Invalid Age", "Please enter a valid age.")
    except Exception as e:
        messagebox.showerror("Database Error", f"Failed to register donor.\n\nError: {str(e)}")

def export_data():
    filepath = filedialog.asksaveasfilename(
        defaultextension=".csv", 
        filetypes=[("CSV Files", ".csv"), ("All Files", ".*")],
        title="Export Donor Data"
    )
    if not filepath:
        return
    try:
        cursor.execute("SELECT * FROM donors ORDER BY id")
        rows = cursor.fetchall()
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Age", "Blood Group", "Phone", "Email"])
            writer.writerows(rows)
        messagebox.showinfo("Export Successful", f"Data exported to:\n{filepath}")
    except Exception as e:
        messagebox.showerror("Export Failed", f"Failed to export data:\n{str(e)}")

def update_count():
    cursor.execute("SELECT COUNT(*) FROM donors")
    count = cursor.fetchone()[0]
    donor_count_label.config(text=f"Total Donors: {count}")

def show_about():
    about_text = """
🩸 Blood Donor Management System

Version: 2.0
Developed by: Ritika Kumari(25MCI10079) & Karan Kumar Kaibarta(25MCI10093)
Program: MCA (AI & ML)

Features:
• Donor Registration & Management
• Advanced Search & Filtering
• Data Export to CSV
• Professional User Interface
• Automatic ID Resequencing

© 2025 All Rights Reserved
    """
    messagebox.showinfo("About", about_text.strip())

def initialize_app():
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except Exception:
        pass
    style.configure("Treeview", 
                   background=COLORS["light"],
                   foreground=COLORS["dark"],
                   rowheight=25,
                   fieldbackground=COLORS["light"])
    style.configure("Treeview.Heading",
                   background=COLORS["table_header"],
                   foreground="white",
                   relief="flat",
                   font=FONTS["body"])
    style.map('Treeview.Heading', background=[('active', COLORS["primary"])])
    load_donors()
    entries["Name"].focus_set()

# Graceful close to ensure DB connection is closed
def _on_close():
    try:
        conn.close()
    finally:
        root.destroy()
root.protocol("WM_DELETE_WINDOW", _on_close)

# ---------------- START APPLICATION ----------------
if __name__ == "__main__":
    initialize_app()
    root.mainloop()
