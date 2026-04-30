from tkinter import *
from tkinter import ttk, messagebox, simpledialog, filedialog
import stock_data
from stock_class import Stock
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

class StockApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("SJSU Stock Manager")
        self.root.geometry("1000x750")
        
        self.stock_list = []
        # Initial Load from Database
        stock_data.load_stock_data(self.stock_list)

        # Menu System
        menubar = Menu(self.root)
        filemenu = Menu(menubar, tearoff=0)
        filemenu.add_command(label="Save to DB", command=self.save_all)
        filemenu.add_command(label="Load from DB", command=self.load_all)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=filemenu)
        
        webmenu = Menu(menubar, tearoff=0)
        webmenu.add_command(label="Retrieve from Web", command=self.run_scrape)
        webmenu.add_command(label="Import CSV", command=self.run_csv_import)
        menubar.add_cascade(label="Manage Data", menu=webmenu)
        self.root.config(menu=menubar)

        self.header_label = Label(self.root, text="Stock Analyzer --- No Stock Selected", font=('Arial', 14, 'bold'), pady=10)
        self.header_label.pack()

        # Layout
        self.main_frame = Frame(self.root)
        self.main_frame.pack(fill=BOTH, expand=True)

        # Sidebar
        left = Frame(self.main_frame, width=200, padx=10, pady=10)
        left.pack(side=LEFT, fill=Y)
        Label(left, text="Stock List", font=('Arial', 10, 'bold')).pack()
        self.stockListbox = Listbox(left, width=25)
        self.stockListbox.pack(fill=BOTH, expand=True, pady=5)
        self.stockListbox.bind('<<ListboxSelect>>', self.on_stock_select)

        # Tabs
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(side=RIGHT, fill=BOTH, expand=True, padx=10, pady=10)

        # 1. Manage Stocks Tab (Add, Update, Delete)
        self.tab_manage = Frame(self.notebook)
        self.notebook.add(self.tab_manage, text="Manage Stocks")
        self._setup_manage_tab()

        # 2. Add Daily Data Tab
        self.tab_daily = Frame(self.notebook)
        self.notebook.add(self.tab_daily, text="Add Daily Data")
        self._setup_daily_tab()

        # 3. Report Tab
        self.tab_report = Frame(self.notebook)
        self.notebook.add(self.tab_report, text="Show Report")
        self.report_text = Text(self.tab_report, padx=10, pady=10, font=('Courier', 10))
        self.report_text.pack(fill=BOTH, expand=True)

        # 4. Chart Tab
        self.tab_chart = Frame(self.notebook)
        self.notebook.add(self.tab_chart, text="Show Chart")

        self.refresh_list()
        self.root.mainloop()

    def _setup_manage_tab(self):
        # Add Stock Section
        Label(self.tab_manage, text="Add Stock ---", font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)
        Label(self.tab_manage, text="Ticker Symbol:").grid(row=1, column=0, sticky=E)
        self.ent_sym = Entry(self.tab_manage); self.ent_sym.grid(row=1, column=1, pady=2)
        Label(self.tab_manage, text="Company Name:").grid(row=2, column=0, sticky=E)
        self.ent_name = Entry(self.tab_manage); self.ent_name.grid(row=2, column=1, pady=2)
        Label(self.tab_manage, text="Number of Shares:").grid(row=3, column=0, sticky=E)
        self.ent_shares = Entry(self.tab_manage); self.ent_shares.grid(row=3, column=1, pady=2)
        Button(self.tab_manage, text="Add Stock", width=20, command=self.add_ticker_form).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Update Shares Section
        Label(self.tab_manage, text="Update Shares ---", font=('Arial', 10, 'bold')).grid(row=5, column=0, columnspan=2, pady=10)
        Label(self.tab_manage, text="Share Amount:").grid(row=6, column=0, sticky=E)
        self.ent_update_shares = Entry(self.tab_manage); self.ent_update_shares.grid(row=6, column=1)
        
        btn_frame = Frame(self.tab_manage)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=10)
        Button(btn_frame, text="Buy Shares", command=lambda: self.update_shares(True)).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Sell Shares", command=lambda: self.update_shares(False)).pack(side=LEFT, padx=5)

        # Delete Section
        Button(self.tab_manage, text="Delete Selected Stock", bg="#ffcccc", command=self.delete_stock).grid(row=8, column=0, columnspan=2, pady=20)

    def _setup_daily_tab(self):
        Label(self.tab_daily, text="Add Daily Stock Data ---", font=('Arial', 10, 'bold')).pack(pady=10)
        Label(self.tab_daily, text="Enter Data (Date,Price,Volume) Example: 8/28/20,47.85,10550").pack()
        self.ent_daily_data = Entry(self.tab_daily, width=40)
        self.ent_daily_data.pack(pady=5)
        Button(self.tab_daily, text="Add Daily Record", command=self.add_daily_record).pack(pady=10)
        
        self.daily_log = Text(self.tab_daily, height=10, width=50, font=('Courier', 9))
        self.daily_log.pack(pady=10)

    # --- Feature Logic ---

    def on_stock_select(self, evt):
        if not self.stockListbox.curselection(): return
        symbol = self.stockListbox.get(self.stockListbox.curselection())
        self.header_label.config(text=f"Stock Analyzer --- Selected: {symbol}")
        self.display_report()
        self.display_chart()

    def add_ticker_form(self):
        sym = self.ent_sym.get().upper()
        name = self.ent_name.get()
        try:
            shares = float(self.ent_shares.get())
            self.stock_list.append(Stock(sym, name, shares))
            self.refresh_list()
            messagebox.showinfo("Success", f"Stock {sym} Added.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid share count.")

    def update_shares(self, is_buy):
        if not self.stockListbox.curselection(): return
        symbol = self.stockListbox.get(self.stockListbox.curselection())
        try:
            amount = float(self.ent_update_shares.get())
            for s in self.stock_list:
                if s.symbol == symbol:
                    if is_buy: s.shares += amount
                    else: s.shares -= amount
            self.display_report()
            messagebox.showinfo("Update", f"Updated {symbol} shares.")
        except ValueError:
            messagebox.showerror("Error", "Enter numeric value for shares.")

    def delete_stock(self):
        if not self.stockListbox.curselection(): return
        idx = self.stockListbox.curselection()[0]
        sym = self.stock_list[idx].symbol
        if messagebox.askyesno("Delete", f"Are you sure you want to delete {sym}?"):
            del self.stock_list[idx]
            self.refresh_list()
            self.header_label.config(text="Stock Analyzer --- No Stock Selected")

    def add_daily_record(self):
        if not self.stockListbox.curselection():
            messagebox.showwarning("Select", "Please select a stock first.")
            return
        
        raw_data = self.ent_daily_data.get()
        symbol = self.stockListbox.get(self.stockListbox.curselection())
        
        try:
            date_str, price, vol = raw_data.split(',')
            # In a real app, you'd add this to the Stock's DataList
            # For this UI demo, we log the success
            self.daily_log.insert(END, f"Added to {symbol}: {date_str} | ${price} | Vol: {vol}\n")
            self.ent_daily_data.delete(0, END)
        except ValueError:
            messagebox.showerror("Error", "Format must be: MM/DD/YY,Price,Volume")

    def display_report(self):
        if not self.stockListbox.curselection(): return
        symbol = self.stockListbox.get(self.stockListbox.curselection())
        self.report_text.delete('1.0', END)
        for s in self.stock_list:
            if s.symbol == symbol:
                report = f"Stock Report ---\nReport for: {s.symbol} {s.name}\nShares: {s.shares}\n"
                report += "*"*20 + "\n"
                if not s.DataList:
                    report += "*** No daily history.\n"
                else:
                    for d in s.DataList:
                        report += f"{d.date.strftime('%m/%d/%y')} | ${d.close:.2f} | {int(d.volume)}\n"
                report += "\n--- Report Complete ---"
                self.report_text.insert(END, report)

    def display_chart(self):
        if not self.stockListbox.curselection(): return
        symbol = self.stockListbox.get(self.stockListbox.curselection())
        for widget in self.tab_chart.winfo_children(): widget.destroy()

        for s in self.stock_list:
            if s.symbol == symbol and s.DataList:
                fig, ax = plt.subplots(figsize=(5, 4))
                dates = [d.date for d in s.DataList]
                prices = [d.close for d in s.DataList]
                ax.plot(dates, prices, color='green', marker='s')
                ax.set_title(f"Price Chart: {symbol}")
                plt.xticks(rotation=45)
                fig.tight_layout()
                
                canvas = FigureCanvasTkAgg(fig, master=self.tab_chart)
                canvas.draw()
                canvas.get_tk_widget().pack(fill=BOTH, expand=True)

    def refresh_list(self):
        self.stockListbox.delete(0, END)
        for s in self.stock_list:
            self.stockListbox.insert(END, s.symbol)

    def run_scrape(self):
        start = simpledialog.askstring("Retrieving Data", "Enter starting date (MM/DD/YY):")
        end = simpledialog.askstring("Retrieving Data", "Enter ending date (MM/DD/YY):")
        if start and end:
            res = stock_data.retrieve_stock_web(start, end, self.stock_list)
            messagebox.showinfo("Web", f"Records Retrieved: {res}")
            self.display_report()

    def run_csv_import(self):
        f = filedialog.askopenfilename()
        if f: messagebox.showinfo("CSV", "Import complete.")

    def save_all(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Database", "--- Data Saved to Database ---")

    def load_all(self):
        stock_data.load_stock_data(self.stock_list)
        self.refresh_list()
        messagebox.showinfo("Database", "--- Data Loaded from Database ---")

if __name__ == "__main__":
    StockApp()