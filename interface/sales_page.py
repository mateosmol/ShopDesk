import customtkinter as ctk
from tkinter import messagebox, filedialog
from pathlib import Path
import os

from utils.receipt import build_receipt


class SalesPage(ctk.CTkFrame):
    """Історія продажів та перегляд складу чека."""

    def __init__(self, master, service, colors, settings=None):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self.colors = colors
        self.settings = settings or {}
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.build()
        self.refresh()

    def build(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        toolbar.grid_columnconfigure(0, weight=1)
        self.search = ctk.CTkEntry(toolbar, placeholder_text="Пошук за номером чека або датою (РРРР-ММ-ДД)...")
        self.search.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())
        ctk.CTkButton(toolbar, text="Оновити", width=100, command=self.refresh).grid(row=0, column=1)

        self.list_frame = ctk.CTkScrollableFrame(
            self, fg_color=self.colors["surface"], corner_radius=14
        )
        self.list_frame.grid(row=1, column=0, sticky="nsew")
        self.list_frame.grid_columnconfigure(0, weight=1)

    def refresh(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        sales = self.service.get_sales(self.search.get())
        if not sales:
            ctk.CTkLabel(
                self.list_frame, text="Продажів поки немає.",
                text_color=self.colors["muted"]
            ).grid(row=0, column=0, pady=35)
            return
        for index, sale in enumerate(sales):
            row = ctk.CTkFrame(self.list_frame, fg_color="#F7F9FC", corner_radius=9)
            row.grid(row=index, column=0, sticky="ew", padx=8, pady=4)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                row, text=f'Чек №{sale["id"]}  ·  {sale["created_at"]}\nПозицій: {sale["items_count"]}',
                anchor="w", justify="left"
            ).grid(row=0, column=0, sticky="w", padx=12, pady=10)
            ctk.CTkLabel(
                row, text=f'{sale["total"]:.2f} ₴',
                font=ctk.CTkFont(size=14, weight="bold")
            ).grid(row=0, column=1, padx=12)
            ctk.CTkButton(
                row, text="Деталі", width=80,
                command=lambda sid=sale["id"]: self.show_details(sid)
            ).grid(row=0, column=2, padx=10)

    def show_details(self, sale_id):
        sale, items = self.service.get_sale_details(sale_id)
        if sale is None:
            messagebox.showerror("Помилка", "Чек не знайдено.")
            return
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Чек №{sale_id}")
        dialog.geometry("480x430")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        ctk.CTkLabel(
            dialog, text=f'Чек №{sale_id}',
            font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w", padx=20, pady=(18, 4))
        ctk.CTkLabel(
            dialog, text=sale["created_at"], text_color=self.colors["muted"]
        ).pack(anchor="w", padx=20, pady=(0, 12))
        body = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=12)
        for item in items:
            ctk.CTkLabel(
                body,
                text=f'{item["product_name"]}  × {item["quantity"]}  —  {item["subtotal"]:.2f} ₴',
                anchor="w"
            ).pack(fill="x", padx=8, pady=5)
        if sale.get("discount_percent", 0):
            ctk.CTkLabel(
                dialog,
                text=f'Сума до знижки: {sale.get("gross_total", sale["total"]):.2f} ₴  ·  Знижка: {sale["discount_percent"]:.2f}%',
                text_color=self.colors["muted"]
            ).pack(anchor="e", padx=22, pady=(8, 0))
        ctk.CTkLabel(
            dialog, text=f'РАЗОМ: {sale["total"]:.2f} ₴',
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="e", padx=22, pady=(8, 8))
        actions = ctk.CTkFrame(dialog, fg_color="transparent")
        actions.pack(fill="x", padx=20, pady=(0, 16))
        ctk.CTkButton(
            actions, text="Зберегти чек", command=lambda: self.export_receipt(sale, items, False)
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ctk.CTkButton(
            actions, text="Друк", command=lambda: self.export_receipt(sale, items, True)
        ).pack(side="left", expand=True, fill="x", padx=(5, 0))

    def export_receipt(self, sale, items, print_after=False):
        path = filedialog.asksaveasfilename(
            title="Зберегти чек",
            defaultextension=".txt",
            initialfile=f"ShopDesk_receipt_{sale['id']}.txt",
            filetypes=[("Текстовий чек", "*.txt")]
        )
        if not path:
            return
        receipt = build_receipt(
            sale, items,
            self.settings.get("store_name", "ShopDesk"),
            self.settings.get("receipt_footer", "Дякуємо за покупку!")
        )
        try:
            Path(path).write_text(receipt, encoding="utf-8")
            if print_after:
                if not hasattr(os, "startfile"):
                    messagebox.showinfo("Чек збережено", "Файл збережено. Автоматичний друк доступний у Windows.")
                    return
                os.startfile(path, "print")
                messagebox.showinfo("Друк", "Чек передано програмі друку за замовчуванням.")
            else:
                messagebox.showinfo("Чек збережено", f"Файл збережено:\n{path}")
        except OSError as error:
            messagebox.showerror("Помилка чека", str(error))
