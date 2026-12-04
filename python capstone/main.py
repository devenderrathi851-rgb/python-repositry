"""
Integrated Python-Based Productivity Management System
BTech 1st Semester Capstone Project
Run: python main.py
"""

import csv
import os
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox

CSV_FILE = "tasks.csv"
FIELDS = ["task_id", "title", "category", "priority", "deadline", "status", "created_date"]

CATEGORIES = ["Study", "Personal", "Work", "Project", "Health", "Other"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]


def ensure_data_file():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()


def load_tasks():
    ensure_data_file()
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_tasks(tasks):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(tasks)


def next_task_id(tasks):
    ids = []
    for task in tasks:
        try:
            ids.append(int(task["task_id"]))
        except (ValueError, KeyError):
            pass
    return str(max(ids, default=0) + 1)


def valid_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


class ProductivityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Productivity Management System")
        self.root.geometry("1050x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f4f6fb")
        self.tasks = load_tasks()
        self.selected_id = None

        self.setup_style()
        self.build_ui()
        self.refresh_table()
        self.update_dashboard()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TLabel", font=("Segoe UI", 10))

    def build_ui(self):
        header = tk.Frame(self.root, bg="#263b70", height=76)
        header.pack(fill="x")
        tk.Label(header, text="PRODUCTIVITY MANAGEMENT SYSTEM",
                 font=("Segoe UI", 18, "bold"), fg="white", bg="#263b70").pack(anchor="w", padx=22, pady=(14, 0))
        tk.Label(header, text="Plan • Track • Analyze • Improve",
                 font=("Segoe UI", 10), fg="#dce6ff", bg="#263b70").pack(anchor="w", padx=24)

        dashboard = tk.Frame(self.root, bg="#f4f6fb")
        dashboard.pack(fill="x", padx=18, pady=12)
        self.stat_labels = {}
        for key, label in [("total", "TOTAL TASKS"), ("done", "COMPLETED"),
                            ("pending", "PENDING"), ("rate", "COMPLETION RATE")]:
            card = tk.Frame(dashboard, bg="white", bd=1, relief="solid")
            card.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(card, text=label, bg="white", fg="#667085",
                     font=("Segoe UI", 9, "bold")).pack(pady=(10, 2))
            value = tk.Label(card, text="0", bg="white", fg="#263b70",
                             font=("Segoe UI", 20, "bold"))
            value.pack(pady=(0, 10))
            self.stat_labels[key] = value

        body = tk.Frame(self.root, bg="#f4f6fb")
        body.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        form = tk.LabelFrame(body, text="Task Details", bg="white", padx=12, pady=10,
                             font=("Segoe UI", 10, "bold"))
        form.pack(side="left", fill="y", padx=(0, 12))
        self.title_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Study")
        self.priority_var = tk.StringVar(value="Medium")
        self.deadline_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.status_var = tk.StringVar(value="Pending")

        self.add_field(form, "Task name", ttk.Entry(form, textvariable=self.title_var, width=27))
        self.add_field(form, "Category", ttk.Combobox(form, textvariable=self.category_var,
                      values=CATEGORIES, state="readonly", width=24))
        self.add_field(form, "Priority", ttk.Combobox(form, textvariable=self.priority_var,
                      values=PRIORITIES, state="readonly", width=24))
        self.add_field(form, "Deadline (YYYY-MM-DD)", ttk.Entry(form, textvariable=self.deadline_var, width=27))
        self.add_field(form, "Status", ttk.Combobox(form, textvariable=self.status_var,
                      values=STATUSES, state="readonly", width=24))

        ttk.Button(form, text="Add Task", command=self.add_task).pack(fill="x", pady=(8, 3))
        ttk.Button(form, text="Update Selected", command=self.update_task).pack(fill="x", pady=3)
        ttk.Button(form, text="Mark Completed", command=self.mark_completed).pack(fill="x", pady=3)
        ttk.Button(form, text="Delete Selected", command=self.delete_task).pack(fill="x", pady=3)
        ttk.Button(form, text="Clear Form", command=self.clear_form).pack(fill="x", pady=3)

        right = tk.Frame(body, bg="#f4f6fb")
        right.pack(side="left", fill="both", expand=True)

        search_bar = tk.Frame(right, bg="#f4f6fb")
        search_bar.pack(fill="x", pady=(0, 7))
        self.search_var = tk.StringVar()
        ttk.Entry(search_bar, textvariable=self.search_var).pack(side="left", fill="x", expand=True)
        ttk.Button(search_bar, text="Search", command=self.search_tasks).pack(side="left", padx=5)
        ttk.Button(search_bar, text="Show All", command=self.refresh_table).pack(side="left")

        columns = ("ID", "Task", "Category", "Priority", "Deadline", "Status")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", selectmode="browse")
        widths = [50, 230, 95, 75, 100, 105]
        for col, width in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        self.tree.column("Task", anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        bottom = tk.Frame(self.root, bg="#f4f6fb")
        bottom.pack(fill="x", padx=18, pady=(0, 14))
        ttk.Button(bottom, text="Productivity Analysis & Charts", command=self.show_analysis).pack(side="left")
        ttk.Button(bottom, text="Export Task Report", command=self.export_report).pack(side="left", padx=8)
        tk.Label(bottom, text="Data is stored locally in tasks.csv", bg="#f4f6fb",
                 fg="#667085").pack(side="right")

    def add_field(self, parent, label, widget):
        tk.Label(parent, text=label, bg="white", fg="#344054",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 2))
        widget.pack(fill="x")

    def add_task(self):
        title = self.title_var.get().strip()
        deadline = self.deadline_var.get().strip()
        if not title:
            messagebox.showerror("Validation Error", "Task name cannot be empty.")
            return
        if not valid_date(deadline):
            messagebox.showerror("Validation Error", "Use a valid date in YYYY-MM-DD format.")
            return
        if self.priority_var.get() not in PRIORITIES or self.category_var.get() not in CATEGORIES:
            messagebox.showerror("Validation Error", "Please select a valid category and priority.")
            return

        task = {"task_id": next_task_id(self.tasks), "title": title,
                "category": self.category_var.get(), "priority": self.priority_var.get(),
                "deadline": deadline, "status": self.status_var.get(),
                "created_date": date.today().isoformat()}
        self.tasks.append(task)
        save_tasks(self.tasks)
        self.refresh_table()
        self.update_dashboard()
        self.clear_form()
        messagebox.showinfo("Success", "Task added and saved.")

    def update_task(self):
        if not self.selected_id:
            messagebox.showwarning("Select Task", "Select a task from the list first.")
            return
        title = self.title_var.get().strip()
        deadline = self.deadline_var.get().strip()
        if not title or not valid_date(deadline):
            messagebox.showerror("Validation Error", "Enter a task name and valid YYYY-MM-DD date.")
            return
        for task in self.tasks:
            if task["task_id"] == self.selected_id:
                task.update(title=title, category=self.category_var.get(),
                            priority=self.priority_var.get(), deadline=deadline,
                            status=self.status_var.get())
                break
        save_tasks(self.tasks)
        self.refresh_table()
        self.update_dashboard()
        self.clear_form()
        messagebox.showinfo("Updated", "Task updated successfully.")

    def mark_completed(self):
        if not self.selected_id:
            messagebox.showwarning("Select Task", "Select a task first.")
            return
        for task in self.tasks:
            if task["task_id"] == self.selected_id:
                task["status"] = "Completed"
                break
        save_tasks(self.tasks)
        self.refresh_table()
        self.update_dashboard()
        self.clear_form()

    def delete_task(self):
        if not self.selected_id:
            messagebox.showwarning("Select Task", "Select a task first.")
            return
        if not messagebox.askyesno("Confirm Delete", "Delete the selected task?"):
            return
        self.tasks = [t for t in self.tasks if t["task_id"] != self.selected_id]
        save_tasks(self.tasks)
        self.refresh_table()
        self.update_dashboard()
        self.clear_form()

    def clear_form(self):
        self.selected_id = None
        self.title_var.set("")
        self.category_var.set("Study")
        self.priority_var.set("Medium")
        self.deadline_var.set(date.today().isoformat())
        self.status_var.set("Pending")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def refresh_table(self, rows=None):
        rows = self.tasks if rows is None else rows
        for item in self.tree.get_children():
            self.tree.delete(item)
        for t in rows:
            self.tree.insert("", "end", values=(t["task_id"], t["title"], t["category"],
                t["priority"], t["deadline"], t["status"]))

    def search_tasks(self):
        query = self.search_var.get().strip().lower()
        if not query:
            self.refresh_table()
            return
        filtered = [t for t in self.tasks if query in t["title"].lower()
                   or query in t["category"].lower() or query in t["status"].lower()]
        self.refresh_table(filtered)

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        self.selected_id = str(values[0])
        task = next((t for t in self.tasks if t["task_id"] == self.selected_id), None)
        if task:
            self.title_var.set(task["title"])
            self.category_var.set(task["category"])
            self.priority_var.set(task["priority"])
            self.deadline_var.set(task["deadline"])
            self.status_var.set(task["status"])

    def update_dashboard(self):
        total = len(self.tasks)
        done = sum(t["status"] == "Completed" for t in self.tasks)
        pending = sum(t["status"] == "Pending" for t in self.tasks)
        rate = (done / total * 100) if total else 0
        self.stat_labels["total"].config(text=str(total))
        self.stat_labels["done"].config(text=str(done))
        self.stat_labels["pending"].config(text=str(pending))
        self.stat_labels["rate"].config(text=f"{rate:.0f}%")

    def show_analysis(self):
        try:
            import pandas as pd
            import matplotlib.pyplot as plt
        except ImportError:
            messagebox.showerror("Missing Library", "Install required libraries: pip install pandas matplotlib")
            return
        if not self.tasks:
            messagebox.showinfo("No Data", "Add tasks before generating analysis.")
            return
        df = pd.DataFrame(self.tasks)
        completed = int((df["status"] == "Completed").sum())
        pending = int((df["status"] == "Pending").sum())
        progress = int((df["status"] == "In Progress").sum())
        total = len(df)
        rate = completed / total * 100 if total else 0
        cat = df[df["status"] == "Completed"].groupby("category").size().sort_values(ascending=False)
        message = (f"Total tasks: {total}\nCompleted: {completed}\nPending: {pending}\n"
                   f"In Progress: {progress}\nCompletion rate: {rate:.1f}%\n"
                   f"Most completed category: {cat.index[0] if len(cat) else 'N/A'}")
        messagebox.showinfo("Productivity Summary", message)

        os.makedirs("charts", exist_ok=True)
        fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
        statuses = df["status"].value_counts()
        axes[0].pie(statuses.values, labels=statuses.index, autopct="%1.1f%%", startangle=90)
        axes[0].set_title("Task Status Distribution")
        if len(cat):
            cat.plot(kind="bar", ax=axes[1])
            axes[1].set_title("Completed Tasks by Category")
            axes[1].set_xlabel("Category")
            axes[1].set_ylabel("Tasks")
            axes[1].tick_params(axis="x", rotation=30)
        else:
            axes[1].text(0.5, 0.5, "No completed tasks yet", ha="center", va="center")
            axes[1].set_axis_off()
        plt.tight_layout()
        fig.savefig("charts/productivity_charts.png", dpi=150, bbox_inches="tight")
        plt.show()

    def export_report(self):
        try:
            import pandas as pd
        except ImportError:
            messagebox.showerror("Missing Library", "Install Pandas: pip install pandas")
            return
        if not self.tasks:
            messagebox.showinfo("No Data", "No tasks to export.")
            return
        df = pd.DataFrame(self.tasks)
        os.makedirs("reports", exist_ok=True)
        output = "reports/task_summary.csv"
        df.to_csv(output, index=False)
        messagebox.showinfo("Export Complete", f"Report saved to {output}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ProductivityApp(root)
    root.mainloop()
