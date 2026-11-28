import customtkinter as ctk
from tkinter import messagebox

from database.database import Database
from services.product_service import ProductService
from services.sales_service import SalesService
from interface.products_page import ProductsPage
from interface.cashier_page import CashierPage
from interface.sales_page import SalesPage
from interface.analytics_page import AnalyticsPage
from utils.settings import load_settings, save_settings
from utils.icon_loader import load_icon, load_brand_icon


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class ShopDeskApp(ctk.CTk):
    """Головне вікно системи ShopDesk."""

    COLORS = {
        "sidebar": "#17243A",
        "sidebar_hover": "#263852",
        "sidebar_active": "#2F6FED",
        "background": "#F4F6FA",
        "surface": "#FFFFFF",
        "text": "#17243A",
        "muted": "#7B8798",
        "border": "#E5EAF1",
        "accent": "#2F6FED",
        "green": "#16A36A",
    }

    PAGE_TITLES = {
        "dashboard": ("Головна панель", "Загальний огляд роботи магазину"),
        "cashier": ("Каса", "Створення та оформлення покупок"),
        "products": ("Товари", "Каталог і залишки товарів"),
        "sales": ("Продажі", "Історія оформлених покупок"),
        "analytics": ("Аналітика", "Статистика та показники магазину"),
    }

    NAV_ITEMS = [
        ("dashboard", "home", "Головна"),
        ("cashier", "cashier", "Каса"),
        ("products", "products", "Товари"),
        ("sales", "sales", "Продажі"),
        ("analytics", "analytics", "Аналітика"),
    ]

    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        self.title(f'{self.settings["store_name"]} — ShopDesk')
        self.geometry("1280x800")
        self.minsize(980, 650)
        self.configure(fg_color=self.COLORS["background"])

        self.database = Database()
        threshold = self.settings["low_stock_threshold"]
        self.product_service = ProductService(self.database, threshold)
        self.sales_service = SalesService(self.database, threshold)
        self.nav_buttons = {}
        try:
            self.brand_icon = load_brand_icon((39, 39))
        except Exception:
            self.brand_icon = None
        self.nav_icons = {}
        for key, icon_name, _label in self.NAV_ITEMS:
            try:
                self.nav_icons[key] = load_icon(icon_name, (22, 22))
            except Exception:
                self.nav_icons[key] = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.create_sidebar()
        self.create_main_area()
        self.show_page("dashboard")

    def create_sidebar(self):
        sidebar = ctk.CTkFrame(
            self, width=230, corner_radius=0, fg_color=self.COLORS["sidebar"]
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(27, 35))
        ctk.CTkLabel(
            brand, text="", image=self.brand_icon, width=39, height=39,
            corner_radius=12, fg_color="transparent"
        ).pack(side="left")
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", padx=11)
        ctk.CTkLabel(
            brand_text, text="ShopDesk", text_color="#FFFFFF",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand_text, text="RETAIL MANAGEMENT", text_color="#AAB8CC",
            font=ctk.CTkFont(size=8, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            sidebar, text="МЕНЮ", text_color="#8393AA",
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=25, pady=(0, 10))
        for page_key, icon_name, label in self.NAV_ITEMS:
            button = ctk.CTkButton(
                sidebar, text=f"  {label}", image=self.nav_icons[page_key],
                compound="left", anchor="w", height=45,
                corner_radius=10, fg_color="transparent",
                hover_color=self.COLORS["sidebar_hover"], text_color="#DCE5F1",
                font=ctk.CTkFont(size=14),
                command=lambda key=page_key: self.show_page(key)
            )
            button.pack(fill="x", padx=13, pady=3)
            self.nav_buttons[page_key] = button

        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=17, pady=20)
        ctk.CTkFrame(bottom, height=1, fg_color="#34445B").pack(fill="x", pady=(0, 15))
        ctk.CTkButton(
            bottom, text="⚙  Налаштування", anchor="w", height=36,
            fg_color="transparent", hover_color=self.COLORS["sidebar_hover"],
            text_color="#DCE5F1", command=self.open_settings
        ).pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            bottom, text="ShopDesk", text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=5)
        ctk.CTkLabel(
            bottom, text="Навчальний проєкт · Версія 5.0",
            text_color="#91A0B5", font=ctk.CTkFont(size=10)
        ).pack(anchor="w", padx=5, pady=(3, 0))

    def create_main_area(self):
        self.main_area = ctk.CTkFrame(
            self, fg_color=self.COLORS["background"], corner_radius=0
        )
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            self.main_area, height=86, fg_color=self.COLORS["surface"],
            corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)
        self.header_title = ctk.CTkLabel(
            header, text="Головна панель", text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=23, weight="bold")
        )
        self.header_title.grid(row=0, column=0, sticky="sw", padx=30, pady=(15, 0))
        self.header_subtitle = ctk.CTkLabel(
            header, text="Загальний огляд роботи магазину",
            text_color=self.COLORS["muted"], font=ctk.CTkFont(size=12)
        )
        self.header_subtitle.grid(row=1, column=0, sticky="nw", padx=31, pady=(3, 0))
        ctk.CTkLabel(
            header, text="●  Адміністратор", text_color="#536276",
            font=ctk.CTkFont(size=12)
        ).grid(row=0, column=1, rowspan=2, padx=30)

        self.page_container = ctk.CTkFrame(
            self.main_area, fg_color="transparent", corner_radius=0
        )
        self.page_container.grid(row=1, column=0, sticky="nsew", padx=27, pady=25)
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

    def show_page(self, page_key):
        if page_key not in self.PAGE_TITLES:
            return
        title, subtitle = self.PAGE_TITLES[page_key]
        self.header_title.configure(text=title)
        self.header_subtitle.configure(text=subtitle)
        for key, button in self.nav_buttons.items():
            active = key == page_key
            button.configure(
                fg_color=self.COLORS["sidebar_active"] if active else "transparent",
                hover_color=self.COLORS["sidebar_active"] if active else self.COLORS["sidebar_hover"],
                text_color="#FFFFFF" if active else "#DCE5F1"
            )
        for widget in self.page_container.winfo_children():
            widget.destroy()

        if page_key == "dashboard":
            self.build_dashboard()
        elif page_key == "products":
            ProductsPage(
                self.page_container, self.product_service, self.COLORS
            ).grid(row=0, column=0, sticky="nsew")
        elif page_key == "cashier":
            CashierPage(
                self.page_container, self.product_service,
                self.sales_service, self.COLORS
            ).grid(row=0, column=0, sticky="nsew")
        elif page_key == "sales":
            SalesPage(
                self.page_container, self.sales_service, self.COLORS, self.settings
            ).grid(row=0, column=0, sticky="nsew")
        elif page_key == "analytics":
            AnalyticsPage(
                self.page_container, self.sales_service, self.COLORS
            ).grid(row=0, column=0, sticky="nsew")

    def create_stat_card(self, parent, title, value, note, symbol):
        card = ctk.CTkFrame(
            parent, fg_color=self.COLORS["surface"], corner_radius=15,
            border_width=1, border_color=self.COLORS["border"]
        )
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(17, 8))
        ctk.CTkLabel(
            top, text=title, text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=12)
        ).pack(side="left")
        ctk.CTkLabel(
            top, text=symbol, text_color=self.COLORS["accent"],
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="right")
        ctk.CTkLabel(
            card, text=value, text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(anchor="w", padx=18)
        ctk.CTkLabel(
            card, text=note, text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=18, pady=(4, 17))
        return card

    def build_dashboard(self):
        stats = self.sales_service.dashboard_stats()
        page = ctk.CTkFrame(self.page_container, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure((0, 1, 2), weight=1)
        welcome = ctk.CTkFrame(page, fg_color="transparent")
        welcome.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(
            welcome, text=f'Вітаємо у {self.settings["store_name"]}!',
            text_color=self.COLORS["text"], font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            welcome, text="Оперативна інформація про ваш універсальний магазин.",
            text_color=self.COLORS["muted"], font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(5, 0))

        cards = [
            ("Дохід сьогодні", f'{stats["today_revenue"]:.2f} ₴', "Сума завершених продажів", "₴"),
            ("Продажі сьогодні", str(stats["today_count"]), "Кількість оформлених чеків", "↗"),
            ("Товарів у каталозі", str(stats["products_count"]), "Усі позиції", "▤"),
        ]
        for column, data in enumerate(cards):
            self.create_stat_card(page, *data).grid(
                row=1, column=column, sticky="ew", padx=6, pady=5
            )

        lower = ctk.CTkFrame(page, fg_color="transparent")
        lower.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=(22, 0))
        lower.grid_columnconfigure((0, 1), weight=1)
        activity = ctk.CTkFrame(
            lower, fg_color=self.COLORS["surface"], corner_radius=15,
            border_width=1, border_color=self.COLORS["border"]
        )
        activity.grid(row=0, column=0, sticky="nsew", padx=6)
        ctk.CTkLabel(
            activity, text="Останні продажі",
            text_color=self.COLORS["text"], font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=19, pady=(18, 8))
        if stats["recent_sales"]:
            for sale in stats["recent_sales"]:
                ctk.CTkLabel(
                    activity,
                    text=f'Чек №{sale["id"]}  ·  {sale["created_at"]}  ·  {sale["total"]:.2f} ₴',
                    text_color=self.COLORS["muted"], anchor="w"
                ).pack(fill="x", padx=19, pady=4)
        else:
            ctk.CTkLabel(
                activity, text="Поки що продажів немає.",
                text_color=self.COLORS["muted"]
            ).pack(anchor="w", padx=19, pady=(8, 22))

        quick = ctk.CTkFrame(
            lower, fg_color=self.COLORS["surface"], corner_radius=15,
            border_width=1, border_color=self.COLORS["border"]
        )
        quick.grid(row=0, column=1, sticky="nsew", padx=6)
        ctk.CTkLabel(
            quick, text="Контроль запасів",
            text_color=self.COLORS["text"], font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=19, pady=(18, 8))
        ctk.CTkLabel(
            quick, text=f'Товарів із залишком менше {self.settings["low_stock_threshold"]}: {stats["low_stock_count"]}',
            text_color="#A56B0B" if stats["low_stock_count"] else self.COLORS["muted"]
        ).pack(anchor="w", padx=19, pady=(0, 10))
        ctk.CTkButton(
            quick, text="＋ Перейти до каси", height=40,
            command=lambda: self.show_page("cashier")
        ).pack(fill="x", padx=19, pady=5)
        ctk.CTkButton(
            quick, text="▤ Відкрити каталог", height=40,
            fg_color="#EAF0FC", hover_color="#DCE7FA",
            text_color=self.COLORS["accent"],
            command=lambda: self.show_page("products")
        ).pack(fill="x", padx=19, pady=(5, 15))


    def open_settings(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Налаштування ShopDesk")
        dialog.geometry("460x390")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Налаштування магазину",
                     font=ctk.CTkFont(size=21, weight="bold")).pack(anchor="w", padx=24, pady=(22, 16))
        fields = [("Назва магазину", "store_name"),
                  ("Поріг низького залишку", "low_stock_threshold"),
                  ("Текст унизу чека", "receipt_footer")]
        entries = {}
        for label, key in fields:
            ctk.CTkLabel(dialog, text=label).pack(anchor="w", padx=24, pady=(8, 3))
            entry = ctk.CTkEntry(dialog, height=38)
            entry.pack(fill="x", padx=24)
            entry.insert(0, str(self.settings.get(key, "")))
            entries[key] = entry
        def save():
            values = {key: entry.get() for key, entry in entries.items()}
            try:
                self.settings = save_settings(values)
            except (ValueError, OSError) as error:
                messagebox.showerror("Помилка налаштувань", str(error), parent=dialog)
                return
            threshold = self.settings["low_stock_threshold"]
            self.product_service.low_stock_threshold = threshold
            self.sales_service.low_stock_threshold = threshold
            self.title(f'{self.settings["store_name"]} — ShopDesk')
            dialog.destroy()
            self.show_page("dashboard")
            messagebox.showinfo("Збережено", "Налаштування магазину оновлено.", parent=self)
        ctk.CTkButton(dialog, text="Зберегти", height=40, command=save).pack(fill="x", padx=24, pady=22)

if __name__ == "__main__":
    app = ShopDeskApp()
    app.mainloop()
