import pygame
import sys
import random
import math

# ==================== НАСТРОЙКИ И ЦВЕТА ====================
WIDTH, HEIGHT = 1280, 720
FPS = 60

BG_COLOR = (14, 17, 26)
PANEL_COLOR = (22, 27, 40)
PANEL_BORDER = (45, 55, 80)
CARD_COLOR = (30, 37, 54)
CARD_HOVER = (40, 49, 71)
ACCENT_BLUE = (56, 189, 248)
ACCENT_GREEN = (52, 211, 153)
ACCENT_GOLD = (251, 191, 36)
ACCENT_PURPLE = (167, 139, 250)
ACCENT_RED = (248, 113, 113)
TEXT_MAIN = (241, 245, 249)
TEXT_MUTED = (148, 163, 184)

# ==================== БАЗА КОМПЛЕКТУЮЩИХ ====================
CATALOG = {
    "CPU": [
        {"name": "Celeron G5905", "price": 50, "power": 15, "hash": 0.0001, "watts": 58, "color": (100, 116, 139)},
        {"name": "Core i3-12100F", "price": 180, "power": 45, "hash": 0.0004, "watts": 89, "color": (56, 189, 248)},
        {"name": "Ryzen 5 5600X", "price": 450, "power": 95, "hash": 0.0009, "watts": 105, "color": (251, 146, 60)},
        {"name": "Core i7-13700K", "price": 1200, "power": 210, "hash": 0.0020, "watts": 190, "color": (129, 140, 248)},
        {"name": "Ryzen 9 7950X3D", "price": 2800, "power": 480, "hash": 0.0045, "watts": 170, "color": (244, 63, 94)},
    ],
    "GPU": [
        {"name": "GT 1030 2GB", "price": 80, "power": 25, "hash": 0.0005, "watts": 30, "color": (100, 116, 139)},
        {"name": "GTX 1660 Super", "price": 320, "power": 85, "hash": 0.0022, "watts": 125, "color": (52, 211, 153)},
        {"name": "RTX 3060 Ti", "price": 900, "power": 220, "hash": 0.0065, "watts": 200, "color": (56, 189, 248)},
        {"name": "RTX 4070 Ti", "price": 2400, "power": 520, "hash": 0.0160, "watts": 285, "color": (167, 139, 250)},
        {"name": "RTX 4090 OC", "price": 6500, "power": 1300, "hash": 0.0450, "watts": 450, "color": (251, 191, 36)},
    ],
    "RAM": [
        {"name": "4GB DDR4", "price": 35, "power": 10, "hash": 0.0000, "watts": 5, "color": (100, 116, 139)},
        {"name": "16GB DDR4 3200", "price": 120, "power": 40, "hash": 0.0000, "watts": 10, "color": (52, 211, 153)},
        {"name": "32GB DDR5 6000", "price": 380, "power": 110, "hash": 0.0000, "watts": 15, "color": (56, 189, 248)},
        {"name": "64GB DDR5 RGB", "price": 950, "power": 260, "hash": 0.0000, "watts": 25, "color": (167, 139, 250)},
    ],
    "PSU": [
        {"name": "400W Office", "price": 45, "power": 0, "hash": 0.0, "max_watts": 400, "color": (100, 116, 139)},
        {"name": "650W Bronze", "price": 150, "power": 0, "hash": 0.0, "max_watts": 650, "color": (251, 146, 60)},
        {"name": "850W Gold", "price": 350, "power": 0, "hash": 0.0, "max_watts": 850, "color": (251, 191, 36)},
        {"name": "1200W Platinum", "price": 800, "power": 0, "hash": 0.0, "max_watts": 1200, "color": (56, 189, 248)},
    ],
    "COOLING": [
        {"name": "Stock Cooler", "price": 20, "power": 5, "hash": 0.0, "watts": 5, "color": (100, 116, 139)},
        {"name": "Tower RGB", "price": 90, "power": 25, "hash": 0.0002, "watts": 10, "color": (52, 211, 153)},
        {"name": "AIO Liquid 360", "price": 300, "power": 80, "hash": 0.0008, "watts": 20, "color": (56, 189, 248)},
        {"name": "Custom Loop", "price": 900, "power": 200, "hash": 0.0025, "watts": 35, "color": (167, 139, 250)},
    ],
}

# ==================== ВСПОМОГАТЕЛЬНЫЕ КЛАССЫ ====================
class Button:
    def __init__(self, rect, text, color=CARD_COLOR, hover_color=CARD_HOVER, text_color=TEXT_MAIN, border_color=None, font=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.font = font

    def draw(self, surface, default_font):
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.rect.collidepoint(mouse_pos)
        bg = self.hover_color if is_hover else self.color
        pygame.draw.rect(surface, bg, self.rect, border_radius=10)
        if self.border_color:
            pygame.draw.rect(surface, self.border_color, self.rect, 2, border_radius=10)
        f = self.font or default_font
        txt_surf = f.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 1.0

    def update(self, dt):
        self.y -= 45 * dt
        self.life -= dt * 1.2

    def draw(self, surface, font):
        alpha = max(0, min(255, int(self.life * 255)))
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        surface.blit(surf, (self.x - surf.get_width() // 2, self.y))


class PCBuild:
    def __init__(self, name="Мой ПК"):
        self.name = name
        self.slots = {
            "CPU": CATALOG["CPU"][0],
            "GPU": None,
            "RAM": CATALOG["RAM"][0],
            "PSU": CATALOG["PSU"][0],
            "COOLING": CATALOG["COOLING"][0],
        }
        self.mode = "IDLE"  # IDLE, WORK, MINING
        self.level = 1

    def total_watts(self):
        return sum(part["watts"] for k, part in self.slots.items() if part and k != "PSU")

    def max_watts(self):
        return self.slots["PSU"]["max_watts"] if self.slots["PSU"] else 0

    def is_overloaded(self):
        return self.total_watts() > self.max_watts()

    def income_per_sec(self):
        if self.is_overloaded():
            return 0.0
        base = sum(part["power"] for part in self.slots.values() if part)
        return (base * 0.25) * (1 + (self.level - 1) * 0.25)

    def btc_per_sec(self):
        if self.is_overloaded():
            return 0.0
        base = sum(part["hash"] for part in self.slots.values() if part)
        return base * (1 + (self.level - 1) * 0.25)

    def sell_value(self):
        val = sum(part["price"] for part in self.slots.values() if part)
        return int(val * (1.25 + (self.level - 1) * 0.2))


# ==================== ОСНОВНАЯ ИГРА ====================
class PCSimulatorGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("PC Simulator PRO — Сборка ПК и Майнинг")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        # Шрифты
        self.font_xs = pygame.font.SysFont("Segoe UI", 13)
        self.font_sm = pygame.font.SysFont("Segoe UI", 16)
        self.font_md = pygame.font.SysFont("Segoe UI", 20, bold=True)
        self.font_lg = pygame.font.SysFont("Segoe UI", 28, bold=True)
        self.font_xl = pygame.font.SysFont("Segoe UI", 36, bold=True)

        # Игровые данные
        self.money = 300.0
        self.btc = 0.0
        self.btc_price = 64000.0
        self.btc_history = [64000.0] * 30
        self.btc_timer = 0.0

        self.active_tab = "WORKBENCH"  # WORKBENCH, SHOP, FARMS, MARKET
        self.selected_category = "GPU"

        self.pc = PCBuild("Стартовый ПК")
        self.inventory = []  # Купленные детали
        self.farms = []      # Готовые майнинг-фермы (dict)

        self.fan_angle = 0.0
        self.floating_texts = []
        self.notification = ""
        self.notif_timer = 0.0

        self.setup_ui()

    def setup_ui(self):
        self.tab_buttons = [
            ("WORKBENCH", Button((20, 75, 190, 44), "Сборка ПК", font=self.font_md)),
            ("SHOP", Button((220, 75, 190, 44), "Магазин деталей", font=self.font_md)),
            ("FARMS", Button((420, 75, 190, 44), "Майнинг-фермы", font=self.font_md)),
            ("MARKET", Button((620, 75, 190, 44), "Криптобиржа", font=self.font_md)),
        ]

    def notify(self, text):
        self.notification = text
        self.notif_timer = 3.0

    def spawn_float(self, x, y, text, color):
        self.floating_texts.append(FloatingText(x, y, text, color))

    def get_farm_btc_per_sec(self):
        return sum(f["hash"] for f in self.farms)

    def get_farm_money_cost(self):
        return sum(f["power_cost"] for f in self.farms)

    def update(self, dt):
        self.fan_angle = (self.fan_angle + dt * 360) % 360

        # Уведомления
        if self.notif_timer > 0:
            self.notif_timer -= dt

        # Всплывающий текст
        for ft in self.floating_texts[:]:
            ft.update(dt)
            if ft.life <= 0:
                self.floating_texts.remove(ft)

        # Колебание курса BTC
        self.btc_timer += dt
        if self.btc_timer >= 2.0:
            self.btc_timer = 0.0
            change = random.uniform(-0.045, 0.05)
            self.btc_price = max(18000.0, min(180000.0, self.btc_price * (1 + change)))
            self.btc_history.append(self.btc_price)
            if len(self.btc_history) > 30:
                self.btc_history.pop(0)

        # Пассивный доход от текущего ПК
        if self.pc.mode == "WORK" and not self.pc.is_overloaded():
            self.money += self.pc.income_per_sec() * dt
        elif self.pc.mode == "MINING" and not self.pc.is_overloaded():
            self.btc += self.pc.btc_per_sec() * dt

        # Пассивный доход от майнинг-ферм
        self.btc += self.get_farm_btc_per_sec() * dt
        self.money = max(0.0, self.money - self.get_farm_money_cost() * dt)

    def draw_header(self):
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 0, WIDTH, 62))
        pygame.draw.line(self.screen, PANEL_BORDER, (0, 62), (WIDTH, 62), 2)

        title = self.font_lg.render("PC SIMULATOR", True, ACCENT_BLUE)
        self.screen.blit(title, (24, 14))

        # Баланс $
        money_surf = self.font_md.render(f"Баланс: ${self.money:,.2f}", True, ACCENT_GREEN)
        self.screen.blit(money_surf, (WIDTH - 620, 18))

        # Баланс BTC
        btc_surf = self.font_md.render(f"BTC: {self.btc:.6f}", True, ACCENT_GOLD)
        self.screen.blit(btc_surf, (WIDTH - 360, 18))

        # Курс BTC
        price_surf = self.font_sm.render(f"1 BTC = ${self.btc_price:,.0f}", True, TEXT_MUTED)
        self.screen.blit(price_surf, (WIDTH - 165, 22))

        # Вкладки
        for tab_id, btn in self.tab_buttons:
            if tab_id == self.active_tab:
                btn.color = (37, 99, 235)
                btn.border_color = ACCENT_BLUE
            else:
                btn.color = CARD_COLOR
                btn.border_color = PANEL_BORDER
            btn.draw(self.screen, self.font_md)

    def draw_fan(self, cx, cy, radius, color=ACCENT_BLUE):
        pygame.draw.circle(self.screen, (20, 24, 34), (cx, cy), radius)
        pygame.draw.circle(self.screen, color, (cx, cy), radius, 2)
        if not self.pc.is_overloaded() and self.pc.mode != "IDLE":
            angle = self.fan_angle
        else:
            angle = 0
        for i in range(4):
            a = math.radians(angle + i * 90)
            x2 = cx + math.cos(a) * (radius - 4)
            y2 = cy + math.sin(a) * (radius - 4)
            pygame.draw.line(self.screen, color, (cx, cy), (x2, y2), 4)
        pygame.draw.circle(self.screen, TEXT_MAIN, (cx, cy), 4)

    def draw_workbench(self):
        # Левая панель — визуальный корпус ПК
        case_rect = pygame.Rect(20, 135, 500, 560)
        pygame.draw.rect(self.screen, PANEL_COLOR, case_rect, border_radius=16)
        pygame.draw.rect(self.screen, PANEL_BORDER, case_rect, 2, border_radius=16)

        # Заголовок корпуса
        lbl = self.font_md.render(f"{self.pc.name}  (Ур. {self.pc.level})", True, TEXT_MAIN)
        self.screen.blit(lbl, (42, 152))

        # Внутренняя часть (материнская плата)
        mobo = pygame.Rect(50, 195, 440, 390)
        pygame.draw.rect(self.screen, (18, 22, 32), mobo, border_radius=12)
        pygame.draw.rect(self.screen, (55, 65, 95), mobo, 2, border_radius=12)

        # Вентиляторы корпуса
        self.draw_fan(435, 250, 28, ACCENT_PURPLE)
        self.draw_fan(435, 325, 28, ACCENT_BLUE)
        self.draw_fan(435, 400, 28, ACCENT_GREEN)

        # Слот CPU / Охлаждение
        cpu_rect = pygame.Rect(105, 230, 110, 110)
        cool_color = self.pc.slots["COOLING"]["color"] if self.pc.slots["COOLING"] else (60, 60, 70)
        pygame.draw.rect(self.screen, (30, 35, 50), cpu_rect, border_radius=10)
        pygame.draw.rect(self.screen, cool_color, cpu_rect, 3, border_radius=10)
        self.draw_fan(cpu_rect.centerx, cpu_rect.centery, 34, cool_color)
        cpu_txt = self.font_xs.render("CPU + COOL", True, TEXT_MUTED)
        self.screen.blit(cpu_txt, (cpu_rect.x + 18, cpu_rect.bottom + 4))

        # Слот RAM
        for i in range(2):
            ram_rect = pygame.Rect(245 + i * 28, 225, 20, 115)
            r_color = self.pc.slots["RAM"]["color"] if self.pc.slots["RAM"] else (50, 55, 70)
            pygame.draw.rect(self.screen, r_color, ram_rect, border_radius=4)
        self.screen.blit(self.font_xs.render("RAM", True, TEXT_MUTED), (255, 345))

        # Слот GPU
        gpu_rect = pygame.Rect(85, 390, 290, 68)
        if self.pc.slots["GPU"]:
            g_color = self.pc.slots["GPU"]["color"]
            pygame.draw.rect(self.screen, (32, 38, 55), gpu_rect, border_radius=8)
            pygame.draw.rect(self.screen, g_color, gpu_rect, 3, border_radius=8)
            self.draw_fan(gpu_rect.x + 55, gpu_rect.centery, 22, g_color)
            self.draw_fan(gpu_rect.x + 125, gpu_rect.centery, 22, g_color)
            g_name = self.font_sm.render(self.pc.slots["GPU"]["name"], True, TEXT_MAIN)
            self.screen.blit(g_name, (gpu_rect.x + 160, gpu_rect.centery - 10))
        else:
            pygame.draw.rect(self.screen, (25, 28, 38), gpu_rect, border_radius=8)
            pygame.draw.rect(self.screen, (70, 75, 90), gpu_rect, 2, border_radius=8)
            self.screen.blit(self.font_sm.render("Слот GPU пуст", True, TEXT_MUTED), (gpu_rect.x + 85, gpu_rect.centery - 10))

        # Слот PSU (внизу)
        psu_rect = pygame.Rect(70, 505, 390, 60)
        p_color = self.pc.slots["PSU"]["color"] if self.pc.slots["PSU"] else (70, 75, 90)
        pygame.draw.rect(self.screen, (26, 30, 42), psu_rect, border_radius=8)
        pygame.draw.rect(self.screen, p_color, psu_rect, 2, border_radius=8)
        p_text = f"БП: {self.pc.slots['PSU']['name']} ({self.pc.total_watts()}W / {self.pc.max_watts()}W)"
        w_color = ACCENT_RED if self.pc.is_overloaded() else TEXT_MAIN
        self.screen.blit(self.font_sm.render(p_text, True, w_color), (psu_rect.x + 20, psu_rect.centery - 10))

        # Кнопка кликера под корпусом
        self.click_btn = Button((50, 605, 440, 65), "РАБОТАТЬ НА ПК (+заработок за клик)", (30, 100, 75), (38, 130, 95), TEXT_MAIN, ACCENT_GREEN, self.font_md)
        self.click_btn.draw(self.screen, self.font_md)

        # Правая панель — Статистика, режимы и прокачка
        info_rect = pygame.Rect(540, 135, 360, 560)
        pygame.draw.rect(self.screen, PANEL_COLOR, info_rect, border_radius=16)
        pygame.draw.rect(self.screen, PANEL_BORDER, info_rect, 2, border_radius=16)

        self.screen.blit(self.font_md.render("Характеристики сборки", True, ACCENT_BLUE), (562, 154))

        y = 200
        for slot_name in ["CPU", "GPU", "RAM", "PSU", "COOLING"]:
            part = self.pc.slots[slot_name]
            name = part["name"] if part else "Не установлено"
            color = part["color"] if part else TEXT_MUTED
            self.screen.blit(self.font_sm.render(f"{slot_name}:", True, TEXT_MUTED), (562, y))
            self.screen.blit(self.font_sm.render(name, True, color), (650, y))
            y += 30

        pygame.draw.line(self.screen, PANEL_BORDER, (560, 360), (880, 360), 1)

        if self.pc.is_overloaded():
            warn = self.font_sm.render("ПЕРЕГРУЗКА БП! Купи мощнее БП!", True, ACCENT_RED)
            self.screen.blit(warn, (562, 375))
        else:
            self.screen.blit(self.font_sm.render(f"Доход (Работа): ${self.pc.income_per_sec():.2f}/сек", True, ACCENT_GREEN), (562, 375))
            self.screen.blit(self.font_sm.render(f"Майнинг (BTC): {self.pc.btc_per_sec():.6f}/сек", True, ACCENT_GOLD), (562, 402))

        # Кнопки режимов
        self.btn_mode_work = Button((560, 440, 155, 42), "Режим: Работа",
                                    (20, 83, 60) if self.pc.mode == "WORK" else CARD_COLOR,
                                    (28, 110, 80), TEXT_MAIN, ACCENT_GREEN if self.pc.mode == "WORK" else PANEL_BORDER, self.font_sm)
        self.btn_mode_mine = Button((725, 440, 155, 42), "Режим: Майнинг",
                                    (92, 68, 12) if self.pc.mode == "MINING" else CARD_COLOR,
                                    (120, 90, 18), TEXT_MAIN, ACCENT_GOLD if self.pc.mode == "MINING" else PANEL_BORDER, self.font_sm)
        self.btn_mode_work.draw(self.screen, self.font_sm)
        self.btn_mode_mine.draw(self.screen, self.font_sm)

        # Прокачка уровня ПК
        upg_cost = int(200 * (1.8 ** (self.pc.level - 1)))
        self.btn_upgrade_pc = Button((560, 500, 320, 48), f"Прокачать ПК ({upg_cost}$)",
                                     (55, 48, 107), (75, 65, 140), TEXT_MAIN, ACCENT_PURPLE, self.font_md)
        self.btn_upgrade_pc.draw(self.screen, self.font_md)

        # Продать ПК
        sell_price = self.pc.sell_value()
        self.btn_sell_pc = Button((560, 565, 320, 48), f"Продать ПК (+${sell_price})",
                                  (69, 26, 32), (99, 36, 44), TEXT_MAIN, ACCENT_RED, self.font_md)
        self.btn_sell_pc.draw(self.screen, self.font_md)

        hint = self.font_xs.render("Продажа сбрасывает сборку в базовый ПК с прибылью!", True, TEXT_MUTED)
        self.screen.blit(hint, (562, 625))

        # Третья панель — Инвентарь
        inv_rect = pygame.Rect(920, 135, 340, 560)
        pygame.draw.rect(self.screen, PANEL_COLOR, inv_rect, border_radius=16)
        pygame.draw.rect(self.screen, PANEL_BORDER, inv_rect, 2, border_radius=16)
        self.screen.blit(self.font_md.render(f"Инвентарь ({len(self.inventory)})", True, ACCENT_PURPLE), (940, 154))

        self.inv_buttons = []
        iy = 198
        if not self.inventory:
            self.screen.blit(self.font_sm.render("Пусто. Купи детали", True, TEXT_MUTED), (940, 210))
            self.screen.blit(self.font_sm.render("во вкладке «Магазин».", True, TEXT_MUTED), (940, 232))
        else:
            for idx, item in enumerate(self.inventory[:8]):
                cat, part = item["cat"], item["part"]
                btn = Button((935, iy, 310, 52), f"[{cat}] {part['name']} — Уст.",
                             CARD_COLOR, CARD_HOVER, TEXT_MAIN, part["color"], self.font_sm)
                btn.draw(self.screen, self.font_sm)
                self.inv_buttons.append((idx, btn))
                iy += 59

    def draw_shop(self):
        # Выбор категории
        self.cat_buttons = []
        cx = 20
        for cat in ["CPU", "GPU", "RAM", "PSU", "COOLING"]:
            is_sel = cat == self.selected_category
            btn = Button((cx, 138, 160, 42), cat,
                         (37, 99, 235) if is_sel else CARD_COLOR,
                         CARD_HOVER, TEXT_MAIN, ACCENT_BLUE if is_sel else PANEL_BORDER, self.font_md)
            btn.draw(self.screen, self.font_md)
            self.cat_buttons.append((cat, btn))
            cx += 172

        # Список товаров
        self.shop_buy_buttons = []
        y = 200
        for idx, part in enumerate(CATALOG[self.selected_category]):
            card = pygame.Rect(20, y, 1240, 82)
            pygame.draw.rect(self.screen, PANEL_COLOR, card, border_radius=12)
            pygame.draw.rect(self.screen, part["color"], card, 2, border_radius=12)

            self.screen.blit(self.font_md.render(part["name"], True, TEXT_MAIN), (44, y + 14))
            stats = f"Мощность: +{part['power']}  |  Майнинг: +{part['hash']:.4f} BTC/с"
            if "max_watts" in part:
                stats = f"Максимальная нагрузка: {part['max_watts']}W"
            else:
                stats += f"  |  Потребление: {part['watts']}W"
            self.screen.blit(self.font_sm.render(stats, True, TEXT_MUTED), (44, y + 46))

            can_buy = self.money >= part["price"]
            btn = Button((1030, y + 18, 200, 46), f"Купить ${part['price']}",
                         (20, 83, 60) if can_buy else (45, 45, 55),
                         (28, 115, 82) if can_buy else (55, 55, 65),
                         TEXT_MAIN if can_buy else TEXT_MUTED,
                         ACCENT_GREEN if can_buy else PANEL_BORDER, self.font_md)
            btn.draw(self.screen, self.font_md)
            self.shop_buy_buttons.append((part, btn))
            y += 96

    def draw_farms(self):
        # Верхняя статистика
        stat_rect = pygame.Rect(20, 138, 1240, 72)
        pygame.draw.rect(self.screen, PANEL_COLOR, stat_rect, border_radius=12)
        pygame.draw.rect(self.screen, PANEL_BORDER, stat_rect, 2, border_radius=12)
        self.screen.blit(self.font_md.render(f"Активных ферм: {len(self.farms)}", True, TEXT_MAIN), (44, 160))
        self.screen.blit(self.font_md.render(f"Добыча: {self.get_farm_btc_per_sec():.5f} BTC/сек", True, ACCENT_GOLD), (350, 160))
        self.screen.blit(self.font_md.render(f"Свет: -${self.get_farm_money_cost():.2f}/сек", True, ACCENT_RED), (780, 160))

        # Магазин ферм
        farm_offers = [
            {"name": "Домашний Риг (4x GTX 1660S)", "price": 1200, "hash": 0.00018, "power_cost": 1.2, "color": ACCENT_GREEN},
            {"name": "Профи Риг (6x RTX 3060 Ti)", "price": 4500, "hash": 0.00080, "power_cost": 3.5, "color": ACCENT_BLUE},
            {"name": "Стойка ASIC S19 Pro", "price": 14000, "hash": 0.00280, "power_cost": 9.0, "color": ACCENT_PURPLE},
            {"name": "Дата-центр (8x RTX 4090)", "price": 45000, "hash": 0.01100, "power_cost": 22.0, "color": ACCENT_GOLD},
        ]

        self.farm_buy_buttons = []
        y = 230
        for offer in farm_offers:
            card = pygame.Rect(20, y, 1240, 100)
            pygame.draw.rect(self.screen, PANEL_COLOR, card, border_radius=12)
            pygame.draw.rect(self.screen, offer["color"], card, 2, border_radius=12)

            self.screen.blit(self.font_md.render(offer["name"], True, TEXT_MAIN), (44, y + 18))
            info = f"Доход: +{offer['hash']:.5f} BTC/сек   |   Счёт за свет: -${offer['power_cost']:.2f}/сек"
            self.screen.blit(self.font_sm.render(info, True, TEXT_MUTED), (44, y + 54))

            can_buy = self.money >= offer["price"]
            btn = Button((990, y + 25, 240, 50), f"Купить ${offer['price']:,}",
                         (92, 68, 12) if can_buy else (45, 45, 55),
                         (120, 90, 18) if can_buy else (55, 55, 65),
                         TEXT_MAIN if can_buy else TEXT_MUTED,
                         ACCENT_GOLD if can_buy else PANEL_BORDER, self.font_md)
            btn.draw(self.screen, self.font_md)
            self.farm_buy_buttons.append((offer, btn))
            y += 116

    def draw_market(self):
        # График курса BTC
        chart_rect = pygame.Rect(20, 138, 1240, 340)
        pygame.draw.rect(self.screen, PANEL_COLOR, chart_rect, border_radius=16)
        pygame.draw.rect(self.screen, PANEL_BORDER, chart_rect, 2, border_radius=16)

        self.screen.blit(self.font_lg.render(f"Курс Bitcoin: ${self.btc_price:,.2f}", True, ACCENT_GOLD), (44, 158))

        min_p = min(self.btc_history) * 0.95
        max_p = max(self.btc_history) * 1.05
        points = []
        for i, p in enumerate(self.btc_history):
            x = 60 + i * (1160 / (len(self.btc_history) - 1))
            y = 440 - ((p - min_p) / max(1, (max_p - min_p))) * 220
            points.append((x, y))

        if len(points) >= 2:
            pygame.draw.lines(self.screen, ACCENT_GOLD, False, points, 4)
            for pt in points:
                pygame.draw.circle(self.screen, TEXT_MAIN, (int(pt[0]), int(pt[1])), 3)

        # Кнопки торговли
        self.btn_sell_btc_all = Button((20, 505, 400, 75), f"Продать ВСЕ BTC (+${self.btc * self.btc_price:,.2f})",
                                       (20, 83, 60), (28, 115, 82), TEXT_MAIN, ACCENT_GREEN, self.font_md)
        self.btn_sell_btc_half = Button((440, 505, 400, 75), "Продать 50% BTC",
                                        (30, 58, 138), (37, 99, 235), TEXT_MAIN, ACCENT_BLUE, self.font_md)
        self.btn_buy_btc_100 = Button((860, 505, 400, 75), "Купить BTC на $1,000",
                                      (92, 68, 12), (120, 90, 18), TEXT_MAIN, ACCENT_GOLD, self.font_md)

        self.btn_sell_btc_all.draw(self.screen, self.font_md)
        self.btn_sell_btc_half.draw(self.screen, self.font_md)
        self.btn_buy_btc_100.draw(self.screen, self.font_md)

    def handle_click(self, event):
        # Вкладки
        for tab_id, btn in self.tab_buttons:
            if btn.clicked(event):
                self.active_tab = tab_id
                return

        if self.active_tab == "WORKBENCH":
            if self.click_btn.clicked(event):
                gain = max(2.0, self.pc.income_per_sec() * 0.65)
                self.money += gain
                self.spawn_float(event.pos[0], event.pos[1] - 20, f"+${gain:.1f}", ACCENT_GREEN)
            elif self.btn_mode_work.clicked(event):
                self.pc.mode = "WORK"
                self.notify("ПК переведён в режим работы (заработок $)")
            elif self.btn_mode_mine.clicked(event):
                self.pc.mode = "MINING"
                self.notify("ПК переведён в режим майнинга (добыча BTC)")
            elif self.btn_upgrade_pc.clicked(event):
                cost = int(200 * (1.8 ** (self.pc.level - 1)))
                if self.money >= cost:
                    self.money -= cost
                    self.pc.level += 1
                    self.notify(f"ПК прокачан до уровня {self.pc.level}!")
                else:
                    self.notify("Недостаточно денег для прокачки!")
            elif self.btn_sell_pc.clicked(event):
                val = self.pc.sell_value()
                self.money += val
                self.pc = PCBuild("Новый ПК")
                self.notify(f"ПК продан за ${val}! Начинаем новую сборку.")
            else:
                for idx, btn in self.inv_buttons:
                    if btn.clicked(event):
                        item = self.inventory.pop(idx)
                        cat = item["cat"]
                        old = self.pc.slots[cat]
                        self.pc.slots[cat] = item["part"]
                        if old:
                            self.inventory.append({"cat": cat, "part": old})
                        self.notify(f"Установлено: {item['part']['name']}")
                        break

        elif self.active_tab == "SHOP":
            for cat, btn in self.cat_buttons:
                if btn.clicked(event):
                    self.selected_category = cat
                    return
            for part, btn in self.shop_buy_buttons:
                if btn.clicked(event):
                    if self.money >= part["price"]:
                        self.money -= part["price"]
                        self.inventory.append({"cat": self.selected_category, "part": part})
                        self.notify(f"Куплено в инвентарь: {part['name']}")
                    else:
                        self.notify("Недостаточно денег!")
                    return

        elif self.active_tab == "FARMS":
            for offer, btn in self.farm_buy_buttons:
                if btn.clicked(event):
                    if self.money >= offer["price"]:
                        self.money -= offer["price"]
                        self.farms.append(offer)
                        self.notify(f"Куплена ферма: {offer['name']}")
                    else:
                        self.notify("Недостаточно денег!")
                    return

        elif self.active_tab == "MARKET":
            if self.btn_sell_btc_all.clicked(event) and self.btc > 0:
                val = self.btc * self.btc_price
                self.money += val
                self.btc = 0.0
                self.notify(f"Продано BTC на ${val:,.2f}")
            elif self.btn_sell_btc_half.clicked(event) and self.btc > 0:
                half = self.btc * 0.5
                val = half * self.btc_price
                self.money += val
                self.btc -= half
                self.notify(f"Продано 50% BTC на ${val:,.2f}")
            elif self.btn_buy_btc_100.clicked(event):
                if self.money >= 1000:
                    self.money -= 1000
                    self.btc += 1000 / self.btc_price
                    self.notify("Куплено BTC на $1,000")
                else:
                    self.notify("Нужно минимум $1,000!")

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                self.handle_click(event)

            self.update(dt)

            self.screen.fill(BG_COLOR)
            self.draw_header()

            if self.active_tab == "WORKBENCH":
                self.draw_workbench()
            elif self.active_tab == "SHOP":
                self.draw_shop()
            elif self.active_tab == "FARMS":
                self.draw_farms()
            elif self.active_tab == "MARKET":
                self.draw_market()

            # Всплывающий текст
            for ft in self.floating_texts:
                ft.draw(self.screen, self.font_md)

            # Уведомление снизу
            if self.notif_timer > 0:
                n_surf = self.font_md.render(self.notification, True, TEXT_MAIN)
                n_rect = pygame.Rect(WIDTH // 2 - n_surf.get_width() // 2 - 20, HEIGHT - 52, n_surf.get_width() + 40, 38)
                pygame.draw.rect(self.screen, (30, 41, 59), n_rect, border_radius=10)
                pygame.draw.rect(self.screen, ACCENT_BLUE, n_rect, 2, border_radius=10)
                self.screen.blit(n_surf, (n_rect.x + 20, n_rect.y + 6))

            pygame.display.flip()


if __name__ == "__main__":
    PCSimulatorGame().run()
