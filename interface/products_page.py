import customtkinter as ctk
from tkinter import messagebox
from models.product import Product


class ProductsPage(ctk.CTkFrame):
    """Каталог товарів з CRUD-операціями та фільтром залишків."""

    def __init__(self, master, service, colors):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self.colors = colors
        self.low_stock_only = False  # Важливо: до build()/refresh()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.build()
        self.refresh()

    def build(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        toolbar.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(
            toolbar, placeholder_text="Пошук за назвою, категорією або штрихкодом...",
            height=42
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda _e: self.refresh())
        self.low_stock_button = ctk.CTkButton(
            toolbar, text="⚠ Мало на складі", width=145, height=42,
            fg_color="#FFF2D9", hover_color="#FBE5B8", text_color="#986000",
            command=self.toggle_low_stock
        )
        self.low_stock_button.grid(row=0, column=1, padx=(0, 8))
        ctk.CTkButton(
            toolbar, text="＋ Додати товар", width=135, height=42,
            command=self.open_add_dialog
        ).grid(row=0, column=2, padx=(0, 8))
        ctk.CTkButton(
            toolbar, text="Імпорт API", width=115, height=42,
            fg_color="#EAF6F4", hover_color="#D8EEEA",
            text_color="#187A70", command=self.import_products
        ).grid(row=0, column=3)

        summary = ctk.CTkFrame(
            self, fg_color=self.colors["surface"], corner_radius=12,
            border_width=1, border_color=self.colors["border"]
        )
        summary.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.summary_label = ctk.CTkLabel(summary, text="", text_color=self.colors["muted"])
        self.summary_label.pack(anchor="w", padx=16, pady=11)

        card = ctk.CTkFrame(
            self, fg_color=self.colors["surface"], corner_radius=14,
            border_width=1, border_color=self.colors["border"]
        )
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)
        header = ctk.CTkFrame(card, fg_color="#F1F4F8", corner_radius=8)
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 5))
        for col, title in enumerate(["ID", "Назва товару", "Категорія", "Ціна", "Кількість", "Дії"]):
            header.grid_columnconfigure(col, weight=[1, 5, 3, 2, 2, 3][col])
            ctk.CTkLabel(
                header, text=title, text_color="#536276",
                font=ctk.CTkFont(size=11, weight="bold"), anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=8, pady=10)
        self.rows_frame = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.rows_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.rows_frame.grid_columnconfigure(0, weight=1)

    def toggle_low_stock(self):
        self.low_stock_only = not self.low_stock_only
        self.low_stock_button.configure(
            text="✓ Фільтр увімкнено" if self.low_stock_only else "⚠ Мало на складі",
            fg_color="#F6D99F" if self.low_stock_only else "#FFF2D9"
        )
        self.refresh()

    def refresh(self):
        for widget in self.rows_frame.winfo_children():
            widget.destroy()
        query = self.search_entry.get()
        products = (
            self.service.get_low_stock_products()
            if self.low_stock_only else self.service.get_all()
        )
        if query.strip():
            term = query.strip().casefold()
            products = [item for item in products if any(
                term in str(item[field] or "").casefold()
                for field in ("name", "category", "barcode")
            )]
        low_count = self.service.get_low_stock_count()
        self.summary_label.configure(
            text=f"Знайдено: {len(products)} · Усього товарів із низьким залишком: {low_count}"
        )
        if not products:
            ctk.CTkLabel(
                self.rows_frame, text="Нічого не знайдено.",
                text_color=self.colors["muted"]
            ).grid(row=0, column=0, pady=35)
            return
        for index, item in enumerate(products):
            row = ctk.CTkFrame(
                self.rows_frame,
                fg_color="#FFFFFF" if index % 2 == 0 else "#F8FAFC",
                corner_radius=8
            )
            row.grid(row=index, column=0, sticky="ew", pady=3)
            values = [
                str(item["id"]), item["name"], item["category"],
                f'{item["price"]:.2f} ₴', str(item["quantity"])
            ]
            for col, value in enumerate(values):
                row.grid_columnconfigure(col, weight=[1, 5, 3, 2, 2][col])
                color = "#C27A12" if col == 4 and item["quantity"] < self.service.low_stock_threshold else self.colors["text"]
                ctk.CTkLabel(
                    row, text=value, text_color=color, anchor="w",
                    font=ctk.CTkFont(size=11, weight="bold" if col == 4 and item["quantity"] < self.service.low_stock_threshold else "normal")
                ).grid(row=0, column=col, sticky="ew", padx=9, pady=12)
            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=5, padx=5)
            ctk.CTkButton(
                actions, text="Змінити", width=62, height=28,
                fg_color="#EAF0FC", hover_color="#DCE7FA", text_color=self.colors["accent"],
                command=lambda p=item: self.open_form(p)
            ).pack(side="left", padx=2)
            ctk.CTkButton(
                actions, text="✕", width=28, height=28,
                fg_color="#FDECEC", hover_color="#F8DADA", text_color="#C43D3D",
                command=lambda p=item: self.delete_product(p)
            ).pack(side="left", padx=2)

    def import_products(self):
        if not messagebox.askyesno("Імпорт товарів",
                "Завантажити демонстраційний каталог з DummyJSON? Існуючі товари не будуть перезаписані."):
            return
        try:
            imported, skipped = self.service.import_from_api()
            self.refresh()
            messagebox.showinfo("Імпорт завершено",
                f"Додано товарів: {imported}\nПропущено дублікатів: {skipped}")
        except Exception as error:
            messagebox.showerror("Помилка імпорту", str(error))

    def open_add_dialog(self):
        self.open_form()

    def open_form(self, product=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Новий товар" if product is None else "Редагування товару")
        dialog.geometry("430x510")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        ctk.CTkLabel(
            dialog, text="Новий товар" if product is None else "Редагувати товар",
            font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w", padx=25, pady=(22, 14))
        initial = [
            product["name"], product["category"], str(product["price"]),
            str(product["quantity"]), product["barcode"] or ""
        ] if product else ["", "", "", "0", ""]
        labels = [
            "Назва товару *", "Категорія", "Ціна (грн) *",
            "Кількість на складі *", "Штрихкод (необов'язково)"
        ]
        entries = []
        for label, value in zip(labels, initial):
            ctk.CTkLabel(dialog, text=label, text_color="#536276").pack(
                anchor="w", padx=25, pady=(6, 2)
            )
            entry = ctk.CTkEntry(dialog, height=36)
            entry.pack(fill="x", padx=25)
            entry.insert(0, value)
            entries.append(entry)

        def save():
            try:
                name, category, price_text, quantity_text, barcode = [
                    entry.get().strip() for entry in entries
                ]
                price = float(price_text.replace(",", "."))
                quantity = int(quantity_text)
                item = Product(
                    name, category or "Без категорії", price, quantity, barcode,
                    product["id"] if product else None
                )
                self.service.update(item) if product else self.service.add(item)
                self.refresh()
                dialog.destroy()
            except ValueError as error:
                messagebox.showerror("Перевірте дані", str(error), parent=dialog)
            except Exception as error:
                messagebox.showerror("Помилка", f"Не вдалося зберегти товар:\n{error}", parent=dialog)

        ctk.CTkButton(
            dialog, text="Зберегти товар", height=42, command=save
        ).pack(fill="x", padx=25, pady=20)

    def delete_product(self, product):
        if not messagebox.askyesno(
            "Видалення товару", f'Видалити товар «{product["name"]}»?'
        ):
            return
        try:
            self.service.delete(product["id"])
            self.refresh()
        except Exception as error:
            messagebox.showerror("Помилка", str(error))
