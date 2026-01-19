
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json
import os

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("StratSpend: Plan. Track. Save.")
        self.root.geometry("1000x600")

        # data for file handling
        self.expenses = []
        self.total_budget = 0.0
        self.category_budgets = {}
        self.json_file = "expenses.json"

        # categories
        self.categories = ["Food", "Transportation", "Shopping", "Electricity Bill", "Water Bill", "Internet Bill","Rent", "Entertainment", "Others"]

        # themes and accent colors
        self.themes = {
            "Light": {"bg": "#f5f5f5", "fg": "black"}
        }
        self.current_theme = "Light" 

        self.colors = {
            "Red": "#d10404", "Orange": "#f38908", "Yellow": "#d9dd02",
            "Green": "#30e20d", "Blue": "#044dd4",
            "Indigo": "#3c2d96", "Violet": "#a910d8"
        }

        self.style = ttk.Style()
        self.style.theme_use("default")

        self.style.configure(
            "Treeview.Heading",
            font=("Georgia", 12, "bold"),
            foreground=self.colors["Violet"]
        )

        self.style.configure(
            "Treeview",
            font=("Helvetica", 10),
            rowheight=25
        )

        self.apply_theme()

        # Settings for theme and accent color
        settings = tk.Frame(root, bg=self.bg)
        settings.pack()

        tk.Label(settings, text="Accent:", bg=self.bg, fg=self.fg).grid(row=0, column=2)
        color_cb = ttk.Combobox(settings, values=list(self.colors.keys()),
                                state="readonly", width=10)
        color_cb.set("Violet")
        color_cb.grid(row=0, column=3)
        color_cb.bind("<<ComboboxSelected>>", self.change_color)

        # title
        self.title = tk.Label(
            root,
            text="StratSpend: Plan. Track. Save.",
            font=("Georgia", 22, "bold"),
            bg=self.bg,
            fg=self.colors["Violet"]  # default accent
        )
        self.title.pack(pady=10)

        # frame for total budget
        budget_frame = tk.Frame(root)
        budget_frame.pack(pady=5)

        tk.Label(budget_frame, text="Total Budget:").grid(row=0, column=0)
        self.budget_var = tk.StringVar()
        tk.Entry(budget_frame, textvariable=self.budget_var, width=12).grid(row=0, column=1)
        tk.Button(budget_frame, text="Set Budget",
                  command=self.set_budget).grid(row=0, column=2, padx=5)

        self.remaining_total_label = tk.Label(
            budget_frame, text="Remaining Total Budget: 0.00",
            font=("Helvetica", 12, "bold")
        )
        self.remaining_total_label.grid(row=0, column=3, padx=10)

        # frame for category budget
        cat_budget_frame = tk.Frame(root)
        cat_budget_frame.pack(pady=5)

        tk.Label(cat_budget_frame, text="Category:").grid(row=0, column=0)
        self.cat_budget_var = tk.StringVar()
        ttk.Combobox(cat_budget_frame, values=self.categories,
                     textvariable=self.cat_budget_var,
                     state="readonly", width=12).grid(row=0, column=1)

        tk.Label(cat_budget_frame, text="Budget:").grid(row=0, column=2)
        self.cat_budget_amount = tk.StringVar()
        tk.Entry(cat_budget_frame, textvariable=self.cat_budget_amount,
                 width=10).grid(row=0, column=3)

        tk.Button(cat_budget_frame, text="Set Category Budget",
                  command=self.set_category_budget).grid(row=0, column=4, padx=5)

        # form to add expenses
        form = tk.Frame(root)
        form.pack(pady=10)

        self.date_var = tk.StringVar()
        self.item_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.amount_var = tk.StringVar()

        tk.Label(form, text="Date (yyyy-mm-dd)").grid(row=0, column=0)
        tk.Entry(form, textvariable=self.date_var, width=12).grid(row=0, column=1)

        tk.Label(form, text="Item / Description").grid(row=0, column=2)
        tk.Entry(form, textvariable=self.item_var, width=18).grid(row=0, column=3)

        tk.Label(form, text="Category").grid(row=0, column=4)
        ttk.Combobox(form, values=self.categories,
                     textvariable=self.category_var,
                     state="readonly", width=12).grid(row=0, column=5)

        tk.Label(form, text="Amount").grid(row=0, column=6)
        tk.Entry(form, textvariable=self.amount_var,
                 width=10).grid(row=0, column=7)

        tk.Button(form, text="Add Expense",
                  command=self.add_expense).grid(row=0, column=8, padx=10)

        # Table to display expenses
        columns = ("Date", "Item", "Category", "Amount")
        self.tree = ttk.Treeview(root, columns=columns,
                                 show="headings", height=10)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=200)

        self.tree.pack()

        # GUI Buttons for Save, Load, and Delete
        btns = tk.Frame(root)
        btns.pack(pady=10)

        tk.Button(btns, text="Delete Selected Expense",
                  command=self.delete_expense).grid(row=0, column=0, padx=5)
        tk.Button(btns, text="Save",
                  command=self.save_json).grid(row=0, column=1, padx=5)
        tk.Button(btns, text="Load",
                  command=self.load_json).grid(row=0, column=2, padx=5)

        # remaining budget display
        self.category_remaining_label = tk.Label(
            root, text="", font=("Helvetica", 10)
        )
        self.category_remaining_label.pack()

    # logic functions
    def apply_theme(self):
        self.bg = self.themes[self.current_theme]["bg"]
        self.fg = self.themes[self.current_theme]["fg"]
        self.root.config(bg=self.bg)

    def change_theme(self, e):
        self.current_theme = e.widget.get()
        self.root.destroy()
        root = tk.Tk()
        ExpenseTrackerApp(root)
        root.mainloop()

    def change_color(self, e):
        color = self.colors[e.widget.get()]

        # Change title color
        self.title.config(fg=color)

        # Change Treeview header color
        self.style.configure(
            "Treeview.Heading",
            foreground=color
        )

    def set_budget(self):
        try:
            self.total_budget = float(self.budget_var.get())
            self.update_remaining()
        except ValueError:
            messagebox.showerror("Error", "Invalid budget")

    def set_category_budget(self):
        try:
            cat = self.cat_budget_var.get()
            amount = float(self.cat_budget_amount.get())
            self.category_budgets[cat] = amount
            self.update_remaining()
        except ValueError:
            messagebox.showerror("Error", "Invalid category budget")

    def add_expense(self):
        try:
            datetime.strptime(self.date_var.get(), "%Y-%m-%d")
            amount = float(self.amount_var.get())

            expense = {
                "date": self.date_var.get(),
                "item": self.item_var.get(),
                "category": self.category_var.get(),
                "amount": amount
            }

            self.expenses.append(expense)

            self.tree.insert("", tk.END,
                             values=(expense["date"],
                                     expense["item"],
                                     expense["category"],
                                     f"{amount:.2f}"))

            self.item_var.set("")
            self.amount_var.set("")

            self.update_remaining()

        except:
            messagebox.showerror("Error", "Invalid input")

    def delete_expense(self):
        for item in self.tree.selection():
            vals = self.tree.item(item)["values"]
            self.expenses = [e for e in self.expenses
                             if not (e["date"] == vals[0] and
                                     e["item"] == vals[1] and
                                     e["category"] == vals[2])]
            self.tree.delete(item)
        self.update_remaining()

    def update_remaining(self):
        total_spent = sum(e["amount"] for e in self.expenses)
        remaining_total = self.total_budget - total_spent

        self.remaining_total_label.config(
            text=f"Remaining Total: {remaining_total:.2f}"
        )

        if remaining_total < 0:
            messagebox.showwarning("Budget Exceeded",
                                   "You have exceeded your TOTAL budget! Use your remaining budget wisely.")

        text = "Category Remaining:\n"
        for cat, budget in self.category_budgets.items():
            spent = sum(e["amount"] for e in self.expenses if e["category"] == cat)
            remaining = budget - spent
            text += f"{cat}: {remaining:.2f}\n"

            if remaining < 0:
                messagebox.showwarning(
                    "Category Budget Exceeded",
                    f"You exceeded the {cat} budget!"
                )

        self.category_remaining_label.config(text=text)

    # Save and Load File using JSON
    def save_json(self):
        with open(self.json_file, "w") as f:
            json.dump({
                "total_budget": self.total_budget,
                "category_budgets": self.category_budgets,
                "expenses": self.expenses
            }, f, indent=4)
        messagebox.showinfo("Saved", "Data saved to JSON")

    def load_json(self):
        try:
            with open(self.json_file, "r") as f:
                data = json.load(f)

            self.total_budget = data["total_budget"]
            self.category_budgets = data["category_budgets"]
            self.expenses = data["expenses"]

            self.budget_var.set(self.total_budget)
            self.tree.delete(*self.tree.get_children())

            for e in self.expenses:
                self.tree.insert("", tk.END,
                                 values=(e["date"], e["item"],
                                         e["category"], f"{e['amount']:.2f}"))

            self.update_remaining()
        except:
            messagebox.showerror("Error", "No saved data found")

if __name__ == "__main__":
    root = tk.Tk()
    ExpenseTrackerApp(root)
    root.mainloop()