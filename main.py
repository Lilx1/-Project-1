import customtkinter as ctk
from tkinter import messagebox
from datetime import date
from db_manager import (
    init_db, add_transaction, get_transactions, delete_transaction,
    update_transaction, get_balance, get_monthly_summary, get_category_summary
)

# -------------------- Визуальная тема --------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLORS = {
    "bg": "#0B1120",
    "sidebar": "#0F172A",
    "surface": "#111C30",
    "surface_alt": "#17243A",
    "border": "#24334B",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "blue": "#60A5FA",
    "green": "#34D399",
    "red": "#FB7185",
    "purple": "#A78BFA",
    "button": "#2563EB",
    "button_hover": "#1D4ED8",
}

FONT = "Segoe UI"


class FinanceManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Финансы — личный менеджер")
        self.geometry("1240x800")
        self.minsize(1060, 700)
        self.configure(fg_color=COLORS["bg"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)

        self.show_page("Главная")

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=236, corner_radius=0, fg_color=COLORS["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(28, 34))
        ctk.CTkLabel(brand, text="◈", text_color=COLORS["blue"],
                     font=(FONT, 30, "bold")).pack(side="left", padx=(0, 10))
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left")
        ctk.CTkLabel(brand_text, text="FINANCE", text_color=COLORS["text"],
                     font=(FONT, 16, "bold")).pack(anchor="w")
        ctk.CTkLabel(brand_text, text="ЛИЧНЫЙ МЕНЕДЖЕР", text_color=COLORS["muted"],
                     font=(FONT, 9, "bold")).pack(anchor="w", pady=(1, 0))

        ctk.CTkLabel(self.sidebar, text="МЕНЮ", text_color="#64748B",
                     font=(FONT, 10, "bold")).pack(anchor="w", padx=25, pady=(0, 10))

        self.nav_buttons = {}
        items = [
            ("Главная", "⌂"),
            ("Добавить операцию", "+"),
            ("История операций", "≡"),
            ("Статистика", "▥"),
        ]
        for label, symbol in items:
            btn = ctk.CTkButton(
                self.sidebar, text=f"   {symbol}     {label}", anchor="w",
                height=46, corner_radius=10, font=(FONT, 13),
                fg_color="transparent", hover_color=COLORS["surface_alt"],
                text_color="#CBD5E1", command=lambda p=label: self.show_page(p)
            )
            btn.pack(fill="x", padx=13, pady=4)
            self.nav_buttons[label] = btn

        footer = ctk.CTkFrame(self.sidebar, fg_color=COLORS["surface"], corner_radius=12)
        footer.pack(side="bottom", fill="x", padx=14, pady=18)
        ctk.CTkLabel(footer, text="ВАЛЮТА УЧЁТА", text_color=COLORS["muted"],
                     font=(FONT, 9, "bold")).pack(anchor="w", padx=13, pady=(11, 2))
        ctk.CTkLabel(footer, text="USD  ·  Доллар США", text_color=COLORS["text"],
                     font=(FONT, 12, "bold")).pack(anchor="w", padx=13, pady=(0, 11))

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle):
        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.pack(fill="x", padx=34, pady=(30, 20))
        ctk.CTkLabel(header, text=title, text_color=COLORS["text"],
                     font=(FONT, 27, "bold")).pack(anchor="w")
        ctk.CTkLabel(header, text=subtitle, text_color=COLORS["muted"],
                     font=(FONT, 12)).pack(anchor="w", pady=(5, 0))

    def show_page(self, page):
        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color=COLORS["surface_alt"] if name == page else "transparent",
                text_color=COLORS["blue"] if name == page else "#CBD5E1"
            )
        if page == "Главная":
            self.show_dashboard()
        elif page == "Добавить операцию":
            self.show_add_transaction()
        elif page == "История операций":
            self.show_history()
        elif page == "Статистика":
            self.show_statistics()

    def _metric_card(self, parent, title, amount, accent, hint):
        card = ctk.CTkFrame(parent, fg_color=COLORS["surface"], corner_radius=15,
                            border_width=1, border_color=COLORS["border"])
        ctk.CTkFrame(card, width=4, fg_color=accent, corner_radius=2).place(x=0, y=18, relheight=0.68)
        ctk.CTkLabel(card, text=title, text_color=COLORS["muted"],
                     font=(FONT, 12)).pack(anchor="w", padx=22, pady=(19, 7))
        ctk.CTkLabel(card, text=f"${amount:,.2f}", text_color=COLORS["text"],
                     font=(FONT, 25, "bold")).pack(anchor="w", padx=22)
        ctk.CTkLabel(card, text=hint, text_color=accent,
                     font=(FONT, 10, "bold")).pack(anchor="w", padx=22, pady=(5, 17))
        return card

    def show_dashboard(self):
        self.clear_content()
        self.page_header("Главная", "Краткий обзор вашего финансового положения")
        income, expenses, balance = get_balance()

        metrics = ctk.CTkFrame(self.content, fg_color="transparent")
        metrics.pack(fill="x", padx=27)
        for col in range(3):
            metrics.grid_columnconfigure(col, weight=1, uniform="metric")
        self._metric_card(metrics, "ТЕКУЩИЙ БАЛАНС", balance, COLORS["blue"], "Доходы минус расходы").grid(
            row=0, column=0, sticky="nsew", padx=7, pady=5)
        self._metric_card(metrics, "ВСЕГО ДОХОДОВ", income, COLORS["green"], "Поступления за всё время").grid(
            row=0, column=1, sticky="nsew", padx=7, pady=5)
        self._metric_card(metrics, "ВСЕГО РАСХОДОВ", expenses, COLORS["red"], "Затраты за всё время").grid(
            row=0, column=2, sticky="nsew", padx=7, pady=5)

        section = ctk.CTkFrame(self.content, fg_color="transparent")
        section.pack(fill="x", padx=34, pady=(30, 10))
        ctk.CTkLabel(section, text="Последние операции", text_color=COLORS["text"],
                     font=(FONT, 18, "bold")).pack(side="left")
        ctk.CTkButton(section, text="Все операции  →", width=125, height=32,
                      fg_color="transparent", hover_color=COLORS["surface_alt"],
                      text_color=COLORS["blue"], font=(FONT, 11),
                      command=lambda: self.show_page("История операций")).pack(side="right")

        recent = get_transactions()[:5]
        if not recent:
            empty = ctk.CTkFrame(self.content, fg_color=COLORS["surface"], corner_radius=14)
            empty.pack(fill="x", padx=34, pady=8)
            ctk.CTkLabel(empty, text="Пока нет записей", text_color=COLORS["text"],
                         font=(FONT, 15, "bold")).pack(pady=(24, 5))
            ctk.CTkLabel(empty, text="Добавьте первую операцию, чтобы увидеть сводку здесь.",
                         text_color=COLORS["muted"], font=(FONT, 12)).pack(pady=(0, 22))
            ctk.CTkButton(self.content, text="+  Добавить операцию", height=40, width=190,
                          command=lambda: self.show_page("Добавить операцию")).pack(anchor="w", padx=34, pady=18)
        else:
            self.render_transaction_rows(recent, compact=True)

    def show_add_transaction(self, existing=None):
        self.clear_content()
        editing = existing is not None
        self.page_header("Редактирование операции" if editing else "Новая операция",
                         "Укажите детали операции. Сумма вводится в долларах США.")
        form = ctk.CTkFrame(self.content, fg_color=COLORS["surface"], corner_radius=16,
                            border_width=1, border_color=COLORS["border"])
        form.pack(fill="x", padx=34, pady=4)
        form.grid_columnconfigure(1, weight=1)

        def label(text, row):
            ctk.CTkLabel(form, text=text, text_color="#CBD5E1",
                         font=(FONT, 12, "bold")).grid(row=row, column=0, sticky="w", padx=(24, 18), pady=13)

        label("Тип операции", 0)
        kind_var = ctk.StringVar(value=existing[1] if editing else "Расход")
        ctk.CTkSegmentedButton(form, values=["Доход", "Расход"], variable=kind_var,
                               selected_color=COLORS["button"], width=280).grid(
            row=0, column=1, sticky="w", padx=10, pady=10)

        label("Сумма, USD", 1)
        amount = ctk.CTkEntry(form, placeholder_text="Например, 250.00", height=39, width=300)
        amount.grid(row=1, column=1, sticky="w", padx=10, pady=10)
        if editing:
            amount.insert(0, str(existing[2]))

        label("Категория", 2)
        category_var = ctk.StringVar(value=existing[3] if editing else "Продукты")
        ctk.CTkOptionMenu(form, variable=category_var, width=280, height=38,
                          values=["Зарплата", "Подработка", "Подарки", "Продукты", "Транспорт",
                                  "Жильё", "Здоровье", "Развлечения", "Покупки", "Образование", "Другое"]
                          ).grid(row=2, column=1, sticky="w", padx=10, pady=10)

        label("Дата", 3)
        day = ctk.CTkEntry(form, placeholder_text="ГГГГ-ММ-ДД", height=39, width=300)
        day.grid(row=3, column=1, sticky="w", padx=10, pady=10)
        day.insert(0, existing[4] if editing else date.today().isoformat())

        label("Описание", 4)
        description = ctk.CTkEntry(form, placeholder_text="Краткий комментарий (необязательно)", height=39)
        description.grid(row=4, column=1, sticky="ew", padx=10, pady=10)
        if editing:
            description.insert(0, existing[5] or "")

        def save():
            try:
                value = float(amount.get().strip().replace(",", "."))
                if value <= 0:
                    raise ValueError
                date.fromisoformat(day.get().strip())
                if not category_var.get().strip():
                    raise ValueError
            except ValueError:
                messagebox.showerror("Некорректные данные",
                    "Проверьте сумму и дату. Сумма должна быть больше нуля, дата — в формате ГГГГ-ММ-ДД.")
                return
            record = (kind_var.get(), value, category_var.get(), day.get().strip(), description.get().strip())
            if editing:
                update_transaction(existing[0], *record)
                messagebox.showinfo("Сохранено", "Изменения операции сохранены.")
                self.show_page("История операций")
            else:
                add_transaction(*record)
                messagebox.showinfo("Сохранено", "Операция успешно добавлена.")
                self.show_page("Главная")

        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(anchor="w", padx=34, pady=18)
        ctk.CTkButton(actions, text="Сохранить операцию", height=42, width=180,
                      command=save).pack(side="left", padx=(0, 10))
        ctk.CTkButton(actions, text="Отмена", height=42, width=110,
                      fg_color=COLORS["surface_alt"], hover_color=COLORS["border"],
                      command=lambda: self.show_page("История операций" if editing else "Главная")
                      ).pack(side="left")

    def render_transaction_rows(self, transactions, compact=False):
        for transaction in transactions:
            tid, kind, amount, category, day, description = transaction
            row = ctk.CTkFrame(self.content, fg_color=COLORS["surface"], corner_radius=10,
                               border_width=1, border_color=COLORS["border"])
            row.pack(fill="x", padx=34, pady=4)
            accent = COLORS["green"] if kind == "Доход" else COLORS["red"]
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=14, pady=10)
            ctk.CTkLabel(left, text=category, text_color=COLORS["text"],
                         font=(FONT, 12, "bold")).pack(anchor="w")
            sub = f"{day}  ·  {kind}"
            if description and not compact:
                sub += f"  ·  {description}"
            ctk.CTkLabel(left, text=sub, text_color=COLORS["muted"],
                         font=(FONT, 10)).pack(anchor="w", pady=(3, 0))
            ctk.CTkLabel(row, text=f"{'+' if kind == 'Доход' else '−'}${amount:,.2f}",
                         text_color=accent, font=(FONT, 14, "bold")).pack(side="right", padx=16)
            if not compact:
                ctk.CTkButton(row, text="Изменить", width=78, height=29,
                    fg_color=COLORS["surface_alt"], hover_color=COLORS["border"],
                    command=lambda item=transaction: self.show_add_transaction(item)).pack(side="right", padx=4)
                ctk.CTkButton(row, text="Удалить", width=72, height=29,
                    fg_color="#7F1D1D", hover_color="#991B1B",
                    command=lambda item_id=tid: self.delete_operation(item_id)).pack(side="right", padx=4)

    def show_history(self):
        self.clear_content()
        self.page_header("История операций", "Просматривайте, изменяйте и удаляйте сохранённые записи")
        transactions = get_transactions()
        if not transactions:
            ctk.CTkLabel(self.content, text="История пока пуста", text_color=COLORS["muted"],
                         font=(FONT, 14)).pack(pady=45)
            ctk.CTkButton(self.content, text="+  Добавить операцию",
                          command=lambda: self.show_page("Добавить операцию")).pack()
            return
        self.render_transaction_rows(transactions)

    def delete_operation(self, transaction_id):
        if messagebox.askyesno("Подтверждение", "Удалить выбранную операцию?"):
            delete_transaction(transaction_id)
            self.show_history()

    def show_statistics(self):
        self.clear_content()
        self.page_header("Статистика", "Анализируйте динамику доходов и структуру расходов")
        income, expenses, balance = get_balance()
        totals = ctk.CTkFrame(self.content, fg_color="transparent")
        totals.pack(fill="x", padx=27, pady=(0, 14))
        for i in range(3):
            totals.grid_columnconfigure(i, weight=1, uniform="totals")
        for i, (title, value, color) in enumerate([
            ("Доходы", income, COLORS["green"]),
            ("Расходы", expenses, COLORS["red"]),
            ("Баланс", balance, COLORS["blue"])
        ]):
            tile = ctk.CTkFrame(totals, fg_color=COLORS["surface"], corner_radius=12,
                                border_width=1, border_color=COLORS["border"])
            tile.grid(row=0, column=i, sticky="ew", padx=7)
            ctk.CTkLabel(tile, text=title.upper(), text_color=COLORS["muted"],
                         font=(FONT, 9, "bold")).pack(anchor="w", padx=16, pady=(13, 3))
            ctk.CTkLabel(tile, text=f"${value:,.2f}", text_color=color,
                         font=(FONT, 18, "bold")).pack(anchor="w", padx=16, pady=(0, 13))

        monthly = get_monthly_summary()
        categories = get_category_summary()
        if not monthly and not categories:
            empty = ctk.CTkFrame(self.content, fg_color=COLORS["surface"], corner_radius=14)
            empty.pack(fill="x", padx=34, pady=25)
            ctk.CTkLabel(empty, text="Недостаточно данных для графиков",
                         text_color=COLORS["text"], font=(FONT, 15, "bold")).pack(pady=(22, 5))
            ctk.CTkLabel(empty, text="Добавьте несколько доходов и расходов — здесь появится аналитика.",
                         text_color=COLORS["muted"], font=(FONT, 11)).pack(pady=(0, 22))
            return

        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            import matplotlib.ticker as mticker

            fig = Figure(figsize=(10.5, 5.2), dpi=100, facecolor=COLORS["bg"])
            fig.subplots_adjust(left=0.08, right=0.97, top=0.88, bottom=0.22, wspace=0.28)

            if monthly:
                ax = fig.add_subplot(121)
                ax.set_facecolor(COLORS["surface"])
                labels = [row[0] for row in monthly]
                incomes = [row[1] for row in monthly]
                costs = [row[2] for row in monthly]
                x = list(range(len(labels)))
                width = 0.34
                ax.bar([i - width/2 for i in x], incomes, width=width,
                       color=COLORS["green"], label="Доходы", zorder=3)
                ax.bar([i + width/2 for i in x], costs, width=width,
                       color=COLORS["red"], label="Расходы", zorder=3)
                ax.set_xticks(x)
                ax.set_xticklabels(labels, rotation=30, ha="right", color=COLORS["muted"], fontsize=8)
                ax.tick_params(axis="y", colors=COLORS["muted"], labelsize=8)
                ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
                ax.grid(axis="y", color="#29384F", linewidth=0.7, alpha=0.8, zorder=0)
                ax.set_title("Доходы и расходы по месяцам", color=COLORS["text"],
                             fontsize=10, fontweight="bold", pad=14)
                ax.legend(frameon=False, labelcolor=COLORS["muted"], fontsize=8, loc="upper left")
                for spine in ax.spines.values():
                    spine.set_visible(False)

            if categories:
                ax2 = fig.add_subplot(122)
                ax2.set_facecolor(COLORS["surface"])
                names = [row[0] for row in categories]
                values = [row[1] for row in categories]
                palette = ["#60A5FA", "#A78BFA", "#34D399", "#FBBF24",
                           "#FB7185", "#38BDF8", "#C084FC", "#4ADE80"]
                wedges, _, _ = ax2.pie(
                    values, labels=None, autopct=lambda p: f"{p:.0f}%" if p >= 5 else "",
                    startangle=90, counterclock=False, pctdistance=0.72,
                    colors=palette[:len(values)], wedgeprops={"width": 0.38, "edgecolor": COLORS["surface"]}
                )
                ax2.text(0, 0, f"${sum(values):,.0f}\nрасходы", ha="center", va="center",
                         color=COLORS["text"], fontsize=12, fontweight="bold")
                ax2.set_title("Расходы по категориям", color=COLORS["text"],
                              fontsize=10, fontweight="bold", pad=14)
                ax2.legend(wedges, names, loc="lower center", bbox_to_anchor=(0.5, -0.13),
                           ncol=2, frameon=False, labelcolor=COLORS["muted"], fontsize=7)
            elif not monthly:
                ax2 = fig.add_subplot(122)
                ax2.axis("off")

            canvas = FigureCanvasTkAgg(fig, master=self.content)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=27, pady=(2, 15))
        except ImportError:
            ctk.CTkLabel(self.content,
                text="Для графиков установите Matplotlib: python -m pip install matplotlib",
                text_color=COLORS["red"], font=(FONT, 12)).pack(pady=25)


if __name__ == "__main__":
    init_db()
    app = FinanceManager()
    app.mainloop()
