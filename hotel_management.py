"""
Royal Stay Hotel & Resort - Hotel Management System
Python desktop application using Tkinter + SQLite.
Run: python hotel_management.py
Default login: admin / admin123
All sample rates and tax values are configurable from Settings.
"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from pathlib import Path

DB_FILE = Path(__file__).with_name("royal_stay.db")
HOTEL_NAME = "Royal Stay Hotel & Resort"

NAVY = "#142B4A"
BLUE = "#244E78"
GOLD = "#D6AE55"
BG = "#F2F5F9"
WHITE = "#FFFFFF"
GREEN = "#21865B"
RED = "#B94343"
AMBER = "#C58A20"
TEXT = "#263648"


def connect():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT DEFAULT 'Admin');
        CREATE TABLE IF NOT EXISTS rooms(
            id INTEGER PRIMARY KEY, number TEXT UNIQUE, room_type TEXT,
            rate REAL NOT NULL, status TEXT DEFAULT 'Available');
        CREATE TABLE IF NOT EXISTS customers(
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL,
            email TEXT DEFAULT '', address TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, room_id INTEGER NOT NULL,
            check_in TEXT NOT NULL, check_out TEXT NOT NULL, status TEXT DEFAULT 'Booked',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(id),
            FOREIGN KEY(room_id) REFERENCES rooms(id));
        CREATE TABLE IF NOT EXISTS menu_items(
            id INTEGER PRIMARY KEY, name TEXT UNIQUE, price REAL NOT NULL, available INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS food_orders(
            id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL, item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL, line_total REAL NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(booking_id) REFERENCES bookings(id),
            FOREIGN KEY(item_id) REFERENCES menu_items(id));
        CREATE TABLE IF NOT EXISTS bills(
            id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL UNIQUE,
            room_total REAL, food_total REAL, tax_rate REAL, tax REAL,
            discount REAL DEFAULT 0, total REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(booking_id) REFERENCES bookings(id));
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
        """)
        con.execute("INSERT OR IGNORE INTO users(username,password,role) VALUES('admin','admin123','Admin')")
        for i in range(1, 51):
            room_type = "Deluxe" if i <= 20 else ("Suite" if i <= 30 else "Standard")
            rate = 2500 if room_type == "Deluxe" else (4000 if room_type == "Suite" else 1500)
            con.execute("INSERT OR IGNORE INTO rooms(number,room_type,rate,status) VALUES(?,?,?,'Available')",
                        (f"{i:03}", room_type, rate))
        for name, price in [("Veg Thali",150),("Paneer Butter Masala",250),
                            ("Veg Biryani",200),("Coffee",50),("Cold Drink",40)]:
            con.execute("INSERT OR IGNORE INTO menu_items(name,price) VALUES(?,?)", (name,price))
        for key, value in [("tax_rate","5"),("hotel_name",HOTEL_NAME)]:
            con.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (key,value))


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(HOTEL_NAME + " | Hotel Management System")
        self.geometry("1200x760")
        self.minsize(1000, 650)
        self.configure(bg=BG)
        self.current_user = None
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=29, font=("Segoe UI", 10),
                             background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                             background="#E7EDF4", foreground=NAVY)
        self.style.map("Treeview", background=[("selected", "#DCE8F5")])
        self.login_screen()

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def login_screen(self):
        self.clear()
        outer = tk.Frame(self, bg=NAVY)
        outer.pack(fill="both", expand=True)
        card = tk.Frame(outer, bg=WHITE, padx=48, pady=38)
        card.place(relx=.5, rely=.5, anchor="center")
        tk.Label(card, text="ROYAL STAY", bg=WHITE, fg=GOLD,
                 font=("Segoe UI", 25, "bold")).pack()
        tk.Label(card, text="HOTEL & RESORT", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 11, "bold")).pack(pady=(0,24))
        tk.Label(card, text="Staff Login", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(0,14))
        tk.Label(card, text="Username", bg=WHITE, fg=TEXT).pack(anchor="w")
        self.user_entry = ttk.Entry(card, width=34, font=("Segoe UI", 11))
        self.user_entry.pack(pady=(4,12), ipady=5)
        tk.Label(card, text="Password", bg=WHITE, fg=TEXT).pack(anchor="w")
        self.pass_entry = ttk.Entry(card, width=34, show="•", font=("Segoe UI", 11))
        self.pass_entry.pack(pady=(4,18), ipady=5)
        ttk.Button(card, text="LOGIN", command=self.login).pack(fill="x", ipady=7)
        tk.Label(card, text="Demo login: admin / admin123", bg=WHITE, fg="#718096",
                 font=("Segoe UI", 9)).pack(pady=(14,0))
        self.pass_entry.bind("<Return>", lambda e: self.login())
        self.user_entry.focus()

    def login(self):
        with connect() as con:
            row = con.execute("SELECT * FROM users WHERE username=? AND password=?",
                              (self.user_entry.get().strip(), self.pass_entry.get())).fetchone()
        if not row:
            messagebox.showerror("Login failed", "Incorrect username or password.")
            return
        self.current_user = row["username"]
        self.main_screen()

    def main_screen(self):
        self.clear()
        shell = tk.Frame(self, bg=BG)
        shell.pack(fill="both", expand=True)
        side = tk.Frame(shell, bg=NAVY, width=220)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="ROYAL STAY", bg=NAVY, fg=GOLD,
                 font=("Segoe UI", 19, "bold")).pack(pady=(28,2))
        tk.Label(side, text="HOTEL MANAGEMENT", bg=NAVY, fg="#DCE6F1",
                 font=("Segoe UI", 8, "bold")).pack(pady=(0,28))
        self.content = tk.Frame(shell, bg=BG)
        self.content.pack(side="right", fill="both", expand=True)
        for label, fn in [
            ("Dashboard", self.dashboard), ("Room Booking", self.booking_page),
            ("Customers", self.customers_page), ("Room Management", self.rooms_page),
            ("Restaurant", self.restaurant_page), ("Billing", self.billing_page),
            ("Reports", self.reports_page), ("Settings", self.settings_page),
            ("Logout", self.logout)]:
            tk.Button(side, text="  " + label, command=fn, anchor="w",
                      bg=NAVY, fg=WHITE, activebackground=BLUE, activeforeground=WHITE,
                      relief="flat", bd=0, padx=18, pady=12,
                      font=("Segoe UI", 10, "bold"), cursor="hand2").pack(fill="x")
        self.dashboard()

    def logout(self):
        self.current_user = None
        self.login_screen()

    def page(self, title, subtitle=""):
        for w in self.content.winfo_children():
            w.destroy()
        head = tk.Frame(self.content, bg=WHITE, padx=28, pady=18)
        head.pack(fill="x")
        tk.Label(head, text=title, bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(head, text=subtitle, bg=WHITE, fg="#718096",
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(4,0))
        body = tk.Frame(self.content, bg=BG, padx=25, pady=22)
        body.pack(fill="both", expand=True)
        return body

    def button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, bg=BLUE, fg=WHITE,
                         activebackground=NAVY, activeforeground=WHITE,
                         relief="flat", padx=14, pady=8, font=("Segoe UI", 9, "bold"),
                         cursor="hand2")

    def table(self, parent, columns, headings=None, height=12):
        frame = tk.Frame(parent, bg=BG)
        frame.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=(headings or {}).get(col, col.replace("_"," ").title()))
            tree.column(col, width=125, anchor="center")
        y = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=y.set)
        tree.pack(side="left", fill="both", expand=True)
        y.pack(side="right", fill="y")
        return tree

    def dashboard(self):
        body = self.page("Dashboard", f"Welcome, {self.current_user}  •  {date.today().strftime('%d %B %Y')}")
        with connect() as con:
            total = con.execute("SELECT COUNT(*) n FROM rooms").fetchone()["n"]
            booked = con.execute("SELECT COUNT(*) n FROM rooms WHERE status IN ('Booked','Occupied')").fetchone()["n"]
            available = con.execute("SELECT COUNT(*) n FROM rooms WHERE status='Available'").fetchone()["n"]
            customers = con.execute("SELECT COUNT(*) n FROM customers").fetchone()["n"]
            recent = con.execute("""SELECT c.name,r.number,b.check_in,b.status
                FROM bookings b JOIN customers c ON c.id=b.customer_id
                JOIN rooms r ON r.id=b.room_id ORDER BY b.id DESC LIMIT 8""").fetchall()
        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x")
        for label, value in [("TOTAL ROOMS",total),("BOOKED / OCCUPIED",booked),
                             ("AVAILABLE",available),("CUSTOMERS",customers)]:
            card = tk.Frame(cards, bg=WHITE, padx=22, pady=18, highlightbackground="#E1E7EF", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0,12))
            tk.Label(card, text=label, bg=WHITE, fg="#718096", font=("Segoe UI",9,"bold")).pack(anchor="w")
            tk.Label(card, text=str(value), bg=WHITE, fg=NAVY, font=("Segoe UI",25,"bold")).pack(anchor="w", pady=(5,0))
        tk.Label(body, text="Recent Bookings", bg=BG, fg=NAVY,
                 font=("Segoe UI",14,"bold")).pack(anchor="w", pady=(26,4))
        tree = self.table(body, ("customer","room","check_in","status"),
                          {"customer":"Customer","room":"Room No.","check_in":"Check-in","status":"Status"}, 9)
        for row in recent:
            tree.insert("", "end", values=tuple(row))

    def booking_page(self):
        body = self.page("Room Booking", "Register a guest and reserve an available room.")
        form = tk.LabelFrame(body, text="New Booking", bg=WHITE, fg=NAVY, padx=16, pady=14)
        form.pack(fill="x")
        fields = {}
        labels = [("Guest Name","name"),("Phone Number","phone"),("Email","email"),
                  ("Address","address"),("Check-in (YYYY-MM-DD)","checkin"),
                  ("Check-out (YYYY-MM-DD)","checkout")]
        for i,(label,key) in enumerate(labels):
            r,c = divmod(i,3)
            tk.Label(form,text=label,bg=WHITE,fg=TEXT).grid(row=r*2,column=c,sticky="w",padx=8,pady=(4,0))
            e=ttk.Entry(form,width=28); e.grid(row=r*2+1,column=c,sticky="ew",padx=8,pady=(3,10),ipady=4)
            fields[key]=e
        with connect() as con:
            rooms=con.execute("SELECT id,number,room_type,rate FROM rooms WHERE status='Available' ORDER BY number").fetchall()
        room_values=[f"{r['id']} | {r['number']} | {r['room_type']} | ₹{r['rate']:.0f}" for r in rooms]
        tk.Label(form,text="Available Room",bg=WHITE,fg=TEXT).grid(row=4,column=0,sticky="w",padx=8)
        room_var=tk.StringVar()
        room_box=ttk.Combobox(form,textvariable=room_var,values=room_values,state="readonly",width=35)
        room_box.grid(row=5,column=0,sticky="w",padx=8,pady=5)
        if room_values: room_box.current(0)
        def save():
            name,phone=fields["name"].get().strip(),fields["phone"].get().strip()
            ci,co=fields["checkin"].get().strip(),fields["checkout"].get().strip()
            if not name or not phone or not room_var.get():
                messagebox.showwarning("Required fields","Enter guest name, phone and select a room."); return
            if not phone.isdigit() or len(phone)<10:
                messagebox.showwarning("Invalid phone","Enter a valid phone number."); return
            try:
                start=datetime.strptime(ci,"%Y-%m-%d").date()
                end=datetime.strptime(co,"%Y-%m-%d").date()
                if end<=start: raise ValueError()
            except ValueError:
                messagebox.showwarning("Invalid dates","Use YYYY-MM-DD and ensure check-out is after check-in."); return
            room_id=int(room_var.get().split("|")[0].strip())
            try:
                with connect() as con:
                    overlap=con.execute("""SELECT COUNT(*) n FROM bookings WHERE room_id=?
                        AND status IN ('Booked','Occupied') AND NOT(check_out<=? OR check_in>=?)""",
                        (room_id,ci,co)).fetchone()["n"]
                    if overlap:
                        messagebox.showerror("Room unavailable","This room is already reserved for these dates."); return
                    cur=con.execute("INSERT INTO customers(name,phone,email,address) VALUES(?,?,?,?)",
                        (name,phone,fields["email"].get().strip(),fields["address"].get().strip()))
                    con.execute("INSERT INTO bookings(customer_id,room_id,check_in,check_out) VALUES(?,?,?,?)",
                                (cur.lastrowid,room_id,ci,co))
                    con.execute("UPDATE rooms SET status='Booked' WHERE id=?",(room_id,))
                messagebox.showinfo("Booking confirmed","Guest booking saved successfully.")
                self.booking_page()
            except sqlite3.Error as e: messagebox.showerror("Database error",str(e))
        self.button(form,"CONFIRM BOOKING",save).grid(row=5,column=2,sticky="e",padx=8)
        tk.Label(body,text="Current Bookings",bg=BG,fg=NAVY,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(18,0))
        with connect() as con:
            rows=con.execute("""SELECT b.id,c.name,r.number,b.check_in,b.check_out,b.status
                FROM bookings b JOIN customers c ON c.id=b.customer_id JOIN rooms r ON r.id=b.room_id
                ORDER BY b.id DESC""").fetchall()
        tree=self.table(body,("id","name","number","check_in","check_out","status"),height=7)
        for row in rows: tree.insert("","end",values=tuple(row))

    def customers_page(self):
        body=self.page("Customers","Guest directory and contact information.")
        with connect() as con:
            rows=con.execute("SELECT id,name,phone,email,address FROM customers ORDER BY id DESC").fetchall()
        tree=self.table(body,("id","name","phone","email","address"),height=18)
        for row in rows: tree.insert("","end",values=tuple(row))

    def rooms_page(self):
        body=self.page("Room Management","View room types, tariffs and current status.")
        with connect() as con:
            rows=con.execute("SELECT id,number,room_type,rate,status FROM rooms ORDER BY number").fetchall()
        tree=self.table(body,("id","number","room_type","rate","status"),height=18)
        for row in rows: tree.insert("","end",values=tuple(row))
        bar=tk.Frame(body,bg=BG); bar.pack(fill="x",pady=8)
        tk.Label(bar,text="Room ID",bg=BG).pack(side="left")
        rid=ttk.Entry(bar,width=8); rid.pack(side="left",padx=5)
        status=ttk.Combobox(bar,values=["Available","Booked","Occupied","Maintenance"],state="readonly",width=16)
        status.pack(side="left",padx=5); status.set("Available")
        def update():
            if not rid.get().isdigit(): messagebox.showwarning("Room ID","Enter a valid room ID."); return
            with connect() as con: cur=con.execute("UPDATE rooms SET status=? WHERE id=?",(status.get(),rid.get()))
            if cur.rowcount: self.rooms_page()
            else: messagebox.showerror("Not found","Room ID not found.")
        self.button(bar,"UPDATE STATUS",update).pack(side="left",padx=6)

    def restaurant_page(self):
        body=self.page("Restaurant","Add food orders to an active guest booking.")
        with connect() as con:
            bookings=con.execute("""SELECT b.id,c.name,r.number FROM bookings b
                JOIN customers c ON c.id=b.customer_id JOIN rooms r ON r.id=b.room_id
                WHERE b.status IN ('Booked','Occupied') ORDER BY b.id DESC""").fetchall()
            items=con.execute("SELECT id,name,price FROM menu_items ORDER BY name").fetchall()
        bvals=[f"{b['id']} | Room {b['number']} | {b['name']}" for b in bookings]
        ivals=[f"{i['id']} | {i['name']} | ₹{i['price']:.2f}" for i in items]
        form=tk.LabelFrame(body,text="New Food Order",bg=WHITE,fg=NAVY,padx=16,pady=16); form.pack(fill="x")
        tk.Label(form,text="Guest / Room",bg=WHITE).grid(row=0,column=0,sticky="w")
        bv=ttk.Combobox(form,values=bvals,state="readonly",width=38); bv.grid(row=1,column=0,padx=(0,15),pady=6)
        if bvals: bv.current(0)
        tk.Label(form,text="Menu Item",bg=WHITE).grid(row=0,column=1,sticky="w")
        iv=ttk.Combobox(form,values=ivals,state="readonly",width=34); iv.grid(row=1,column=1,padx=(0,15),pady=6)
        if ivals: iv.current(0)
        tk.Label(form,text="Quantity",bg=WHITE).grid(row=0,column=2,sticky="w")
        qty=ttk.Spinbox(form,from_=1,to=50,width=8); qty.grid(row=1,column=2,pady=6); qty.set(1)
        def add():
            if not bv.get() or not iv.get(): messagebox.showwarning("Select details","Select a booking and menu item."); return
            try: q=int(qty.get())
            except ValueError: messagebox.showwarning("Quantity","Enter a valid quantity."); return
            bid=int(bv.get().split("|")[0].strip()); iid=int(iv.get().split("|")[0].strip())
            item=next(x for x in items if x["id"]==iid); total=item["price"]*q
            with connect() as con:
                con.execute("INSERT INTO food_orders(booking_id,item_id,quantity,line_total) VALUES(?,?,?,?)",(bid,iid,q,total))
            messagebox.showinfo("Order added",f"Food order added. Amount: ₹{total:.2f}")
            self.restaurant_page()
        self.button(form,"ADD TO GUEST BILL",add).grid(row=1,column=3,padx=10)
        tk.Label(body,text="Recent Restaurant Orders",bg=BG,fg=NAVY,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(18,0))
        with connect() as con:
            rows=con.execute("""SELECT o.id,r.number,m.name,o.quantity,o.line_total,o.created_at
                FROM food_orders o JOIN bookings b ON b.id=o.booking_id
                JOIN rooms r ON r.id=b.room_id JOIN menu_items m ON m.id=o.item_id
                ORDER BY o.id DESC LIMIT 50""").fetchall()
        tree=self.table(body,("id","number","name","quantity","line_total","created_at"),height=9)
        for row in rows: tree.insert("","end",values=tuple(row))

    def billing_page(self):
        body=self.page("Billing & Checkout","Generate an itemized bill for a guest booking.")
        with connect() as con:
            bookings=con.execute("""SELECT b.id,c.name,r.number,b.check_in,b.check_out,r.rate,b.status
                FROM bookings b JOIN customers c ON c.id=b.customer_id JOIN rooms r ON r.id=b.room_id
                WHERE b.status IN ('Booked','Occupied') ORDER BY b.id DESC""").fetchall()
            tax=float(con.execute("SELECT value FROM settings WHERE key='tax_rate'").fetchone()[0])
        vals=[f"{b['id']} | Room {b['number']} | {b['name']}" for b in bookings]
        bv=ttk.Combobox(body,values=vals,state="readonly",width=55); bv.pack(anchor="w",pady=(0,14))
        if vals: bv.current(0)
        output=tk.Text(body,height=17,font=("Consolas",10),bg=WHITE,fg=TEXT,relief="flat",padx=14,pady=12)
        output.pack(fill="both",expand=True)
        def generate():
            if not bv.get(): messagebox.showwarning("Select booking","There are no active bookings."); return
            bid=int(bv.get().split("|")[0].strip())
            b=next(x for x in bookings if x["id"]==bid)
            nights=(datetime.strptime(b["check_out"],"%Y-%m-%d").date()-datetime.strptime(b["check_in"],"%Y-%m-%d").date()).days
            room_total=nights*b["rate"]
            with connect() as con:
                food=con.execute("SELECT COALESCE(SUM(line_total),0) total FROM food_orders WHERE booking_id=?",(bid,)).fetchone()["total"]
                items=con.execute("""SELECT m.name,o.quantity,o.line_total FROM food_orders o
                    JOIN menu_items m ON m.id=o.item_id WHERE o.booking_id=?""",(bid,)).fetchall()
            subtotal=room_total+food; tax_amount=subtotal*tax/100; total=subtotal+tax_amount
            output.delete("1.0","end")
            output.insert("end",f"{HOTEL_NAME:^58}\n{'GUEST INVOICE':^58}\n{'-'*58}\n")
            output.insert("end",f"Booking ID : {bid}\nGuest      : {b['name']}\nRoom       : {b['number']}\n")
            output.insert("end",f"Check-in   : {b['check_in']}\nCheck-out  : {b['check_out']}  ({nights} night(s))\n{'-'*58}\n")
            output.insert("end",f"Room charges ({nights} x ₹{b['rate']:.2f})       ₹{room_total:10.2f}\n")
            output.insert("end","Restaurant items:\n")
            for it in items: output.insert("end",f"  {it['name']} x {it['quantity']}                  ₹{it['line_total']:10.2f}\n")
            output.insert("end",f"{'Food subtotal':<40} ₹{food:10.2f}\n")
            output.insert("end",f"{'Subtotal':<40} ₹{subtotal:10.2f}\n")
            output.insert("end",f"Tax ({tax:g}%)                               ₹{tax_amount:10.2f}\n")
            output.insert("end",f"{'-'*58}\n{'TOTAL PAYABLE':<40} ₹{total:10.2f}\n")
            with connect() as con:
                con.execute("""INSERT INTO bills(booking_id,room_total,food_total,tax_rate,tax,total)
                    VALUES(?,?,?,?,?,?) ON CONFLICT(booking_id) DO UPDATE SET
                    room_total=excluded.room_total,food_total=excluded.food_total,
                    tax_rate=excluded.tax_rate,tax=excluded.tax,total=excluded.total""",
                    (bid,room_total,food,tax,tax_amount,total))
        def checkout():
            if not bv.get(): return
            bid=int(bv.get().split("|")[0].strip())
            if not messagebox.askyesno("Confirm checkout","Close this booking and make the room available?"): return
            with connect() as con:
                room=con.execute("SELECT room_id FROM bookings WHERE id=?",(bid,)).fetchone()
                con.execute("UPDATE bookings SET status='Checked Out' WHERE id=?",(bid,))
                if room: con.execute("UPDATE rooms SET status='Available' WHERE id=?",(room["room_id"],))
            messagebox.showinfo("Checkout","Booking closed and room marked available.")
            self.billing_page()
        bar=tk.Frame(body,bg=BG); bar.pack(fill="x",pady=10)
        self.button(bar,"GENERATE BILL",generate).pack(side="left",padx=(0,8))
        self.button(bar,"CHECKOUT GUEST",checkout).pack(side="left")

    def reports_page(self):
        body=self.page("Reports","Booking, occupancy and revenue summary.")
        with connect() as con:
            total=con.execute("SELECT COUNT(*) n FROM rooms").fetchone()["n"]
            occupied=con.execute("SELECT COUNT(*) n FROM rooms WHERE status IN ('Booked','Occupied')").fetchone()["n"]
            revenue=con.execute("SELECT COALESCE(SUM(total),0) n FROM bills").fetchone()["n"]
            bookings=con.execute("SELECT COUNT(*) n FROM bookings").fetchone()["n"]
            rows=con.execute("""SELECT b.id,c.name,r.number,b.check_in,b.check_out,b.status
                FROM bookings b JOIN customers c ON c.id=b.customer_id JOIN rooms r ON r.id=b.room_id
                ORDER BY b.id DESC""").fetchall()
        for label,value in [("Total bookings",bookings),("Room occupancy",f"{occupied}/{total}"),
                            ("Saved bill revenue",f"₹{revenue:,.2f}")]:
            tk.Label(body,text=f"{label}:  {value}",bg=WHITE,fg=NAVY,
                     font=("Segoe UI",13,"bold"),padx=16,pady=12).pack(fill="x",pady=5)
        tree=self.table(body,("id","name","number","check_in","check_out","status"),height=12)
        for row in rows: tree.insert("","end",values=tuple(row))

    def settings_page(self):
        body=self.page("Settings","Configure hotel identity and tax rate.")
        with connect() as con:
            settings={r["key"]:r["value"] for r in con.execute("SELECT * FROM settings").fetchall()}
        form=tk.LabelFrame(body,text="Hotel Configuration",bg=WHITE,fg=NAVY,padx=18,pady=18)
        form.pack(anchor="nw",fill="x")
        tk.Label(form,text="Hotel Name",bg=WHITE).grid(row=0,column=0,sticky="w",pady=7)
        name=ttk.Entry(form,width=42); name.grid(row=0,column=1,padx=12,pady=7); name.insert(0,settings.get("hotel_name",HOTEL_NAME))
        tk.Label(form,text="Tax Rate (%)",bg=WHITE).grid(row=1,column=0,sticky="w",pady=7)
        tax=ttk.Entry(form,width=42); tax.grid(row=1,column=1,padx=12,pady=7); tax.insert(0,settings.get("tax_rate","5"))
        def save():
            try:
                rate=float(tax.get())
                if rate<0 or rate>100: raise ValueError()
            except ValueError: messagebox.showerror("Invalid tax","Enter a tax rate between 0 and 100."); return
            with connect() as con:
                con.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('hotel_name',?)",(name.get().strip() or HOTEL_NAME,))
                con.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('tax_rate',?)",(str(rate),))
            messagebox.showinfo("Saved","Settings updated.")
        self.button(form,"SAVE SETTINGS",save).grid(row=2,column=1,sticky="e",pady=12)
        tk.Label(body,text="Default demo login: admin / admin123. Change this before using the application with real data.",
                 bg=BG,fg=RED,font=("Segoe UI",9)).pack(anchor="w",pady=18)


if __name__ == "__main__":
    init_db()
    app = HotelApp()
    app.mainloop()
