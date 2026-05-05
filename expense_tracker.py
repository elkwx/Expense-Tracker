import json
import os
from datetime import datetime
from tkinter import *
from tkinter import ttk, messagebox
from tkinter import filedialog

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")

        self.expenses = []  # список расходов
        self.load_from_json()  # загрузка данных при запуске

        # Переменные для фильтров
        self.filter_category = StringVar(value="Все")
        self.filter_date_from = StringVar()
        self.filter_date_to = StringVar()

        self.create_widgets()

    def create_widgets(self):
        # Заголовок
        Label(self.root, text="Expense Tracker", font="Arial 28 bold",
              bg="#f0f0f0", fg="#333333").pack(pady=10)

        # === Рамка для ввода ===
        input_frame = LabelFrame(self.root, text="Добавление расхода",
                                  font="Arial 14 bold", bg="#f0f0f0", padx=20, pady=10)
        input_frame.pack(pady=10, padx=20, fill=X)

        # Сумма
        Label(input_frame, text="Сумма (руб):", font="Arial 12", bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=5, sticky=E)
        self.amount_entry = Entry(input_frame, font="Arial 12", width=15, bg="white", relief="solid")
        self.amount_entry.grid(row=0, column=1, padx=10, pady=5)

        # Категория
        Label(input_frame, text="Категория:", font="Arial 12", bg="#f0f0f0").grid(row=0, column=2, padx=10, pady=5, sticky=E)
        self.categories = ["Еда", "Транспорт", "Развлечения", "Жильё", "Здоровье", "Одежда", "Другое"]
        self.category_var = StringVar(value="Еда")
        self.category_menu = ttk.Combobox(input_frame, textvariable=self.category_var,
                                           values=self.categories, font="Arial 12", width=12, state="readonly")
        self.category_menu.grid(row=0, column=3, padx=10, pady=5)

        # Дата
        Label(input_frame, text="Дата (ГГГГ-ММ-ДД):", font="Arial 12", bg="#f0f0f0").grid(row=0, column=4, padx=10, pady=5, sticky=E)
        self.date_entry = Entry(input_frame, font="Arial 12", width=15, bg="white", relief="solid")
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=5, padx=10, pady=5)

        # Кнопка добавить
        Button(input_frame, text="Добавить расход", font="Arial 12 bold",
               command=self.add_expense, bg="#4CAF50", fg="white", padx=20, pady=5).grid(row=0, column=6, padx=20, pady=5)

        # === Рамка для фильтрации ===
        filter_frame = LabelFrame(self.root, text="Фильтрация",
                                   font="Arial 14 bold", bg="#f0f0f0", padx=20, pady=10)
        filter_frame.pack(pady=10, padx=20, fill=X)

        # Фильтр по категории
        Label(filter_frame, text="Категория:", font="Arial 12", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=5)
        filter_cat_values = ["Все"] + self.categories
        self.filter_category_menu = ttk.Combobox(filter_frame, textvariable=self.filter_category,
                                                   values=filter_cat_values, font="Arial 12", width=12, state="readonly")
        self.filter_category_menu.grid(row=0, column=1, padx=5, pady=5)

        # Фильтр по дате (период)
        Label(filter_frame, text="Дата от:", font="Arial 12", bg="#f0f0f0").grid(row=0, column=2, padx=5, pady=5)
        self.filter_from_entry = Entry(filter_frame, font="Arial 12", width=12, bg="white", relief="solid")
        self.filter_from_entry.grid(row=0, column=3, padx=5, pady=5)

        Label(filter_frame, text="Дата до:", font="Arial 12", bg="#f0f0f0").grid(row=0, column=4, padx=5, pady=5)
        self.filter_to_entry = Entry(filter_frame, font="Arial 12", width=12, bg="white", relief="solid")
        self.filter_to_entry.grid(row=0, column=5, padx=5, pady=5)

        # Кнопки фильтрации
        Button(filter_frame, text="Применить фильтр", font="Arial 11",
               command=self.apply_filter, bg="#2196F3", fg="white", padx=10).grid(row=0, column=6, padx=10, pady=5)
        Button(filter_frame, text="Сбросить фильтр", font="Arial 11",
               command=self.reset_filter, bg="#FF9800", fg="white", padx=10).grid(row=0, column=7, padx=5, pady=5)

        # === Сумма за период ===
        total_frame = Frame(self.root, bg="#f0f0f0")
        total_frame.pack(pady=5, padx=20, fill=X)

        Button(total_frame, text="Подсчитать сумму за период", font="Arial 12 bold",
               command=self.calculate_total, bg="#9C27B0", fg="white", padx=15, pady=5).pack(side=LEFT, padx=10)

        self.total_label = Label(total_frame, text="Сумма расходов: 0.00 руб",
                                  font="Arial 14 bold", bg="#f0f0f0", fg="#4CAF50")
        self.total_label.pack(side=LEFT, padx=20)

        # === Таблица расходов ===
        table_frame = LabelFrame(self.root, text="Список расходов",
                                  font="Arial 14 bold", bg="#f0f0f0", padx=10, pady=10)
        table_frame.pack(pady=10, padx=20, fill=BOTH, expand=True)

        # Создаём Treeview для таблицы
        columns = ("ID", "Дата", "Категория", "Сумма")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)

        # Настройка колонок
        self.tree.heading("ID", text="№")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Сумма", text="Сумма (руб)")

        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Дата", width=120, anchor="center")
        self.tree.column("Категория", width=150, anchor="center")
        self.tree.column("Сумма", width=120, anchor="center")

        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Кнопка удаления
        Button(self.root, text="Удалить выбранный расход", font="Arial 12",
               command=self.delete_expense, bg="#f44336", fg="white", padx=15, pady=5).pack(pady=5)

        self.update_table()

    def add_expense(self):
        """Добавление расхода с проверкой ввода"""
        try:
            amount_str = self.amount_entry.get().strip()
            if not amount_str:
                messagebox.showerror("Ошибка", "Введите сумму!")
                return

            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return

            category = self.category_var.get()
            date_str = self.date_entry.get().strip()

            # Проверка формата даты
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД (например, 2026-05-05)")
                return

            # Добавление расхода
            expense = {
                "id": len(self.expenses) + 1,
                "date": date_str,
                "category": category,
                "amount": amount
            }
            self.expenses.append(expense)

            # Очистка полей
            self.amount_entry.delete(0, END)
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

            self.save_to_json()
            self.update_table()
            messagebox.showinfo("Успех", "Расход добавлен!")

        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")

    def delete_expense(self):
        """Удаление выбранного расхода"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите расход для удаления!")
            return

        item = self.tree.item(selected[0])
        expense_id = int(item["values"][0])

        # Удаление расходов с таким же ID
        self.expenses = [e for e in self.expenses if e["id"] != expense_id]

        # Перенумерация ID
        for i, exp in enumerate(self.expenses):
            exp["id"] = i + 1

        self.save_to_json()
        self.update_table()
        messagebox.showinfo("Успех", "Расход удалён!")

    def apply_filter(self):
        """Применение фильтров"""
        self.update_table()

    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_category.set("Все")
        self.filter_from_entry.delete(0, END)
        self.filter_to_entry.delete(0, END)
        self.update_table()

    def get_filtered_expenses(self):
        """Получение отфильтрованного списка расходов"""
        filtered = self.expenses.copy()

        # Фильтр по категории
        category = self.filter_category.get()
        if category != "Все":
            filtered = [e for e in filtered if e["category"] == category]

        # Фильтр по дате от
        date_from = self.filter_from_entry.get().strip()
        if date_from:
            try:
                datetime.strptime(date_from, "%Y-%m-%d")
                filtered = [e for e in filtered if e["date"] >= date_from]
            except ValueError:
                pass

        # Фильтр по дате до
        date_to = self.filter_to_entry.get().strip()
        if date_to:
            try:
                datetime.strptime(date_to, "%Y-%m-%d")
                filtered = [e for e in filtered if e["date"] <= date_to]
            except ValueError:
                pass

        return filtered

    def calculate_total(self):
        """Подсчёт суммы за выбранный период"""
        filtered = self.get_filtered_expenses()
        total = sum(e["amount"] for e in filtered)
        self.total_label.config(text=f"Сумма расходов: {total:.2f} руб")

        if filtered:
            messagebox.showinfo("Подсчёт суммы", f"Сумма расходов за выбранный период:\n{total:.2f} руб")
        else:
            messagebox.showinfo("Подсчёт суммы", "Нет расходов за выбранный период")

    def update_table(self):
        """Обновление таблицы"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение отфильтрованных данных
        filtered = self.get_filtered_expenses()

        # Заполнение таблицы
        for exp in filtered:
            self.tree.insert("", END, values=(exp["id"], exp["date"], exp["category"], f"{exp['amount']:.2f}"))

        # Обновление суммы
        total = sum(e["amount"] for e in filtered)
        self.total_label.config(text=f"Сумма расходов: {total:.2f} руб")

    def save_to_json(self):
        """Сохранение данных в JSON"""
        data = [{"date": e["date"], "category": e["category"], "amount": e["amount"]} for e in self.expenses]
        with open("expenses.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_from_json(self):
        """Загрузка данных из JSON"""
        if os.path.exists("expenses.json"):
            try:
                with open("expenses.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.expenses = []
                for i, item in enumerate(data):
                    self.expenses.append({
                        "id": i + 1,
                        "date": item["date"],
                        "category": item["category"],
                        "amount": item["amount"]
                    })
            except:
                self.expenses = []

if __name__ == "__main__":
    root = Tk()
    app = ExpenseTracker(root)
    root.mainloop()