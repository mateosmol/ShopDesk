import customtkinter as ctk
from tkinter import messagebox

from database.database import Database
from services.product_service import ProductService
from interface.products_page import ProductsPage


# ---------------------------------------------------------
# ShopDesk — головний файл програми
# Перший етап: графічна оболонка та навігація між сторінками
# ---------------------------------------------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class ShopDeskApp(ctk.CTk):
    """Головне вікно ShopDesk."""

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
        ("dashboard", "▦", "Головна"),
        ("cashier", "🛒", "Каса"),
        ("products", "▤", "Товари"),
        ("sales", "▧", "Продажі"),
        ("analytics", "▥", "Аналітика"),
    ]

    def __init__(self):
        super().__init__()

        self.title("ShopDesk — система керування магазином")
        self.geometry("1280x800")
        self.minsize(980, 650)
        self.configure(fg_color=self.COLORS["background"])

        self.database = Database()
        self.product_service = ProductService(self.database)

        self.current_page = "dashboard"
        self.nav_buttons = {}
        self.content_frame = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()
        self.show_page("dashboard")

    def create_sidebar(self):
        """Створює ліву панель навігації."""
        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=self.COLORS["sidebar"]
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(7, weight=1)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(27, 35))

        logo = ctk.CTkLabel(
            brand,
            text="S",
            width=39,
            height=39,
            corner_radius=12,
            fg_color=self.COLORS["accent"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        logo.pack(side="left")

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", padx=11)

        ctk.CTkLabel(
            brand_text,
            text="ShopDesk",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="RETAIL MANAGEMENT",
            text_color="#AAB8CC",
            font=ctk.CTkFont(size=8, weight="bold")
        ).pack(anchor="w", pady=(1, 0))

        ctk.CTkLabel(
            sidebar,
            text="МЕНЮ",
            text_color="#8393AA",
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=25, pady=(0, 10))

        for page_key, symbol, label in self.NAV_ITEMS:
            button = ctk.CTkButton(
                sidebar,
                text=f"  {symbol}     {label}",
                anchor="w",
                height=45,
                corner_radius=10,
                fg_color="transparent",
                hover_color=self.COLORS["sidebar_hover"],
                text_color="#DCE5F1",
                font=ctk.CTkFont(size=14),
                command=lambda key=page_key: self.show_page(key)
            )
            button.pack(fill="x", padx=13, pady=3)
            self.nav_buttons[page_key] = button

        # Нижня частина бічної панелі
        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=17, pady=20)

        ctk.CTkFrame(
            bottom, height=1, fg_color="#34445B"
        ).pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            bottom,
            text="ShopDesk",
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=5)

        ctk.CTkLabel(
            bottom,
            text="Навчальний проєкт · Версія 1.0",
            text_color="#91A0B5",
            font=ctk.CTkFont(size=10)
        ).pack(anchor="w", padx=5, pady=(3, 0))

    def create_main_area(self):
        """Створює область заголовка та вмісту сторінок."""
        self.main_area = ctk.CTkFrame(
            self, fg_color=self.COLORS["background"], corner_radius=0
        )
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            self.main_area,
            height=86,
            fg_color=self.COLORS["surface"],
            corner_radius=0,
            border_width=0
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)

        self.header_title = ctk.CTkLabel(
            header,
            text="Головна панель",
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=23, weight="bold")
        )
        self.header_title.grid(row=0, column=0, sticky="sw", padx=30, pady=(15, 0))

        self.header_subtitle = ctk.CTkLabel(
            header,
            text="Загальний огляд роботи магазину",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=12)
        )
        self.header_subtitle.grid(row=1, column=0, sticky="nw", padx=31, pady=(3, 0))

        user_label = ctk.CTkLabel(
            header,
            text="●  Адміністратор",
            text_color="#536276",
            font=ctk.CTkFont(size=12)
        )
        user_label.grid(row=0, column=1, rowspan=2, padx=30)

        self.page_container = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent",
            corner_radius=0
        )
        self.page_container.grid(row=1, column=0, sticky="nsew", padx=27, pady=25)
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

    def show_page(self, page_key):
        """Перемикає активну сторінку."""
        if page_key not in self.PAGE_TITLES:
            return

        self.current_page = page_key
        title, subtitle = self.PAGE_TITLES[page_key]
        self.header_title.configure(text=title)
        self.header_subtitle.configure(text=subtitle)

        for key, button in self.nav_buttons.items():
            if key == page_key:
                button.configure(
                    fg_color=self.COLORS["sidebar_active"],
                    hover_color=self.COLORS["sidebar_active"],
                    text_color="#FFFFFF"
                )
            else:
                button.configure(
                    fg_color="transparent",
                    hover_color=self.COLORS["sidebar_hover"],
                    text_color="#DCE5F1"
                )

        for widget in self.page_container.winfo_children():
            widget.destroy()

        if page_key == "dashboard":
            self.build_dashboard()
        elif page_key == "products":
            self.build_products()
        else:
            self.build_placeholder(page_key)

    def create_stat_card(self, parent, title, value, note, symbol):
        """Створює картку показника для головної панелі."""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.COLORS["surface"],
            corner_radius=15,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(17, 8))

        ctk.CTkLabel(
            top,
            text=title,
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=12)
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=symbol,
            text_color=self.COLORS["accent"],
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="right")

        ctk.CTkLabel(
            card,
            text=value,
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            card,
            text=note,
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=18, pady=(4, 17))

        return card

    def build_dashboard(self):
        """Створює початкову головну панель."""
        page = ctk.CTkFrame(self.page_container, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure((0, 1, 2), weight=1)

        welcome = ctk.CTkFrame(
            page, fg_color="transparent"
        )
        welcome.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 20))

        ctk.CTkLabel(
            welcome,
            text="Вітаємо у ShopDesk!",
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            welcome,
            text="Тут згодом з'явиться актуальна інформація про роботу вашого магазину.",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(5, 0))

        product_count = self.product_service.get_count()
        low_stock_count = self.product_service.get_low_stock_count()

        cards = [
            ("Дохід сьогодні", "—", "З'явиться після запуску каси", "₴"),
            ("Товарів у каталозі", str(product_count), "Усі позиції в базі даних", "▤"),
            ("Мало на складі", str(low_stock_count), "Залишок менше 5 одиниць", "⚠"),
        ]

        for column, data in enumerate(cards):
            card = self.create_stat_card(page, *data)
            card.grid(row=1, column=column, sticky="ew", padx=6, pady=5)

        lower = ctk.CTkFrame(page, fg_color="transparent")
        lower.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=(22, 0))
        lower.grid_columnconfigure((0, 1), weight=1)

        activity = ctk.CTkFrame(
            lower,
            fg_color=self.COLORS["surface"],
            corner_radius=15,
            border_width=1,
            border_color=self.COLORS["border"]
        )
        activity.grid(row=0, column=0, sticky="nsew", padx=6)

        ctk.CTkLabel(
            activity,
            text="Остання активність",
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=19, pady=(18, 5))

        ctk.CTkLabel(
            activity,
            text=f"У каталозі зараз {product_count} товарів.\\nТоварів із низьким залишком: {low_stock_count}.",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=12),
            justify="left"
        ).pack(anchor="w", padx=19, pady=(12, 22))

        quick = ctk.CTkFrame(
            lower,
            fg_color=self.COLORS["surface"],
            corner_radius=15,
            border_width=1,
            border_color=self.COLORS["border"]
        )
        quick.grid(row=0, column=1, sticky="nsew", padx=6)

        ctk.CTkLabel(
            quick,
            text="Швидкі дії",
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=19, pady=(18, 12))

        ctk.CTkButton(
            quick,
            text="＋  Перейти до каси",
            height=40,
            corner_radius=9,
            fg_color=self.COLORS["accent"],
            hover_color="#245BC2",
            command=lambda: self.show_page("cashier")
        ).pack(fill="x", padx=19, pady=5)

        ctk.CTkButton(
            quick,
            text="▤  Відкрити каталог товарів",
            height=40,
            corner_radius=9,
            fg_color="#EAF0FC",
            hover_color="#DCE7FA",
            text_color=self.COLORS["accent"],
            command=lambda: self.show_page("products")
        ).pack(fill="x", padx=19, pady=5)

    def build_products(self):
        """Відображає повноцінний каталог товарів."""
        products_page = ProductsPage(self.page_container, self.product_service, self.COLORS)
        products_page.grid(row=0, column=0, sticky="nsew")

    def build_placeholder(self, page_key):
        """Тимчасова сторінка для розділів, які реалізуємо пізніше."""
        title, _ = self.PAGE_TITLES[page_key]

        wrapper = ctk.CTkFrame(
            self.page_container,
            fg_color=self.COLORS["surface"],
            corner_radius=16,
            border_width=1,
            border_color=self.COLORS["border"]
        )
        wrapper.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(
            wrapper,
            text="✦",
            text_color=self.COLORS["accent"],
            font=ctk.CTkFont(size=42)
        ).pack(pady=(75, 12))

        ctk.CTkLabel(
            wrapper,
            text=title,
            text_color=self.COLORS["text"],
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(pady=5)

        ctk.CTkLabel(
            wrapper,
            text="Цей розділ готується до запуску.",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=13)
        ).pack(pady=5)

        ctk.CTkLabel(
            wrapper,
            text="Ми додамо сюди функціонал на наступних етапах розробки ShopDesk.",
            text_color=self.COLORS["muted"],
            font=ctk.CTkFont(size=11)
        ).pack(pady=(0, 25))


if __name__ == "__main__":
    app = ShopDeskApp()
    app.mainloop()
