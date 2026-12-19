import array
import json
import random
import sys
from pathlib import Path

import pygame

W, H, GROUND = 800, 400, 320
SAVE = Path(__file__).with_name("save.json")

# (ном, нарх, ранг)
HEROES = [("Харгӯш", 0, (238, 238, 242)), ("Гурба", 50, (150, 150, 165)),
          ("Рӯбоҳ", 120, (240, 130, 40)), ("Хирс", 250, (150, 95, 55)),
          ("Панда", 500, (250, 250, 250)), ("Динозавр", 1000, (70, 175, 90))]
MAPS = [("Кӯҳ", 0), ("Биёбон", 150), ("Барф", 400)]
ROAD_COLORS = [((255, 214, 170), (100, 160, 90)), ((150, 210, 245), (225, 180, 105)),
               ((190, 205, 235), (240, 246, 255))]
LEVELS = [("Осон", 280), ("Миёна", 330), ("Душвор", 420)]

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption("Харгӯши кӯҳӣ")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial,dejavusans", 22)
big = pygame.font.SysFont("arial,dejavusans", 44, bold=True)
buttons = []

data = {"coins": 0, "record": 0, "level": 1, "hero": 0, "road": 0,
        "heroes": [0], "maps": [0], "music": True}
try:
    data.update(json.loads(SAVE.read_text()))
except (OSError, ValueError):
    pass


def save():
    try:
        SAVE.write_text(json.dumps(data))
    except OSError:
        pass


def start_music():
    """music.mp3 дар ҳамин ҷузвдон бошад, онро мемонад, вагарна оҳанги худӣ."""
    stop_music()
    try:
        own = Path(__file__).with_name("music.mp3")
        if own.exists():
            pygame.mixer.music.load(str(own))
            pygame.mixer.music.play(-1)
            return
        rate, _, channels = pygame.mixer.get_init()
        notes = [392, 440, 523, 440, 587, 523, 440, 0, 330, 392, 440, 523, 494, 392, 440, 0]
        wave = array.array("h")
        for freq in notes:
            n = int(rate * 0.22)
            for i in range(n):
                v = 0
                if freq:
                    v = int((1800 if (i * freq * 2 // rate) % 2 else -1800) * (1 - i / n))
                wave.extend([v] * channels)
        pygame.mixer.Sound(buffer=wave.tobytes()).play(-1)
    except (pygame.error, TypeError):
        print("Садо кор накард")


coin_snd = None


def make_coin_sound():
    global coin_snd
    try:
        rate, _, channels = pygame.mixer.get_init()
        wave = array.array("h")
        for freq, length in ((988, 0.07), (1319, 0.16)):
            n = int(rate * length)
            for i in range(n):
                v = int((4000 if (i * freq * 2 // rate) % 2 else -4000) * (1 - i / n))
                wave.extend([v] * channels)
        coin_snd = pygame.mixer.Sound(buffer=wave.tobytes())
    except (pygame.error, TypeError):
        pass


def stop_music():
    if pygame.mixer.get_init():
        pygame.mixer.stop()
        pygame.mixer.music.stop()


def text(msg, x, y, f=font, color=(40, 30, 60)):
    img = f.render(msg, True, color)
    screen.blit(img, img.get_rect(center=(x, y)))


def button(x, y, w, h, label, action, color=(255, 250, 240)):
    r = pygame.Rect(0, 0, w, h)
    r.center = (x, y)
    pygame.draw.rect(screen, color, r, border_radius=12)
    pygame.draw.rect(screen, (90, 70, 110), r, 3, border_radius=12)
    text(label, x, y)
    buttons.append((r, action))


def draw_hero(kind, x, feet, duck=False, step=8):
    color = HEROES[kind][2]
    s = pygame.Surface((90, 100), pygame.SRCALPHA)
    dark = (50, 45, 60)
    ear = dark if kind == 4 else color
    pygame.draw.line(s, dark, (30, 82), (30 - step, 98), 7)
    pygame.draw.line(s, dark, (56, 82), (56 + step, 98), 7)
    if kind == 0:    # харгӯш
        pygame.draw.ellipse(s, ear, (52, 8, 10, 40))
        pygame.draw.ellipse(s, ear, (68, 10, 10, 38))
        pygame.draw.circle(s, color, (12, 68), 9)
    elif kind in (1, 2):    # гурба, рӯбоҳ
        for ex in (52, 70):
            pygame.draw.polygon(s, ear, [(ex, 44), (ex + 5, 24), (ex + 15, 42)])
        if kind == 1:
            pygame.draw.lines(s, color, False, [(18, 72), (6, 62), (8, 38)], 8)
        else:
            pygame.draw.ellipse(s, color, (0, 54, 32, 20))
            pygame.draw.circle(s, (255, 255, 255), (6, 64), 7)
    elif kind == 5:    # динозавр
        pygame.draw.polygon(s, color, [(26, 58), (0, 46), (24, 84)])
        for px in (18, 30, 42):
            pygame.draw.polygon(s, (245, 150, 40), [(px, 62), (px + 8, 40), (px + 16, 60)])
    else:    # хирс, панда
        pygame.draw.circle(s, ear, (54, 38), 9)
        pygame.draw.circle(s, ear, (80, 38), 9)
    pygame.draw.ellipse(s, color, (12, 52, 60, 38))
    pygame.draw.circle(s, color, (68, 52), 19)
    if kind == 5:
        pygame.draw.ellipse(s, color, (64, 45, 26, 20))
    if kind == 4:
        pygame.draw.circle(s, dark, (74, 48), 8)
        pygame.draw.circle(s, (255, 255, 255), (75, 47), 3)
    else:
        pygame.draw.circle(s, dark, (75, 48), 3)
    pygame.draw.circle(s, dark, (86, 56), 3)
    if duck:
        s = pygame.transform.scale(s, (90, 55))
    screen.blit(s, (x, feet - s.get_height()))


def background(offset):
    road = data["road"]
    sky, land = ROAD_COLORS[road]
    screen.fill(sky)
    for i in range(-1, 5):
        x = i * 260 - (offset * 0.2) % 260
        if road == 1:
            pygame.draw.ellipse(screen, (240, 200, 130), (x, 250, 330, 160))
        else:
            pygame.draw.polygon(screen, (150, 120, 170), [(x, GROUND), (x + 160, 130), (x + 320, GROUND)])
    pygame.draw.rect(screen, land, (0, GROUND, W, H - GROUND))


def draw_obstacle(r, road=None):
    road = data["road"] if road is None else road
    if road == 1:    # кактус
        green = (40, 125, 70)
        pygame.draw.rect(screen, green, (r.centerx - 7, r.top, 14, r.h), border_radius=7)
        for x, y in ((r.left, r.top + 8), (r.right - 9, r.top + 16)):
            pygame.draw.rect(screen, green, (x, y, 9, 22), border_radius=4)
            pygame.draw.rect(screen, green, (min(x, r.centerx), y + 15, abs(x - r.centerx) + 7, 8))
    elif road == 2:    # ях
        pygame.draw.rect(screen, (120, 190, 235), r, border_radius=6)
        pygame.draw.line(screen, (255, 255, 255), (r.x + 7, r.y + 7), (r.x + 7, r.bottom - 10), 4)
    else:    # санг
        pygame.draw.polygon(screen, (110, 95, 90), [r.bottomleft, (r.centerx, r.top), r.bottomright])


def new_game():
    return {"y": GROUND, "vy": 0, "rocks": [], "birds": [], "coins": [], "duck": False,
            "wait": 1.0, "coin_wait": 1.5, "speed": LEVELS[data["level"]][1],
            "dist": 0, "time": 0, "got": 0, "over": False}


def update(g, dt, duck):
    g["time"] += dt
    score = int(g["dist"] / 20)
    g["speed"] += (7 + data["level"] * 3) * dt
    move = round(g["speed"] * dt)
    g["dist"] += move
    g["duck"] = duck and g["y"] >= GROUND
    g["vy"] += (4000 if duck else 2200) * dt
    g["y"] = min(g["y"] + g["vy"] * dt, GROUND)
    if g["y"] == GROUND:
        g["vy"] = 0

    g["wait"] -= dt
    if g["wait"] <= 0:
        if score > 60 and random.random() < 0.35:
            # паррандаи паст (хам шавед) ё баланд (наҷаҳед)
            top = random.choice([GROUND - 62, GROUND - 130])
            g["birds"].append(pygame.Rect(W, top, 46, 22))
        else:
            h = random.randint(30, 60)
            g["rocks"].append(pygame.Rect(W, GROUND - h, random.randint(30, 55), h))
        g["wait"] = random.uniform(max(0.85, 1.3 - score / 1500), max(1.15, 2.0 - score / 700))
    g["coin_wait"] -= dt
    if g["coin_wait"] <= 0:
        y = random.choice([GROUND - 30, GROUND - 100])
        g["coins"] += [pygame.Rect(W + i * 34, y, 22, 22) for i in range(3)]
        g["coin_wait"] = random.uniform(2, 3.5)

    h = 30 if g["duck"] else 55
    hero = pygame.Rect(82, int(g["y"]) - h, 50, h)
    for r in g["rocks"] + g["birds"] + g["coins"]:
        r.x -= move
    for c in g["coins"][:]:
        if hero.colliderect(c):
            g["coins"].remove(c)
            g["got"] += 1
            if coin_snd:
                coin_snd.play()
            data["coins"] += 1
    if any(hero.colliderect(r.inflate(-10, -6)) for r in g["rocks"] + g["birds"]):
        g["over"] = True
        g["score"], g["prev"] = score, data["record"]
        g["new_record"] = score > data["record"]
        data["record"] = max(data["record"], score)
        save()
    for key in ("rocks", "birds", "coins"):
        g[key] = [r for r in g[key] if r.right > 0]


def draw_game(g):
    background(g["dist"])
    for r in g["rocks"]:
        draw_obstacle(r)
    for b in g["birds"]:
        wing = -18 if int(g["time"] * 8) % 2 else 18
        pygame.draw.ellipse(screen, (60, 50, 90), b)
        pygame.draw.polygon(screen, (90, 70, 130), [(b.x + 12, b.centery), (b.x + 30, b.centery), (b.x + 30, b.centery + wing)])
        pygame.draw.polygon(screen, (240, 150, 30), [(b.x - 10, b.centery), (b.x + 4, b.y + 5), (b.x + 4, b.bottom - 5)])
    for c in g["coins"]:
        pygame.draw.circle(screen, (255, 200, 0), c.center, 11)
        pygame.draw.circle(screen, (180, 130, 0), c.center, 11, 3)
    step = 12 if g["y"] < GROUND else (8 if int(g["time"] * 10) % 2 else -8)
    draw_hero(data["hero"], 60, int(g["y"]), g["duck"], step)
    text(f"Хол: {int(g['dist'] / 20)}   Танга: {g['got']}   Рекорд: {data['record']}", W - 220, 30)


def shop_item(i):
    price = HEROES[i][1]
    if i not in data["heroes"]:
        if data["coins"] < price:
            return "Танга намерасад!"
        data["coins"] -= price
        data["heroes"].append(i)
    data["hero"] = i
    save()
    return "Интихоб шуд!"


def buy_map(i):
    price = MAPS[i][1]
    if i not in data["maps"]:
        if data["coins"] < price:
            return "Танга намерасад!"
        data["coins"] -= price
        data["maps"].append(i)
    data["road"] = i
    save()
    return "Харита интихоб шуд!"


def main():
    page, tab, msg, confirm = "menu", "hero", "", False
    g = new_game()
    make_coin_sound()
    if data["music"]:
        start_music()
    duck_area = pygame.Rect(650, 335, 130, 55)

    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        for e in pygame.event.get():
            action = None
            jump = False
            if e.type == pygame.QUIT:
                save()
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    action = ("menu",)
                jump = e.key in (pygame.K_SPACE, pygame.K_UP)
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                action = next((a for r, a in buttons if r.collidepoint(e.pos)), None)
                jump = action is None and not (page == "play" and duck_area.collidepoint(e.pos))

            if action:
                name = action[0]
                if name in ("menu", "settings", "shop", "play"):
                    was_play = page == "play"
                    page, msg, confirm = name, "", False
                    if name == "play":
                        g = new_game()
                        stop_music()
                    elif was_play and data["music"]:
                        start_music()
                    save()
                elif name == "music":
                    data["music"] = not data["music"]
                    start_music() if data["music"] else stop_music()
                    save()
                elif name == "tab":
                    tab, msg = action[1], ""
                elif name == "map":
                    msg = buy_map(action[1])
                elif name == "item":
                    msg = shop_item(action[1])
                elif name == "level":
                    data["level"] = (data["level"] + 1) % len(LEVELS)
                elif name == "reset":
                    if confirm:
                        data.update(coins=0, record=0, hero=0, road=0, heroes=[0], maps=[0])
                        save()
                    confirm = not confirm
            elif jump and page == "play":
                if g["over"]:
                    g = new_game()
                elif g["y"] >= GROUND:
                    g["vy"] = -780

        if page == "play" and not g["over"]:
            touch = pygame.mouse.get_pressed()[0] and duck_area.collidepoint(pygame.mouse.get_pos())
            update(g, dt, pygame.key.get_pressed()[pygame.K_DOWN] or touch)

        buttons.clear()
        if page == "play":
            draw_game(g)
            button(60, 30, 90, 36, "Меню", ("menu",))
            pygame.draw.rect(screen, (255, 250, 240), duck_area, border_radius=12)
            text("Хам ↓", *duck_area.center)
            if g["over"]:
                pygame.draw.rect(screen, (255, 250, 240), (170, 50, 460, 280), border_radius=16)
                pygame.draw.rect(screen, (90, 70, 110), (170, 50, 460, 280), 3, border_radius=16)
                text("Бозӣ тамом!", W // 2, 90, big)
                text(f"Масофа: {g['score']} м", W // 2, 145)
                text(f"Танга ҷамъ кардед: {g['got']}", W // 2, 180)
                text(f"Рекорд: {data['record']} м", W // 2, 215)
                if g["new_record"]:
                    congrats = ("Табрик! Рекорди пешинаатонро гузаштед!" if g["prev"]
                                else "Табрик! Рекорди аввалини шумо сабт шуд!")
                    text(congrats, W // 2, 255, font, (190, 120, 0))
                button(310, 300, 150, 44, "Аз нав", ("play",))
                button(490, 300, 150, 44, "Меню", ("menu",))
        else:
            background(0)
            text(f"Танга: {data['coins']}", W - 90, 30)
            if page == "menu":
                text("Харгӯши кӯҳӣ", W // 2, 60, big)
                for i, (label, name) in enumerate([("Играть", "play"), ("Настройки", "settings"), ("Магазин", "shop")]):
                    button(W // 2, 140 + i * 70, 240, 54, label, (name,))
                draw_hero(data["hero"], 120, GROUND)
            else:
                button(60, 30, 90, 36, "Меню", ("menu",))
            if page == "settings":
                text("Настройки", W // 2, 60, big)
                button(W // 2, 130, 320, 50, f"Душворӣ: {LEVELS[data['level']][0]}", ("level",))
                button(W // 2, 200, 320, 50, "Боз пахш кунед!" if confirm else "Тоза кардани ҳама", ("reset",))
                button(W // 2, 270, 320, 50, f"Мусиқӣ: {'Фаъол' if data['music'] else 'Хомӯш'}", ("music",))
            if page == "shop":
                on, off = (255, 225, 150), (255, 250, 240)
                button(300, 40, 180, 40, "Персонажҳо", ("tab", "hero"), on if tab == "hero" else off)
                button(500, 40, 180, 40, "Харитаҳо", ("tab", "map"), on if tab == "map" else off)
                if tab == "hero":
                    for i, (label, price, _) in enumerate(HEROES):
                        x = 75 + i * 130
                        draw_hero(i, x - 45, 210)
                        text(label, x, 235)
                        state = "✓" if data["hero"] == i else "Гирифтан" if i in data["heroes"] else f"{price} танга"
                        button(x, 280, 120, 44, state, ("item", i))
                else:
                    for i, (label, price) in enumerate(MAPS):
                        x = 150 + i * 250
                        sky, land = ROAD_COLORS[i]
                        pygame.draw.rect(screen, sky, (x - 90, 100, 180, 110), border_radius=8)
                        pygame.draw.rect(screen, land, (x - 90, 180, 180, 30), border_radius=8)
                        draw_obstacle(pygame.Rect(x - 15, 135, 30, 45), i)
                        text(label, x, 235)
                        state = "✓" if data["road"] == i else "Интихоб" if i in data["maps"] else f"{price} танга"
                        button(x, 280, 140, 44, state, ("map", i))
                text(msg, W // 2, 355)
        pygame.display.flip()


if __name__ == "__main__":
    main()
