import customtkinter as ctk
from tkinter import messagebox


class CashierPage(ctk.CTkFrame):
    """Каса: пошук товарів, кошик та атомарне оформлення продажу."""

    def __init__(self, master, product_service, sales_service, colors):
        super().__init__(master, fg_color="transparent")
        self.product_service = product_service
        self.sales_service = sales_service
        self.colors = colors
        self.cart = {}
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.build()
        self.refresh_products()
        self.refresh_cart()

    def build(self):
        ctk.CTkLabel(
            self, text="Оформлення покупки",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors["text"]
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        left = ctk.CTkFrame(self, fg_color=self.colors["surface"], corner_radius=14)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(left, text="Каталог товарів", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=15, pady=(14, 8)
        )
        self.search = ctk.CTkEntry(left, placeholder_text="Назва або штрихкод...")
        self.search.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))
        self.search.bind("<KeyRelease>", lambda _e: self.refresh_products())
        self.product_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.product_list.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.product_list.grid_columnconfigure(0, weight=1)

        right = ctk.CTkFrame(self, fg_color=self.colors["surface"], corner_radius=14)
        right.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(right, text="Кошик", font=ctk.CTkFont(size=15, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=15, pady=14
        )
        self.cart_list = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.cart_list.grid(row=1, column=0, sticky="nsew", padx=10)
        self.cart_list.grid_columnconfigure(0, weight=1)
        footer = ctk.CTkFrame(right, fg_color="#F4F6FA", corner_radius=10)
        footer.grid(row=2, column=0, sticky="ew", padx=12, pady=12)
        self.total_label = ctk.CTkLabel(
            footer, text="Разом: 0,00 ₴",
            font=ctk.CTkFont(size=20, weight="bold"), text_color=self.colors["text"]
        )
        self.total_label.pack(anchor="w", padx=12, pady=(12, 6))
        discount_row = ctk.CTkFrame(footer, fg_color="transparent")
        discount_row.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkLabel(discount_row, text="Знижка (%):").pack(side="left")
        self.discount_entry = ctk.CTkEntry(discount_row, width=75, height=30)
        self.discount_entry.insert(0, "0")
        self.discount_entry.pack(side="left", padx=(8, 0))
        self.discount_entry.bind("<KeyRelease>", lambda _e: self.refresh_cart())
        buttons = ctk.CTkFrame(footer, fg_color="transparent")
        buttons.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkButton(
            buttons, text="Очистити", fg_color="#E7ECF4", hover_color="#D8E0EB",
            text_color=self.colors["text"], command=self.clear_cart
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ctk.CTkButton(
            buttons, text="Оплатити", command=self.checkout
        ).pack(side="left", expand=True, fill="x", padx=(5, 0))

    def refresh_products(self):
        for widget in self.product_list.winfo_children():
            widget.destroy()
        products = self.product_service.get_all(self.search.get())
        if not products:
            ctk.CTkLabel(self.product_list, text="Товарів не знайдено.").pack(pady=20)
            return
        for item in products:
            row = ctk.CTkFrame(self.product_list, fg_color="#F7F9FC", corner_radius=8)
            row.pack(fill="x", pady=3)
            text = f'{item["name"]}\n{item["price"]:.2f} ₴ · На складі: {item["quantity"]}'
            ctk.CTkLabel(row, text=text, justify="left", anchor="w").pack(
                side="left", fill="x", expand=True, padx=10, pady=8
            )
            button = ctk.CTkButton(
                row, text="＋", width=36, height=30,
                state="normal" if item["quantity"] > 0 else "disabled",
                command=lambda p=item: self.add_to_cart(p)
            )
            button.pack(side="right", padx=7)

    def add_to_cart(self, product):
        current = self.cart.get(product["id"], 0)
        if current >= product["quantity"]:
            messagebox.showwarning("Недостатньо товару", "У кошику вже максимальна доступна кількість.")
            return
        self.cart[product["id"]] = current + 1
        self.refresh_cart()

    def change_quantity(self, product_id, delta):
        product = self.product_service.get_by_id(product_id)
        if product is None:
            self.cart.pop(product_id, None)
        else:
            new_value = self.cart.get(product_id, 0) + delta
            if new_value <= 0:
                self.cart.pop(product_id, None)
            elif new_value <= product["quantity"]:
                self.cart[product_id] = new_value
            else:
                messagebox.showwarning("Недостатньо товару", f'На складі лише {product["quantity"]} шт.')
        self.refresh_cart()

    def refresh_cart(self):
        for widget in self.cart_list.winfo_children():
            widget.destroy()
        total = 0.0
        for product_id, quantity in list(self.cart.items()):
            product = self.product_service.get_by_id(product_id)
            if product is None:
                self.cart.pop(product_id, None)
                continue
            subtotal = product["price"] * quantity
            total += subtotal
            row = ctk.CTkFrame(self.cart_list, fg_color="#F7F9FC", corner_radius=8)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(
                row, text=f'{product["name"]}\n{subtotal:.2f} ₴',
                anchor="w", justify="left"
            ).pack(side="left", padx=9, pady=8, expand=True, fill="x")
            controls = ctk.CTkFrame(row, fg_color="transparent")
            controls.pack(side="right", padx=5)
            ctk.CTkButton(
                controls, text="−", width=27, height=27,
                command=lambda pid=product_id: self.change_quantity(pid, -1)
            ).pack(side="left", padx=2)
            ctk.CTkLabel(controls, text=str(quantity), width=22).pack(side="left")
            ctk.CTkButton(
                controls, text="+", width=27, height=27,
                command=lambda pid=product_id: self.change_quantity(pid, 1)
            ).pack(side="left", padx=2)
        try:
            discount_percent = float(self.discount_entry.get())
            if not 0 <= discount_percent <= 100:
                discount_percent = 0
        except ValueError:
            discount_percent = 0
        total_after_discount = round(total * (1 - discount_percent / 100), 2)
        self.total_label.configure(
            text=f"Разом: {total_after_discount:.2f} ₴  ·  Знижка: {discount_percent:g}%"
        )

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showinfo("Кошик порожній", "Додайте товари перед оплатою.")
            return
        try:
            discount_percent = float(self.discount_entry.get())
        except ValueError:
            messagebox.showerror("Некоректна знижка", "Введіть число від 0 до 100.")
            return
        if not 0 <= discount_percent <= 100:
            messagebox.showerror("Некоректна знижка", "Знижка має бути від 0 до 100%.")
            return
        total = sum(
            (self.product_service.get_by_id(pid)["price"] * qty)
            for pid, qty in self.cart.items()
            if self.product_service.get_by_id(pid) is not None
        )
        final_total = round(total * (1 - discount_percent / 100), 2)
        if not messagebox.askyesno(
            "Підтвердження покупки",
            f"Сума: {total:.2f} ₴\nЗнижка: {discount_percent:g}%\nДо сплати: {final_total:.2f} ₴?"
        ):
            return
        try:
            sale_id = self.sales_service.checkout(self.cart.copy(), discount_percent)
            self.cart.clear()
            self.discount_entry.delete(0, "end")
            self.discount_entry.insert(0, "0")
            self.refresh_products()
            self.refresh_cart()
            messagebox.showinfo("Продаж оформлено", f"Чек №{sale_id} успішно створено.\nДо сплати: {final_total:.2f} ₴.")
        except Exception as error:
            messagebox.showerror("Не вдалося оформити продаж", str(error))
            self.refresh_products()
            self.refresh_cart()
