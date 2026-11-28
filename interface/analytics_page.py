import customtkinter as ctk


class AnalyticsPage(ctk.CTkFrame):
    """Підсумкова аналітика продажів за весь час і останні 7 днів."""

    def __init__(self, master, sales_service, colors):
        super().__init__(master, fg_color="transparent")
        self.sales_service = sales_service
        self.colors = colors
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.build()

    def build(self):
        data = self.sales_service.analytics()
        cards = [
            ("Загальний дохід", f'{data["total_revenue"]:.2f} ₴'),
            ("Кількість продажів", str(data["sales_count"])),
            ("Середній чек", f'{data["average_check"]:.2f} ₴')
        ]
        for column, (title, value) in enumerate(cards):
            card = ctk.CTkFrame(
                self, fg_color=self.colors["surface"], corner_radius=13,
                border_width=1, border_color=self.colors["border"]
            )
            card.grid(row=0, column=column, sticky="ew", padx=5, pady=(0, 12))
            ctk.CTkLabel(
                card, text=title, text_color=self.colors["muted"]
            ).pack(anchor="w", padx=14, pady=(13, 4))
            ctk.CTkLabel(
                card, text=value, font=ctk.CTkFont(size=21, weight="bold"),
                text_color=self.colors["text"]
            ).pack(anchor="w", padx=14, pady=(0, 13))

        chart_card = ctk.CTkFrame(
            self, fg_color=self.colors["surface"], corner_radius=13,
            border_width=1, border_color=self.colors["border"]
        )
        chart_card.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5)
        ctk.CTkLabel(
            chart_card, text="Дохід за останні 7 днів",
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=16, pady=(15, 10))
        max_revenue = max((day["revenue"] for day in data["days"]), default=0) or 1
        for day in data["days"]:
            line = ctk.CTkFrame(chart_card, fg_color="transparent")
            line.pack(fill="x", padx=16, pady=6)
            ctk.CTkLabel(line, text=day["day"], width=95, anchor="w").pack(side="left")
            bar = ctk.CTkProgressBar(line, height=13)
            bar.pack(side="left", fill="x", expand=True, padx=8)
            bar.set(day["revenue"] / max_revenue)
            ctk.CTkLabel(
                line, text=f'{day["revenue"]:.2f} ₴', width=95, anchor="e"
            ).pack(side="right")

        top_card = ctk.CTkFrame(
            self, fg_color=self.colors["surface"], corner_radius=13,
            border_width=1, border_color=self.colors["border"]
        )
        top_card.grid(row=1, column=2, sticky="nsew", padx=5)
        ctk.CTkLabel(
            top_card, text="Популярні товари",
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        if not data["top_products"]:
            ctk.CTkLabel(
                top_card, text="Дані з'являться після перших продажів.",
                text_color=self.colors["muted"], wraplength=200
            ).pack(anchor="w", padx=15, pady=10)
        for item in data["top_products"]:
            ctk.CTkLabel(
                top_card,
                text=f'{item["product_name"]}\nПродано: {item["quantity"]} шт.',
                justify="left", anchor="w"
            ).pack(fill="x", padx=15, pady=7)
