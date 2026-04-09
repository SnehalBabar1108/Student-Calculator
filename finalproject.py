import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import font as tkfont
from tkinter import ttk 
import sqlite3
import webbrowser 

# ==========================================
# CUSTOM UI WIDGETS (Rounded & Glowing Buttons)
# ==========================================
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, radius=20, btn_bg="#2196F3", hover_bg="#64B5F6", 
                 fg="white", font=("Arial", 11, "bold"), width=200, height=45, parent_bg="white"):
        super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0, relief="flat")
        self.command = command
        self.btn_bg = btn_bg
        self.hover_bg = hover_bg
        
        # Draw the rounded rectangle
        self.rect = self.round_rectangle(0, 0, width, height, radius=radius, fill=btn_bg)
        self.text_id = self.create_text(width/2, height/2, text=text, fill=fg, font=font)
        
        # Bind hover and click events
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        
        # Change cursor to hand
        self.config(cursor="hand2")

    def round_rectangle(self, x1, y1, x2, y2, radius=25, **kwargs):
        points = [x1+radius, y1, x1+radius, y1, x2-radius, y1, x2-radius, y1, x2, y1, x2, y1+radius, 
                  x2, y1+radius, x2, y2-radius, x2, y2-radius, x2, y2, x2-radius, y2, x2-radius, y2, 
                  x1+radius, y2, x1+radius, y2, x1, y2, x1, y2-radius, x1, y2-radius, x1, y1+radius, 
                  x1, y1+radius, x1, y1]
        return self.create_polygon(points, **kwargs, smooth=True)

    def _on_enter(self, event):
        self.itemconfig(self.rect, fill=self.hover_bg) # Glossy/Glowing hover effect
        
    def _on_leave(self, event):
        self.itemconfig(self.rect, fill=self.btn_bg)
        
    def _on_press(self, event):
        self.itemconfig(self.rect, fill="#1565C0") # Darker on click
        
    def _on_release(self, event):
        self.itemconfig(self.rect, fill=self.hover_bg)
        if self.command:
            self.command()

# ==========================================
# DATABASE SETUP
# ==========================================
def init_db():
    conn = sqlite3.connect('faculty_grading.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS students (pnr TEXT PRIMARY KEY, name TEXT NOT NULL, roll_no TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS marks (
            pnr TEXT, subject TEXT, internal REAL, ise REAL, ese REAL, credits REAL,
            PRIMARY KEY (pnr, subject), FOREIGN KEY (pnr) REFERENCES students (pnr))''')
    try:
        cursor.execute('''ALTER TABLE students ADD COLUMN roll_no TEXT''')
    except sqlite3.OperationalError:
        pass 
    conn.commit()
    conn.close()

init_db()

# ==========================================
# GUI APPLICATION
# ==========================================
class MarksEntryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Faculty Marks Entry System")
        self.root.geometry("1100x700") 
        
        try:
            self.root.state('zoomed') 
        except tk.TclError:
            self.root.attributes('-zoomed', True) 
        
        # --- Fonts ---
        self.title_font = tkfont.Font(family='Helvetica', size=20, weight="bold")
        self.header_font = tkfont.Font(family='Helvetica', size=14, weight="bold")
        self.label_font = tkfont.Font(family='Segoe UI', size=11)
        self.entry_font = tkfont.Font(family='Segoe UI', size=12)
        self.button_font = tkfont.Font(family='Segoe UI', size=11, weight="bold")
        
        # --- Subject Configuration (150 Total) ---
        self.subjects = [
            {"name": "Data Structure", "credits": 4, "internal_max": 50, "ise_max": 30, "ese_max": 70},
            {"name": "Python", "credits": 3, "internal_max": 50, "ise_max": 30, "ese_max": 70},
            {"name": "Microcontroller", "credits": 4, "internal_max": 50, "ise_max": 30, "ese_max": 70},
            {"name": "Computer Networks", "credits": 3, "internal_max": 50, "ise_max": 30, "ese_max": 70}
        ]

        self.current_pnr = None
        self.current_student_name = None
        self.current_roll_no = None
        self.current_subject_index = 0
        self.entered_marks = {} 

        # --- Master Canvas for Background Layering ---
        self.bg_canvas = tk.Canvas(self.root, bg="#e8f0fe", highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)

        # --- Load & Zoom Background Image ---
        try:
            self.original_bg = tk.PhotoImage(file="image_d994fb.png")
            self.bg_photo = self.original_bg.zoom(5, 7)
            self.bg_image_id = self.bg_canvas.create_image(0, 0, image=self.bg_photo, anchor="center")
            self.bg_canvas.bind("<Configure>", self.center_background)
        except Exception as e:
            print("Background issue:", e)

        # --- Load Logo Image ---
        try:
            self.logo_photo = tk.PhotoImage(file="image_d99520.png")
            self.logo_photo = self.logo_photo.subsample(3, 3) 
            self.bg_canvas.create_image(30, 30, image=self.logo_photo, anchor="nw")
        except Exception as e:
            pass

        # --- Floating Main Container (Drop shadow illusion) ---
        self.shadow_frame = tk.Frame(self.bg_canvas, bg="#cccccc")
        self.shadow_frame.place(relx=0.505, rely=0.505, anchor="center", width=800, height=600)
        
        self.main_frame = tk.Frame(self.bg_canvas, bg="white", bd=0, relief="flat")
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center", width=800, height=600)

        self.container = tk.Frame(self.main_frame, bg="white")
        self.container.pack(fill="both", expand=True, padx=20, pady=20)

        # Modern Treeview Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=('Segoe UI', 10, 'bold'), background="#f0f0f0", foreground="#333")
        style.configure("Treeview", font=('Segoe UI', 10), rowheight=35, borderwidth=0)
        style.map("Treeview", background=[('selected', '#e3f2fd')], foreground=[('selected', 'black')])

        self.show_login_frame()

    def center_background(self, event):
        self.bg_canvas.coords(self.bg_image_id, event.width / 2, event.height / 2)

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # --- PAGE 1: PNR LOOKUP & REGISTRATION ---
    def show_login_frame(self):
        self.clear_container()
        self.entered_marks = {}

        tk.Label(self.container, text="Walchand Institute of Technology",
                 font=("Helvetica", 18, "bold"), fg="#1a73e8", bg="white").pack(pady=(20, 5))
        tk.Label(self.container, text="Faculty Grade Entry Portal", font=self.title_font, bg="white", fg="#333").pack(pady=(0, 30))

        frame_input = tk.Frame(self.container, bg="white")
        frame_input.pack(pady=10)
        
        tk.Label(frame_input, text="Enter Student PNR Number:", font=self.label_font, bg="white").grid(row=0, column=0, sticky="e", pady=10, padx=10)
        self.entry_pnr = ttk.Entry(frame_input, font=self.entry_font, width=25)
        self.entry_pnr.grid(row=0, column=1, pady=10, padx=10)
        self.entry_pnr.focus_set()

        # Custom Rounded Search Button
        btn_search = RoundedButton(self.container, text="Search Database", width=220, height=45, 
                                   btn_bg="#2196F3", hover_bg="#42A5F5", parent_bg="white", command=self.search_student_in_db)
        btn_search.pack(pady=20)

        self.details_frame = tk.Frame(self.container, bg="#f8f9fa", bd=1, relief="solid")
        self.details_frame.pack(pady=15, fill="x", padx=60)

    def search_student_in_db(self):
        for widget in self.details_frame.winfo_children():
            widget.destroy()

        pnr = self.entry_pnr.get().strip()
        if not pnr:
            messagebox.showwarning("Input Error", "Please enter a PNR Number.")
            return

        conn = sqlite3.connect('faculty_grading.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name, roll_no FROM students WHERE pnr=?", (pnr,))
        result = cursor.fetchone()
        conn.close()

        if result:
            name, roll_no = result
            tk.Label(self.details_frame, text="✓ Student Found in Database", font=self.header_font, bg="#f8f9fa", fg="#2e7d32").pack(pady=(15, 5))
            tk.Label(self.details_frame, text=f"Name: {name}  |  Roll No: {roll_no}", font=("Segoe UI", 13, "bold"), bg="#f8f9fa").pack(pady=10)

            btn_proceed = RoundedButton(self.details_frame, text="Proceed to Grading", width=220, height=45, 
                                        btn_bg="#4CAF50", hover_bg="#66BB6A", parent_bg="#f8f9fa", command=lambda: self.start_grading(pnr, name, roll_no))
            btn_proceed.pack(pady=(10, 20))
        else:
            tk.Label(self.details_frame, text="⚠ New Student: Please Register", font=self.header_font, bg="#f8f9fa", fg="#d32f2f").pack(pady=(15, 5))
            
            reg_frame = tk.Frame(self.details_frame, bg="#f8f9fa")
            reg_frame.pack(pady=10)

            tk.Label(reg_frame, text="Student Name:", font=self.label_font, bg="#f8f9fa").grid(row=0, column=0, pady=5, padx=5, sticky="e")
            name_entry = ttk.Entry(reg_frame, font=self.entry_font, width=22)
            name_entry.grid(row=0, column=1, pady=5, padx=5)

            tk.Label(reg_frame, text="Roll Number:", font=self.label_font, bg="#f8f9fa").grid(row=1, column=0, pady=5, padx=5, sticky="e")
            roll_entry = ttk.Entry(reg_frame, font=self.entry_font, width=22)
            roll_entry.grid(row=1, column=1, pady=5, padx=5)

            btn_register = RoundedButton(self.details_frame, text="Register & Proceed", width=220, height=45, 
                                         btn_bg="#FF9800", hover_bg="#FFB74D", parent_bg="#f8f9fa", 
                                         command=lambda: self.register_and_proceed(pnr, name_entry.get(), roll_entry.get()))
            btn_register.pack(pady=(10, 20))

    def register_and_proceed(self, pnr, name, roll_no):
        name = name.strip()
        roll_no = roll_no.strip()
        if not name or not roll_no:
            messagebox.showerror("Validation Error", "Please provide both Name and Roll Number.")
            return
            
        conn = sqlite3.connect('faculty_grading.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (pnr, name, roll_no) VALUES (?, ?, ?)", (pnr, name, roll_no))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Student '{name}' successfully registered.")
        self.start_grading(pnr, name, roll_no)

    def start_grading(self, pnr, name, roll_no):
        self.current_pnr = pnr
        self.current_student_name = name
        self.current_roll_no = roll_no
        self.show_tabbed_entry_frame(0) 

    # --- PAGE 2: MODERN TABBED MARKS ENTRY UI ---
    def show_tabbed_entry_frame(self, subject_index=0):
        self.clear_container()
        self.current_subject_index = subject_index

        # Top Information Banner
        header_frame = tk.Frame(self.container, bg="#f1f3f4", pady=12)
        header_frame.pack(fill="x")
        info_str = f"Student: {self.current_student_name}   |   Roll: {self.current_roll_no}   |   PNR: {self.current_pnr}"
        tk.Label(header_frame, text=info_str, font=("Segoe UI", 11, "bold"), bg="#f1f3f4", fg="#3c4043").pack()

        # Body Frame to hold Left Tabs and Right Content
        body_frame = tk.Frame(self.container, bg="white")
        body_frame.pack(fill="both", expand=True, pady=15)

        # ---------------- LEFT SIDE: MODERN TABS ----------------
        sidebar_frame = tk.Frame(body_frame, bg="#f8f9fa", width=240)
        sidebar_frame.pack(side="left", fill="y", padx=(0, 20))
        sidebar_frame.pack_propagate(False) 
        
        tk.Label(sidebar_frame, text="Subjects Menu", font=self.header_font, bg="#f8f9fa", fg="#5f6368").pack(pady=(15, 10))

        # Dynamic Tabs Generation
        for i, sub in enumerate(self.subjects):
            is_active = (i == subject_index)
            is_completed = sub['name'] in self.entered_marks
            
            if is_active:
                bg_color = "#e8f0fe"
                fg_color = "#1a73e8"
                indicator = "▶"
            elif is_completed:
                bg_color = "#e6f4ea"
                fg_color = "#137333"
                indicator = "✓"
            else:
                bg_color = "#f8f9fa"
                fg_color = "#5f6368"
                indicator = "○"
                
            btn_text = f" {indicator}  {sub['name']}"
            
            # Interactive Flat Label Tabs
            lbl = tk.Label(sidebar_frame, text=btn_text, font=("Segoe UI", 11, "bold" if is_active else "normal"), 
                           bg=bg_color, fg=fg_color, anchor="w", padx=15, pady=12, cursor="hand2")
            
            # Hover glow effects for tabs
            if not is_active:
                hover_shade = "#ceead6" if is_completed else "#f1f3f4"
                lbl.bind("<Enter>", lambda e, l=lbl, c=hover_shade: l.config(bg=c))
                lbl.bind("<Leave>", lambda e, l=lbl, c=bg_color: l.config(bg=c))
            
            lbl.bind("<Button-1>", lambda e, idx=i: self.show_tabbed_entry_frame(idx))
            lbl.pack(fill="x", pady=2, padx=10)

        # Bottom of sidebar navigation
        btn_home = tk.Label(sidebar_frame, text="🔙 Return Home", font=("Segoe UI", 10, "bold"), bg="#f8f9fa", fg="#d32f2f", cursor="hand2")
        btn_home.bind("<Button-1>", lambda e: self.show_login_frame())
        btn_home.pack(side="bottom", pady=20)


        # ---------------- RIGHT SIDE: CONTENT ENTRY ----------------
        content_frame = tk.Frame(body_frame, bg="white")
        content_frame.pack(side="left", fill="both", expand=True)

        sub_config = self.subjects[subject_index]
        tk.Label(content_frame, text=f"Marks Entry: {sub_config['name']}", font=self.title_font, fg="#1a73e8", bg="white").pack(pady=(15, 25))

        input_frame = tk.Frame(content_frame, bg="white")
        input_frame.pack(pady=10)

        self.current_entries = {}
        fields = [("Internal", "internal", sub_config["internal_max"]), 
                  ("In-Sem (ISE)", "ise", sub_config["ise_max"]), 
                  ("End-Sem (ESE)", "ese", sub_config["ese_max"])]

        existing_data = self.entered_marks.get(sub_config['name'], {})

        for idx, (lbl_txt, key, mx) in enumerate(fields):
            tk.Label(input_frame, text=f"{lbl_txt} (Max {mx}):", font=self.label_font, bg="white").grid(row=idx, column=0, sticky="e", pady=15, padx=15)
            entry = ttk.Entry(input_frame, font=self.entry_font, width=15)
            entry.grid(row=idx, column=1, pady=15)
            
            if key in existing_data:
                entry.insert(0, str(int(existing_data[key])))
                
            self.current_entries[key] = entry

        # --- KEYBOARD NAVIGATION LOGIC ---
        def focus_next(event, next_widget):
            next_widget.focus_set()
            return "break" # Prevents default enter key behavior
            
        self.current_entries['internal'].bind("<Return>", lambda e: focus_next(e, self.current_entries['ise']))
        self.current_entries['ise'].bind("<Return>", lambda e: focus_next(e, self.current_entries['ese']))
        self.current_entries['ese'].bind("<Return>", self.save_and_next_tab) # Pressing enter on ESE saves the tab

        # Auto-focus the first box
        self.current_entries['internal'].focus_set()

        btn_save = RoundedButton(content_frame, text="Save Subject (Enter ↵)", width=240, height=45, 
                                 btn_bg="#FF9800", hover_bg="#FFB74D", parent_bg="white", command=self.save_and_next_tab)
        btn_save.pack(pady=30)
        
        # --- FINALIZE REPORT BUTTON ---
        if len(self.entered_marks) == len(self.subjects):
            btn_finalize = RoundedButton(content_frame, text="✅ Generate Final Report", width=280, height=50, 
                                         btn_bg="#4CAF50", hover_bg="#66BB6A", parent_bg="white", command=self.save_to_db_and_show_results)
            btn_finalize.pack(pady=10)
        else:
            remaining = len(self.subjects) - len(self.entered_marks)
            tk.Label(content_frame, text=f"({remaining} subject(s) remaining to unlock Final Report)", font=self.label_font, fg="#9aa0a6", bg="white").pack(pady=15)

    def save_and_next_tab(self, event=None):
        idx = self.current_subject_index
        sub_config = self.subjects[idx]
        parsed = {}
        
        try:
            for key in ['internal', 'ise', 'ese']:
                val = float(self.current_entries[key].get().strip())
                if not (0 <= val <= sub_config[f"{key}_max"]): 
                    raise ValueError(f"Invalid range for {key}")
                parsed[key] = val

            parsed['credits'] = sub_config['credits']
            self.entered_marks[sub_config["name"]] = parsed
            
            # If all subjects complete, refresh current tab to show Finalize button
            if len(self.entered_marks) == len(self.subjects):
                self.show_tabbed_entry_frame(idx) 
            else:
                # Find the next incomplete tab automatically
                next_idx = (idx + 1) % len(self.subjects)
                while self.subjects[next_idx]['name'] in self.entered_marks and next_idx != idx:
                    next_idx = (next_idx + 1) % len(self.subjects)
                self.show_tabbed_entry_frame(next_idx) 
                
        except ValueError:
            messagebox.showerror("Validation Error", "Please enter valid numeric marks within the allowed limits.")

    def save_to_db_and_show_results(self):
        conn = sqlite3.connect('faculty_grading.db')
        cursor = conn.cursor()
        for subj, marks in self.entered_marks.items():
            cursor.execute('INSERT OR REPLACE INTO marks VALUES (?, ?, ?, ?, ?, ?)', 
                           (self.current_pnr, subj, marks['internal'], marks['ise'], marks['ese'], marks['credits']))
        conn.commit()
        conn.close()
        self.show_results_frame()

    # --- GRADING LOGIC ---
    def calculate_grade(self, tot, mx, ese):
        if ese < 28:
            return "Fail"
        percentage = (tot / mx) * 100
        if percentage >= 90: return "A++"
        elif percentage >= 80: return "A+"
        elif percentage >= 70: return "A"
        elif percentage >= 60: return "B"
        elif percentage >= 50: return "C"
        else: return "Pass"

    # --- PAGE 3: TABULAR FINAL REPORT ---
    def show_results_frame(self):
        self.clear_container()

        tk.Label(self.container, text="Final Performance Report", font=self.title_font, fg="#1a73e8", bg="white").pack(pady=(15, 10))
        
        info_frame = tk.Frame(self.container, bg="#f8f9fa", pady=10, bd=1, relief="solid")
        info_frame.pack(fill="x", padx=40, pady=5)
        
        info_str = f"PNR: {self.current_pnr}   |   Name: {self.current_student_name}   |   Roll: {self.current_roll_no}"
        tk.Label(info_frame, text=info_str, font=("Segoe UI", 12, "bold"), fg="#333", bg="#f8f9fa").pack()

        table_frame = tk.Frame(self.container, bg="white")
        table_frame.pack(fill="x", padx=30, pady=15)

        columns = ("Subject", "Internal", "ISE", "ESE", "Total", "Grade", "Credits")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=5)
        
        tree.heading("Subject", text="Subject")
        tree.column("Subject", width=160, anchor="w")
        tree.heading("Internal", text="Int(50)")
        tree.column("Internal", width=60, anchor="center")
        tree.heading("ISE", text="ISE(30)")
        tree.column("ISE", width=60, anchor="center")
        tree.heading("ESE", text="ESE(70)")
        tree.column("ESE", width=60, anchor="center")
        tree.heading("Total", text="Total(150)")
        tree.column("Total", width=80, anchor="center")
        tree.heading("Grade", text="Grade")
        tree.column("Grade", width=60, anchor="center")
        tree.heading("Credits", text="Credits")
        tree.column("Credits", width=60, anchor="center")
        tree.pack(fill="x")

        self.total_earned = 0
        self.total_max = 0
        self.total_credits = 0
        self.earned_credits = 0
        total_points = 0
        self.overall_ese_fail = False

        for sub_config in self.subjects:
            subj = sub_config["name"]
            marks = self.entered_marks[subj]
            
            tot = marks['internal'] + marks['ise'] + marks['ese']
            mx = sub_config['internal_max'] + sub_config['ise_max'] + sub_config['ese_max']
            
            self.total_earned += tot
            self.total_max += mx
            self.total_credits += marks['credits']

            grade = self.calculate_grade(tot, mx, marks['ese'])
            if grade == "Fail":
                self.overall_ese_fail = True
            else:
                self.earned_credits += marks['credits']

            total_points += ((tot / mx) * 10.0) * marks['credits']

            tree.insert("", tk.END, values=(
                subj, f"{marks['internal']:.0f}", f"{marks['ise']:.0f}", 
                f"{marks['ese']:.0f}", f"{tot:.1f}/150", grade, f"{marks['credits']:.1f}"
            ))

        self.overall_average = (self.total_earned / self.total_max) * 100 if self.total_max > 0 else 0
        self.final_cgpa = total_points / self.total_credits if self.total_credits > 0 else 0

        summary_frame = tk.Frame(self.container, bd=0, bg="#e8f0fe", padx=20, pady=15)
        summary_frame.pack(fill="x", padx=40, pady=10)

        left_stats = tk.Frame(summary_frame, bg="#e8f0fe")
        left_stats.pack(side="left", padx=20)
        tk.Label(left_stats, text=f"Overall Marks: {self.total_earned:.1f} / {self.total_max}", font=self.label_font, bg="#e8f0fe").pack(anchor="w", pady=2)
        tk.Label(left_stats, text=f"Overall Average: {self.overall_average:.2f}%", font=self.label_font, bg="#e8f0fe").pack(anchor="w", pady=2)
        
        right_stats = tk.Frame(summary_frame, bg="#e8f0fe")
        right_stats.pack(side="left", padx=40)
        tk.Label(right_stats, text=f"Credits Earned: {self.earned_credits} / {self.total_credits}", font=self.label_font, bg="#e8f0fe").pack(anchor="w", pady=2)
        tk.Label(right_stats, text=f"SGPA: {self.final_cgpa:.2f}", font=self.label_font, bg="#e8f0fe").pack(anchor="w", pady=2)
        
        cgpa_str = f"Final CGPA: {self.final_cgpa:.2f}"
        tk.Label(summary_frame, text=cgpa_str, font=("Segoe UI", 16, "bold"), fg="#d32f2f" if self.overall_ese_fail else "#137333", bg="#e8f0fe").pack(side="right", padx=20)

        # Action Buttons using RoundedButton
        btn_frame = tk.Frame(self.container, bg="white")
        btn_frame.pack(pady=15)

        btn_pdf = RoundedButton(btn_frame, text="📄 Save HTML Report", width=220, height=45, 
                                btn_bg="#f44336", hover_bg="#ef5350", parent_bg="white", command=self.export_to_printable_html)
        btn_pdf.pack(side=tk.LEFT, padx=15)

        btn_home = RoundedButton(btn_frame, text="🏠 New Student", width=200, height=45, 
                                 btn_bg="#5f6368", hover_bg="#80868b", parent_bg="white", command=self.show_login_frame)
        btn_home.pack(side=tk.LEFT, padx=15)

    # --- PURE PYTHON PDF EXPORT WORKAROUND ---
    def export_to_printable_html(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("Report File", "*.html")],
            title="Save Report",
            initialfile=f"Report_{self.current_pnr}.html"
        )
        if not file_path: return 

        status_text = " (Failed)" if self.overall_ese_fail else ""

        html_content = f"""
        <html>
        <head>
            <title>Academic Report - {self.current_student_name}</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; color: #333; }}
                h2 {{ color: #1a73e8; text-align: center; border-bottom: 2px solid #1a73e8; padding-bottom: 10px; }}
                .info-box {{ text-align: center; font-size: 16px; margin: 20px 0; padding: 15px; background-color: #f8f9fa; border: 1px solid #ddd; border-radius: 8px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ border: 1px solid #aaa; padding: 12px; text-align: center; }}
                th {{ background-color: #e0e0e0; font-weight: bold; }}
                .summary {{ margin-top: 30px; font-size: 16px; padding: 20px; border: 2px solid #333; background-color: #fdfdfd; border-radius: 8px; }}
                .summary-item {{ margin-bottom: 8px; }}
                .cgpa {{ font-size: 24px; font-weight: bold; color: {'#d32f2f' if self.overall_ese_fail else '#137333'}; }}
            </style>
        </head>
        <body>
            <h2>Walchand Institute of Technology - Final Report</h2>
            <div class="info-box">
                <strong>PNR:</strong> {self.current_pnr} &nbsp;&nbsp;|&nbsp;&nbsp;
                <strong>Name:</strong> {self.current_student_name} &nbsp;&nbsp;|&nbsp;&nbsp;
                <strong>Roll No:</strong> {self.current_roll_no}
            </div>
            <table>
                <tr>
                    <th>Subject</th><th>Internal (50)</th><th>ISE (30)</th><th>ESE (70)</th><th>Total (150)</th><th>Grade</th><th>Credits</th>
                </tr>
        """
        for sub_config in self.subjects:
            subj = sub_config["name"]
            marks = self.entered_marks[subj]
            tot = marks['internal'] + marks['ise'] + marks['ese']
            mx = sub_config['internal_max'] + sub_config['ise_max'] + sub_config['ese_max']
            grade = self.calculate_grade(tot, mx, marks['ese'])

            html_content += f"""
                <tr>
                    <td style="text-align: left;">{subj}</td>
                    <td>{int(marks['internal'])}</td>
                    <td>{int(marks['ise'])}</td>
                    <td>{int(marks['ese'])}</td>
                    <td><strong>{tot:.1f}</strong></td>
                    <td style="color: {'red' if grade == 'Fail' else 'black'}; font-weight: bold;">{grade}</td>
                    <td>{marks['credits']}</td>
                </tr>
            """
     
        html_content += f"""
            </table>
            <div class="summary">
                <div class="summary-item"><strong>Overall Marks:</strong> {self.total_earned:.1f} / {self.total_max}</div>
                <div class="summary-item"><strong>Overall Average:</strong> {self.overall_average:.2f}%</div>
                <div class="summary-item"><strong>Credits Earned:</strong> {self.earned_credits} / {self.total_credits}</div>
                <div class="summary-item"><strong>SGPA:</strong> {self.final_cgpa:.2f}</div>
                <br>
                <div class="summary-item">Final CGPA: <span class="cgpa">{self.final_cgpa:.2f}</span> <span style="color: #d32f2f; font-size: 16px;">{status_text}</span></div>
            </div>
            <script>window.onload = function() {{ window.print(); }}</script>
        </body>
        </html>
        """
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            webbrowser.open(file_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report.\nError: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MarksEntryApp(root)
    root.mainloop()