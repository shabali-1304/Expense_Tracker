import tkinter as tk 
from tkinter import ttk, messagebox
from tkcalendar import Calendar
import sqlite3
from datetime import date
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DB_NAME = "expense.db"

#  database 
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            ttype TEXT NOT NULL,
            tdate TEXT NOT NULL
        )
    """)
    # user table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

    # login & setup
def center_window(win, width, height):
    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()

    x = (screen_w // 2) - (width // 2)
    y = (screen_h // 2) - (height // 2)

    win.geometry(f"{width}x{height}+{x}+{y}")

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login / Signup")
        width, height = 450, 350
        center_window(self.root, width, height)

        self.container = tk.Frame(root)
        self.container.pack(fill="both", expand=True)

        self.show_login()  

    
    def show_login(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        login = tk.Frame(self.container)
        login.pack(fill="both", expand=True)

        tk.Label(login, text="LOGIN", font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(login, text="Username").pack()
        self.username = tk.Entry(login)
        self.username.pack()

        tk.Label(login, text="Password").pack()
        self.password = tk.Entry(login, show="*")
        self.password.pack()

        tk.Button(login, text="Login", command=self.login).pack(pady=10)

        tk.Button(
            login,
            text="Don't have an account? Sign Up",
            fg="blue",
            relief="flat",
            command=self.show_signup
        ).pack()

    def show_signup(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        signup = tk.Frame(self.container)
        signup.pack(fill="both", expand=True)

        tk.Label(signup, text="SIGN UP", font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(signup, text="New Username").pack()
        self.new_user = tk.Entry(signup)
        self.new_user.pack()

        tk.Label(signup, text="New Password").pack()
        self.new_pass = tk.Entry(signup, show="*")
        self.new_pass.pack()

        tk.Button(signup, text="Create Account", command=self.signup).pack(pady=10)

        tk.Button(
            signup,
            text="Back to Login",
            fg="blue",
            relief="flat",
            command=self.show_login
        ).pack()

    def login(self):
        user = self.username.get().strip()
        pwd = self.password.get().strip()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        result = cur.fetchone()
        conn.close()

        if result:
            messagebox.showinfo("Success", "Login Successful!")
            self.root.destroy()  

            # open expense
            app_root = tk.Tk()
            ExpenseApp(app_root)
            app_root.mainloop()

        else:
            messagebox.showerror("Error", "Invalid username or password")

    def signup(self):
        user = self.new_user.get().strip()
        pwd = self.new_pass.get().strip()

        if user == "" or pwd == "":
            messagebox.showerror("Error", "All fields required")
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        try:
            cur.execute("INSERT INTO users(username, password) VALUES (?, ?)", (user, pwd))
            conn.commit()
            messagebox.showinfo("Success", "Account created!")

            self.show_login()

        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")

        conn.close()

def insert_transaction(title, amount, ttype, tdate):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO transactions(title, amount, ttype, tdate) VALUES(?,?,?,?)",
                (title, amount, ttype, tdate))
    conn.commit()
    conn.close()

def update_transaction(rowid, title, amount, ttype, tdate):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE transactions SET title=?, amount=?, ttype=?, tdate=? WHERE id=?",
                (title, amount, ttype, tdate, rowid))
    conn.commit()
    conn.close()

def delete_transaction(rowid):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM transactions WHERE id=?", (rowid,))
    conn.commit()
    conn.close()

def fetch_all():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM transactions ORDER BY tdate ASC")
    rows = cur.fetchall()
    conn.close()
    return rows


#  class
class ExpenseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.state('zoomed')
        self.edit_id = None

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main_frame = ttk.Frame(root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.rowconfigure(1, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        #  chart 
        chart_frame = ttk.LabelFrame(main_frame, text="Transactions Summary", padding=10)
        chart_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        chart_frame.rowconfigure(0, weight=1)
        chart_frame.columnconfigure(0, weight=1)

        self.fig = Figure(figsize=(4, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.axis("equal")
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        # form 
        form = ttk.LabelFrame(main_frame, text="Input Transaction", padding=15)
        form.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Transaction Title:").grid(row=0, column=0, sticky="w", pady=5)
        self.title_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.title_var).grid(row=0, column=1, sticky="ew", pady=5)

        ttk.Label(form, text="Amount:").grid(row=1, column=0, sticky="w", pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.amount_var).grid(row=1, column=1, sticky="ew", pady=5)

        ttk.Label(form, text="Transaction Type:").grid(row=2, column=0, sticky="w", pady=5)
        self.type_var = tk.StringVar(value="EXPENSE")
        ttk.Combobox(form, textvariable=self.type_var,
                     values=["EXPENSE", "INCOME", "OTHER"],
                     state="readonly").grid(row=2, column=1, sticky="ew", pady=5)

        ttk.Label(form, text="Select Date:").grid(row=3, column=0, sticky="w", pady=5)
        self.calendar = Calendar(form, selectmode='day', date_pattern='yyyy-mm-dd')
        self.calendar.grid(row=3, column=1, sticky="ew", pady=5)

        #  buttons
        chart_btn_frame = ttk.Frame(form)
        chart_btn_frame.grid(row=4, column=0, columnspan=2, pady=5)
        ttk.Button(chart_btn_frame, text="📈 Line Chart", command=self.show_line_chart).pack(side=tk.LEFT, padx=5)
        ttk.Button(chart_btn_frame, text="📊 Bar Chart", command=self.show_category_chart).pack(side=tk.LEFT, padx=5)
        ttk.Button(chart_btn_frame, text="📄 Summary", command=self.show_summary).pack(side=tk.LEFT, padx=5)

        # buttons add/edit/delete
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="Add / Save", command=self.add_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Edit Selected", command=self.edit_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=5)

        #  table
        table_frame = ttk.LabelFrame(main_frame, text="Transaction Records", padding=10)
        table_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        columns = ("id", "title", "amount", "ttype", "tdate")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("title", text="Transaction Category")
        self.tree.heading("amount", text="Amount")
        self.tree.heading("ttype", text="Type")
        self.tree.heading("tdate", text="Date")

        self.tree.column("id", width=0, stretch=False)
        self.tree.column("title", width=300)
        self.tree.column("amount", width=100)
        self.tree.column("ttype", width=120)
        self.tree.column("tdate", width=120)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.tree.bind("<Double-1>", lambda e: self.edit_selected())


        self.load_data()
        self.update_chart()

    #  crud
    def add_transaction(self):
        title = self.title_var.get().strip()
        amount = self.amount_var.get().strip()
        ttype = self.type_var.get()
        tdate = self.calendar.get_date()

        if not title or not amount:
            messagebox.showerror("Error", "Please fill all fields")
            return

        try:
            amount = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return

        if self.edit_id:
            update_transaction(self.edit_id, title, amount, ttype, tdate)
            self.edit_id = None
        else:
            insert_transaction(title, amount, ttype, tdate)

        self.clear_form()
        self.load_data()
        self.update_chart()

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        rows = fetch_all()
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def edit_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select", "Select a row to edit")
            return
        values = self.tree.item(selected[0], "values")
        self.edit_id = values[0]
        self.title_var.set(values[1])
        self.amount_var.set(values[2])
        self.type_var.set(values[3])
        self.calendar.selection_set(values[4])
        messagebox.showinfo("Edit Mode", "Edit fields and click 'Add / Save'")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select", "Select a row to delete")
            return
        values = self.tree.item(selected[0], "values")
        delete_transaction(values[0])
        self.load_data()
        self.update_chart()

    def clear_form(self):
        self.title_var.set("")
        self.amount_var.set("")
        self.type_var.set("EXPENSE")
        self.calendar.selection_set(date.today())
        self.edit_id = None

    #  charts 
    def update_chart(self):
        """Updates the small pie chart in the main window"""
        data = fetch_all()
        totals = {"EXPENSE": 0, "INCOME": 0, "OTHER": 0}
        for _, _, amt, ttype, _ in data:
            totals[ttype] += float(amt)

        self.ax.clear()
        labels = [k for k, v in totals.items() if v != 0]
        sizes = [v for v in totals.values() if v != 0]

        if sizes:
            self.ax.pie(sizes, labels=labels, startangle=90, wedgeprops=dict(width=0.4))
        else:
            self.ax.text(0.5, 0.5, "No Data", ha='center', va='center')
        self.ax.set_title("Transaction Types")
        self.canvas.draw()

    # line chart
    def show_line_chart(self):
        data = fetch_all()
        if not data:
            messagebox.showinfo("Info", "No data available.")
            return

        daily = {}
        for _, _, amt, _, tdate in data:
            daily[tdate] = daily.get(tdate, 0) + float(amt)

        fig = Figure(figsize=(5, 6), dpi=150)
        ax = fig.add_subplot(111)
        fig.subplots_adjust(left=0.15, right=0.95, top=0.9, bottom=0.3)
        ax.plot(list(daily.keys()), list(daily.values()), marker='o')
        ax.set_title("Daily Transaction Totals")
        ax.set_xlabel("Date", fontsize=8)
        ax.set_ylabel("Amount", fontsize=8)
        ax.tick_params(axis='x', labelsize=5, rotation=35)
        ax.tick_params(axis='y', labelsize=5)

        win = tk.Toplevel(self.root)
        win.title("Line Chart")
        win.geometry("650x400")
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        canvas.draw()

    # bar chart
    def show_category_chart(self):
        data = fetch_all()
        if not data:
            messagebox.showinfo("Info", "No data available.")
            return
 
        category_totals = {}
        for _, title, amt, _, _ in data:
            category_totals[title] = category_totals.get(title, 0) + float(amt)

        fig = Figure(figsize=(4, 6), dpi=150)
        ax = fig.add_subplot(111)
        fig.subplots_adjust(left=0.15, right=0.95, top=0.9, bottom=0.3)
        ax.bar(category_totals.keys(), category_totals.values(), width=0.5)
        ax.set_title("Transaction Categories", fontsize=10)
        ax.set_xlabel("Category", fontsize=8)
        ax.set_ylabel("Total Amount", fontsize=8)
        ax.tick_params(axis='x', labelsize=5, rotation=35)
        ax.tick_params(axis='y', labelsize=5)

        win = tk.Toplevel(self.root)
        win.title("Bar Chart")
        win.geometry("650x400")
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        canvas.draw()

    # summary
    def show_summary(self):
        data = fetch_all()
        if not data:
            messagebox.showerror("Error", "No data found")
            return

        total_spent = sum(float(row[2]) for row in data)
        total_transactions = len(data)
        highest_expense = max(float(row[2]) for row in data)

        win = tk.Toplevel(self.root)
        win.title("Summary")
        win.geometry("600x300")

        tk.Label(win, text="Expense Summary", font=("Arial", 18, "bold")).pack(pady=10)

        container = tk.Frame(win, bg="#f0f0f0")
        container.pack(expand=True, fill="both")

        box_frame = tk.Frame(container, bg="#f0f0f0")
        box_frame.pack(pady=20)

        def create_box(parent, icon, title, value):
            box = tk.Frame(parent, bg="white", bd=1, relief="solid", padx=20, pady=15)
            box.pack(side=tk.LEFT, padx=20)

            tk.Label(box, text=icon, font=("Arial", 32), bg="white").pack()
            tk.Label(box, text=title, font=("Arial", 12, "bold"), bg="white").pack()
            tk.Label(box, text=value, font=("Arial", 11), bg="white").pack(pady=5)

        create_box(box_frame, "💰", "Total Spent", f"₹ {total_spent:.2f}")
        create_box(box_frame, "📄", "Transactions", str(total_transactions))
        create_box(box_frame, "📊", "Highest Expense", f"₹ {highest_expense:.2f}")

# run
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()
