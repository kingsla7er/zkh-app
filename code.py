import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import os

DB_NAME = "zkh.db"
SCHEMA_FILE = "ss.sql"

# ================= БАЗОВЫЕ ФУНКЦИИ БД =================
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def create_database():
    if not os.path.exists(SCHEMA_FILE):
        messagebox.showwarning("Внимание", f"Файл схемы '{SCHEMA_FILE}' не найден в папке со скриптом.")
        return False
    try:
        conn = get_connection()
        with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        messagebox.showerror("Ошибка БД", str(e))
        return False

# ================= GUI ПРИЛОЖЕНИЕ =================
class ZHKHApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ЖКХ - Управление базой данных")
        self.root.geometry("1050x650")
        self.current_table = "Apartments"
        self._setup_ui()

    def _setup_ui(self):
        # Панель управления
        ctrl = tk.Frame(self.root, padx=10, pady=10)
        ctrl.pack(fill=tk.X)

        tk.Button(ctrl, text="1. Создать/Обновить БД", command=self.create_db).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="2. Показать таблицу", command=self.load_table).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="3. Добавить запись", command=self.open_add_dialog).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="4. Удалить запись", command=self.open_delete_dialog).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="5. Фильтры", command=self.open_filter_dialog).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="6. Сортировка", command=self.open_sort_dialog).pack(side=tk.LEFT, padx=4)

        # Выбор таблицы
        sel = tk.Frame(self.root, padx=10, pady=5)
        sel.pack(fill=tk.X)
        tk.Label(sel, text="Таблица:").pack(side=tk.LEFT)
        self.table_var = tk.StringVar(value=self.current_table)
        self.table_cb = ttk.Combobox(sel, textvariable=self.table_var, 
                                     values=["Apartments", "Tenants", "Services", "Payments"], 
                                     state="readonly", width=18)
        self.table_cb.pack(side=tk.LEFT, padx=8)
        self.table_cb.bind("<<ComboboxSelected>>", lambda e: self.load_table())

        # Таблица данных
        self.tree = ttk.Treeview(self.root, show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        vsb = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)

        # Строка состояния
        self.status_var = tk.StringVar(value="Готово к работе")
        tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W).pack(fill=tk.X, side=tk.BOTTOM)

    def create_db(self):
        if create_database():
            messagebox.showinfo("Успех", "База данных создана/обновлена")
            self.load_table()

    def load_table(self):
        table = self.table_var.get()
        self.current_table = table
        self.execute_query(f"SELECT * FROM {table} LIMIT 100", title=f"Таблица: {table}")
        
    def execute_query(self, query, params=None, title="Результат"):
        self.tree.delete(*self.tree.get_children())
        try:
            conn = get_connection()
            cursor = conn.execute(query, params or ())
            cols = [desc[0] for desc in cursor.description]
            self.tree["columns"] = cols
            for col in cols:
                self.tree.heading(col, text=col)
                self.tree.column(col, width=150, minwidth=100, anchor=tk.W)
            
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", tk.END, values=tuple(row))
            conn.close()
            self.status_var.set(f"{title} | Найдено записей: {len(rows)}")
            if not rows:
                self.status_var.set(f"{title} | Нет данных")
        except Exception as e:
            messagebox.showerror("Ошибка выполнения", str(e))
            self.status_var.set("Ошибка запроса")

    # ================= ДИАЛОГИ =================
    
    def open_add_dialog(self):
        table = self.table_var.get()
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Добавить в {table}")
        dlg.geometry("350x300")
        dlg.transient(self.root)

        # Словарь с русскими названиями полей
        field_labels = {
            "Apartments": {
                "apartment_number": "Номер квартиры",
                "street": "Улица",
                "house": "Дом",
                "flat": "Квартира",
                "residents_count": "Количество жильцов",
                "area": "Площадь"
            },
            "Tenants": {
                "account_number": "Лицевой счет",
                "full_name": "ФИО",
                "phone": "Телефон",
                "apartment_number": "Номер квартиры"
            },
            "Services": {
                "service_code": "Код услуги",
                "service_type": "Тип услуги",
                "unit": "Ед. измерения",
                "tariff": "Тариф"
            },
            "Payments": {
                "payment_number": "Номер оплаты",
                "service_code": "Код услуги",
                "account_number": "Лицевой счет",
                "consumed_units": "Потреблено",
                "due_date": "Дата оплаты (ГГГГ-ММ-ДД)",
                "paid_timely": "Своевременно (1/0)",
                "payment_date": "Дата фактической оплаты"
            }
        }

        fields = {
            "Apartments": [("apartment_number", int), ("street", str), ("house", str), 
                        ("flat", int), ("residents_count", int), ("area", float)],
            "Tenants": [("account_number", int), ("full_name", str), ("phone", str), ("apartment_number", int)],
            "Services": [("service_code", int), ("service_type", str), ("unit", str), ("tariff", float)],
            "Payments": [("payment_number", int), ("service_code", int), ("account_number", int),
                        ("consumed_units", float), ("due_date", str), ("paid_timely", int), ("payment_date", str)]
        }

        entries = {}
        labels = field_labels.get(table, {})
        
        for i, (name, dtype) in enumerate(fields[table]):
            # Используем русское название, если есть, иначе английское
            label_text = labels.get(name, name)
            tk.Label(dlg, text=label_text).grid(row=i, column=0, padx=10, pady=5, sticky="e")
            ent = tk.Entry(dlg)
            ent.grid(row=i, column=1, padx=10, pady=5)
            entries[name] = (ent, dtype)

        def save():
            vals = []
            for name, (ent, dtype) in entries.items():
                try:
                    val = dtype(ent.get()) if ent.get() else None
                    vals.append(val)
                except ValueError:
                    messagebox.showerror("Ошибка ввода", f"Неверный формат в поле: {name}")
                    return

            placeholders = ", ".join(["?"] * len(vals))
            query = f"INSERT INTO {table} VALUES ({placeholders})"
            try:
                conn = get_connection()
                conn.execute(query, vals)
                conn.commit()
                conn.close()
                messagebox.showinfo("Успех", "Запись добавлена")
                dlg.destroy()
                self.load_table()
            except Exception as e:
                messagebox.showerror("Ошибка БД", str(e))

        tk.Button(dlg, text="Сохранить", command=save).grid(row=len(fields[table]), column=0, columnspan=2, pady=15)
    def open_delete_dialog(self):
        table = self.table_var.get()
        pk = simpledialog.askinteger("Удаление", f"Введите ID для удаления из {table}:")
        if pk is None: return

        pk_map = {"Apartments": "apartment_number", "Tenants": "account_number", 
                  "Services": "service_code", "Payments": "payment_number"}
        col = pk_map[table]

        if messagebox.askyesno("Подтверждение", f"Удалить запись {pk} из {table}? (Каскадно удалит связанные данные)"):
            try:
                conn = get_connection()
                conn.execute(f"DELETE FROM {table} WHERE {col}=?", (pk,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Успех", "Запись каскадно удалена")
                self.load_table()
            except Exception as e:
                messagebox.showerror("Ошибка удаления", str(e))

    def open_filter_dialog(self):
        filters = {
            "1": ("SELECT t.full_name, p.due_date, p.payment_date FROM Payments p JOIN Tenants t ON p.account_number = t.account_number WHERE p.paid_timely = 0", "Неплательщики"),
            "2": ("SELECT * FROM Apartments WHERE area > 50", "Квартиры > 50м²"),
            "3": ("SELECT s.service_type, t.full_name, p.consumed_units, p.due_date FROM Payments p JOIN Services s ON p.service_code = s.service_code JOIN Tenants t ON p.account_number = t.account_number WHERE s.service_type LIKE '%отопление%'", "Оплаты за отопление"),
            "4": (None, "Жильцы по квартире")
        }

        choice = simpledialog.askstring("Фильтр", "Выберите фильтр (введите 1-4):\n1. Неплательщики\n2. Квартиры > 50м²\n3. Оплаты за отопление\n4. Жильцы по квартире")
        if choice not in filters:
            if choice is not None:
                messagebox.showwarning("Ошибка", "Введите число от 1 до 4")
            return

        if choice == "4":
            apt = simpledialog.askinteger("Фильтр", "Введите номер квартиры:")
            if apt is None: return
            query = "SELECT t.* FROM Tenants t JOIN Apartments a ON t.apartment_number = a.apartment_number WHERE a.apartment_number = ?"
            self.execute_query(query, (apt,), title=f"Жильцы квартиры {apt}")
        else:
            q, t = filters[choice]
            self.execute_query(q, title=t)

    def open_sort_dialog(self):
        sorts = {
            "1": ("SELECT apartment_number, street||' '||house||'-'||flat AS address, area, residents_count FROM Apartments ORDER BY area DESC", "Квартиры по площади"),
            "2": ("SELECT p.payment_number, t.full_name, p.due_date, p.payment_date FROM Payments p JOIN Tenants t ON p.account_number=t.account_number ORDER BY p.due_date DESC", "Оплаты по дате"),
            "3": ("SELECT service_type, tariff, unit FROM Services ORDER BY tariff DESC", "Услуги по цене")
        }
        
        choice = simpledialog.askstring("Сортировка", "Выберите сортировку (введите 1-3):\n1. Квартиры по площади (убыв.)\n2. Оплаты по дате (свежие→старые)\n3. Услуги по цене (дорогие→дешевые)")
        if choice in sorts:
            q, t = sorts[choice]
            self.execute_query(q, title=t)
        elif choice is not None:
            messagebox.showwarning("Ошибка", "Введите число от 1 до 3")


if __name__ == "__main__":
    root = tk.Tk()
    app = ZHKHApp(root)
    root.mainloop()