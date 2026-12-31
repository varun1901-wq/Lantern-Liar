import asyncio, math, os, random, sys
from pathlib import Path
import numpy as np
import pygame
from pygame import gfxdraw
if sys.platform == "win32":
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()
RATE = 44100; pygame.mixer.pre_init(RATE, -16, 1, 256); pygame.init()
if pygame.mixer.get_init():
    pygame.mixer.set_num_channels(16)
WINDOWED = "--windowed" in sys.argv[1:] or os.environ.get("LANTERN_LIAR_WINDOWED") == "1"; FULLSCREEN = "--fullscreen" in sys.argv[1:] or (sys.platform == "win32" and not WINDOWED)
def envelope(n, d, vol):
    t = np.arange(n) / RATE
    attack = 0.001 * (vol / 0.001) ** np.clip(t / 0.008, 0, 1)
    decay = vol * (0.001 / vol) ** np.clip((t - 0.008) / (d - 0.008), 0, 1)
    return np.where(t < 0.008, attack, decay)
def tone(f, to, d, vol=0.1, kind="sine", later=0):
    n = int(RATE * d)
    freq = f * (to / f) ** (np.arange(n) / n)
    phase = np.cumsum(freq) / RATE % 1
    if kind == "sine":
        wave = np.sin(2 * np.pi * phase)
    elif kind == "triangle":
        wave = 4 * np.abs(phase - 0.5) - 1
    else:
        wave = 2 * phase - 1
    return later, wave * envelope(n, d, vol)
def noise(f, to, d, vol=0.2, kind="lowpass", later=0):
    n = int(RATE * d)
    source = np.random.uniform(-1, 1, n)
    out = np.zeros(n)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        w = 2 * math.pi * f * (to / f) ** (i / n) / RATE
        c, alpha = math.cos(w), math.sin(w) / 2
        if kind == "lowpass":
            b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
        elif kind == "highpass":
            b0, b1, b2 = (1 + c) / 2, -(1 + c), (1 + c) / 2
        else:
            b0, b1, b2 = alpha, 0.0, -alpha
        x0 = source[i]
        y0 = (b0 * x0 + b1 * x1 + b2 * x2 + 2 * c * y1 - (1 - alpha) * y2) / (1 + alpha)
        out[i] = y0
        x2, x1, y2, y1 = x1, x0, y1, y0
    return later, out * envelope(n, d, vol)
def make(*parts):
    if not pygame.mixer.get_init():
        return None
    total = max(int(later * RATE) + len(w) for later, w in parts)
    mix = np.zeros(total)
    for later, w in parts:
        start = int(later * RATE)
        mix[start:start + len(w)] += w
    data = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    channels = pygame.mixer.get_init()[2]
    if channels > 1:
        data = np.repeat(data[:, None], channels, axis=1)
    return pygame.sndarray.make_sound(data)
SFX = {
    "jump": make(noise(400, 2200, .16, .12, "bandpass"), tone(180, 360, .1, .05)),
    "land": make(noise(500, 80, .12, .25), tone(110, 50, .1, .15)),
    "step": make(noise(900, 300, .05, .07)),
    "die": make(noise(2500, 100, .35, .35), tone(220, 40, .4, .2, "triangle")),
    "crumble": make(noise(900, 3200, .08, .22, "highpass"),
                    noise(260, 42, .48, .3, "lowpass"),
                    *[noise(1500 - i * 140, 120, .2, .24, "bandpass", later=.025 + i * .04)
                      for i in range(5)],
                    *[noise(650 - i * 90, 80, .11, .14, "lowpass", later=.055 + i * .07)
                      for i in range(3)]),
    "spike": make(tone(2400, 2300, .25, .06, "triangle"), tone(3550, 3500, .18, .04),
                  noise(5000, 3000, .06, .15, "highpass")),
    "saw": make(noise(3200, 1800, .6, .12, "bandpass"), tone(190, 150, .6, .04, "saw")),
    "boom": make(tone(95, 28, .5, .35), noise(1200, 60, .45, .4)),
    "rumble": make(noise(180, 40, .9, .28, "lowpass"),
                   noise(1500, 320, .5, .12, "bandpass", later=.05),
                   tone(72, 28, .8, .18, "triangle")),
    "drop": make(noise(300, 900, .3, .1)),
    "flee": make(noise(600, 4000, .4, .15, "bandpass")),
    "win": make(*[tone(f, f, .5, .09, later=i * .09) for i, f in enumerate((660, 880, 1320))],
                *[tone(f * 2.01, f * 2, .3, .02, later=i * .09) for i, f in enumerate((660, 880, 1320))]),
    "hit": make(tone(70, 24, 1.3, .5), noise(700, 40, .9, .4), tone(140, 60, .5, .12, "triangle")),
    "riser": make(noise(200, 5000, 1.6, .16, "bandpass"), tone(80, 480, 1.6, .07, "saw")),
    "heart": make(tone(64, 40, .18, .4), tone(58, 36, .2, .28, later=.2)),
    "tick": make(tone(1300, 900, .03, .035, "triangle")),
}
def sfx(name):
    if SFX[name]:
        SFX[name].play()
seed = 7
def rnd(k):
    global seed
    seed = seed * 48271 % 2147483647
    return seed % k
ROOMS = []
while len(ROOMS) < 75:
    i = len(ROOMS)
    count = 2 if i < 8 else 3 if i < 25 else 4 if i < 45 else 5
    a = ["."] * 5
    c = 0
    while c < count:
        q = rnd(5)
        if a[q] == ".":
            a[q] = "pSgs"[rnd(4)] if i < 8 else "pgSsjcw"[rnd(7)]
            c += 1
    s = "".join(a)
    hard = s.count("g") + s.count("j") + s.count("w")
    if i >= 45 and (s.count("c") > 1 or "w" not in s or hard < (3 if i >= 60 else 2)):
        continue
    if s not in ROOMS:
        ROOMS.append(s)
WEIGHT = {"S": 1, "c": 1, "p": 2, "s": 2, "g": 3, "j": 4, "w": 5}
SAVE = Path(__file__).with_suffix(".save")
ROOMS.sort(key=lambda r: (5 - r.count("."), sum(WEIGHT.get(k, 0) for k in r)))
def read_save():
    try:
        values = SAVE.read_text().splitlines()
        return int(values[0]), int(values[1]) if len(values) > 1 else 0
    except (OSError, ValueError, IndexError):
        return 0, 0
def write_save():
    try:
        SAVE.write_text(f"{best}\n{deaths}")
    except OSError as error:
        print("Could not save game:", error)
best, deaths = read_save()
n = min(74, best); wait = t = 0; shake = fade = walk = 0.0; parts = []
def flip(): return (n >= 24 and n % 9 == 8) or n in (66, 71, 74)
def dark(): return (n >= 45 and n % 7 == 3) or n in (68, 72, 74)
def shy(): return (n >= 11 and n % 6 == 5) or n in (67, 70, 73, 74)
def hops(): return (n >= 20 and n % 4 == 2) or n >= 62
def hit(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]
def box(o):
    return (o["x"], o["y"], o["w"], o["h"])
TAUNTS = {
    "fall": ("Mind the gap.", "That floor was not there for you.", "Gravity wins.", "Jump earlier next time."),
    "spike": ("Pointy, wasn't it?", "Spikes: 1. You: 0.", "Look before you step.", "Sharp choice."),
    "saw": ("Sliced.", "The saw was in a hurry.", "Jump the saw, don't greet it.", "Round, fast and rude."),
    "crusher": ("Flattened.", "Always look up.", "That block had your name.", "Wait, then run."),
}
last_taunt = ""
taunt, taunt_time, hop = "", 0, -1
faked = swapped = False
def fake_room(): return ((n >= 15 and n % 5 == 1) or n in (69, 73)) and not shy()
def swap_room(): return ((n >= 30 and n % 7 == 5) or n in (65, 69)) and not flip()
def lift():
    return 90 * math.sin(math.pi * hop / 70) if 0 <= hop < 70 else 0
def load():
    global hop, faked, swapped
    hop, faked, swapped = -1, False, False
    global floor, traps, goal, fled, p, wait, fade
    floor, traps, start = [], [], 0
    for i, k in enumerate(ROOMS[n]):
        s = 90 + i * 115
        if k in "pg":
            floor.append(dict(x=start, y=300, w=s + 25 - start, h=60))
            start = s + 95
            if k == "g":
                floor.append(dict(x=s + 25, y=300, w=70, h=60, v=-14 + n // 9, trap=s + 10, on=False))
        elif k != ".":
            traps.append(dict(k=k, s=s, on=False, v=0,
                              x=740 if k == "w" else s + 75 if k == "j" else s + 40 if k == "c" else s + 45,
                              y=-60 if k == "c" else 300, h=24 if k in "Sj" else 0))
    floor.append(dict(x=start, y=300, w=720 - start, h=60))
    goal, fled, wait, fade = 678, False, 0, 1.0
    p = dict(x=30, y=272, w=22, h=28, vx=0, vy=0, on=False, sq=0.0)
def burst(color, x, y, amount=26):
    for _ in range(amount):
        parts.append(dict(x=x, y=y, vx=random.uniform(-4, 4), vy=random.uniform(-7, 0), a=40, c=color))
def ring(color, x, y):
    parts.append(dict(x=0, y=0, vx=0, vy=0, a=24, c=color, ring=(x, y)))
def die(cause):
    global deaths, shake, wait
    deaths += 1
    write_save()
    shake, wait = 14, 22
    global taunt, taunt_time, last_taunt
    last_taunt = taunt = random.choice([line for line in TAUNTS[cause] if line != last_taunt])
    taunt_time = 100
    burst("#5eead4", p["x"] + 11, p["y"] + 14)
    ring("#5eead4", p["x"] + 11, p["y"] + 14)
    sfx("die")
finished = False
def step(keys):
    global faked, swapped, taunt
    global finished, t, shake, fade, parts, wait, walk, goal, fled, best, n, hop, taunt_time
    taunt_time = max(0, taunt_time - 1)
    t += 1
    shake *= .86
    fade *= .9
    for q in parts:
        q["x"] += q["vx"]
        q["y"] += q["vy"]
        q["vy"] += .35
        q["a"] -= 1
    parts = [q for q in parts if q["a"] > 0]
    if wait:
        wait -= 1
        if not wait:
            load()
        return
    left = keys[pygame.K_LEFT] or keys[pygame.K_a]
    right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
    d = int(right) - int(left)
    if swap_room() and not swapped and p["x"] > 340 and p["on"]:
        swapped = True
        taunt, taunt_time = "Surprise! Controls swapped.", 100
        sfx("flee")
    if flip() or swapped:
        d = -d
    p["vx"] = d * 3.4
    p["sq"] *= .82
    if jump and p["on"]:
        p.update(vy=-10.5, on=False, sq=-.3)
        sfx("jump")
        burst("#a69cf0", p["x"] + 11, 300, 6)
    p["vy"] = min(p["vy"] + .55, 12)
    p["x"] = max(0, min(698, p["x"] + p["vx"]))
    for s in floor:
        if hit(box(p), box(s)):
            p["x"] = s["x"] - p["w"] if p["vx"] > 0 else s["x"] + s["w"]
    air, speed = not p["on"], p["vy"]
    p["y"] += p["vy"]
    p["on"] = False
    for s in floor:
        if hit(box(p), box(s)):
            if p["vy"] > 0:
                p["y"] = s["y"] - p["h"]
                p["on"] = True
                if air and speed > 3:
                    p["sq"] = .35
                    sfx("land")
                    burst("#a69cf0", p["x"] + 11, s["y"], 7)
            else:
                p["y"] = s["y"] + s["h"]
            p["vy"] = 0
    if p["on"] and d:
        walk += .35
        if int(walk / math.pi) != int((walk - .35) / math.pi):
            sfx("step")
            burst("#a69cf0", p["x"] + 11, 300, 2)
    front = p["x"] + p["w"]
    for s in floor:
        if "trap" in s:
            if front > s["trap"] and not s["on"]:
                s["on"] = True
                sfx("crumble")
                burst("#6c63b5", s["x"] + 35, 305, 14)
            if s["on"]:
                s["v"] += .9
                s["y"] += max(0, s["v"])
    for o in traps:
        k = o["k"]
        lead = 5 if k == "s" else 10 if k == "c" else 0
        if not o["on"] and front > o["s"] + lead and k != "S":
            o["on"] = True
            sfx("saw" if k == "w" else "drop" if k == "c" else "spike")
        if o["on"]:
            if k == "s":
                o["h"] = min(26, o["h"] + 7)
            if k == "j" and o["x"] > o["s"] - 60:
                o["x"] -= 2.8 + n / 30
            if k == "w":
                o["x"] -= 3.2 + n / 25
            if k == "c" and o["y"] < 240:
                o["v"] += .9
                o["y"] = min(240, o["y"] + o["v"])
                if o["y"] == 240:
                    shake = 12
                    sfx("boom")
                    burst("#8f86d8", o["x"] + 25, 298)
                    o["gone"] = True
        if k == "c":
            area = (o["x"], o["y"], 50, 60)
        elif k == "w":
            area = (o["x"] - 11, 275, 22, 22)
        else:
            area = (o["x"] + 4, o["y"] - o["h"] + 6, 22, o["h"] - 6)
        if (o["h"] > 6 or k in "cw") and hit(box(p), area):
            die("saw" if k == "w" else "crusher" if k == "c" else "spike")
            return
    traps[:] = [o for o in traps if "gone" not in o]
    if p["y"] > 360:
        die("fall")
        return
    if shy() and not fled and front > goal - 60:
        burst("#ffd166", goal + 13, 262, 14)
        fled, goal = True, 14
        sfx("flee")
    if hops():
        if hop < 0 and abs(goal - p["x"]) < 75:
            hop = 0
            sfx("flee")
        elif 0 <= hop < 70:
            hop += 1
    if hit(box(p), (goal, 250 - lift(), 26, 50)):
        if fake_room() and not faked:
            faked, goal = True, 14
            taunt, taunt_time = "FAKE LANTERN! Go back.", 120
            shake = 12
            burst("#ff7aa8", p["x"] + 11, 262, 30)
            sfx("flee")
            return
        burst("#ffd166", goal + 13, 262)
        sfx("win")
        ring("#ffd166", goal + 13, 262)
        best = max(best, min(74, n + 1))
        write_save()
        if n == 74:
            finished, wait = True, 30
        else:
            n, wait = n + 1, 30
if FULLSCREEN:
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
else:
    screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
pygame.display.set_caption("Lantern Liar")
pygame.mouse.set_visible(False)
SW, SH = screen.get_size()
S = min(SW / 720, SH / 360)
BX, BY = (SW - 720 * S) / 2, (SH - 360 * S) / 2
ox, oy = BX, BY
font = pygame.font.SysFont("segoeui,arial", max(14, int(16 * S)), bold=True)
reach = int(170 * S)
darkness = pygame.Surface((SW * 2, SH * 2), pygame.SRCALPHA)
darkness.fill((8, 6, 24, 247))
for r in range(reach, int(50 * S), -3):
    alpha = int(247 * max(0, r - 50 * S) / (120 * S))
    pygame.draw.circle(darkness, (8, 6, 24, min(247, alpha)), (SW, SH), r)
def P(x, y):
    return (round(ox + x * S), round(oy + y * S))
def rect(color, x, y, w, h, radius=0):
    a, b = P(x, y), P(x + w, y + h)
    pygame.draw.rect(screen, color, (a[0], a[1], b[0] - a[0], b[1] - a[1]), border_radius=int(radius * S))
def poly(color, points):
    pts = [P(x, y) for x, y in points]
    gfxdraw.filled_polygon(screen, pts, pygame.Color(color))
    gfxdraw.aapolygon(screen, pts, pygame.Color(color))
def circle(color, x, y, r):
    cx, cy = P(x, y)
    size = max(1, round(r * S))
    gfxdraw.filled_circle(screen, cx, cy, size, pygame.Color(color))
    gfxdraw.aacircle(screen, cx, cy, size, pygame.Color(color))
def spikes(x, y, h):
    for i in range(3):
        a = x + i * 10
        poly("#ff7aa8", [(a, y), (a + 5, y - h), (a + 10, y)])
trail = []
fade_surface = pygame.Surface((SW, SH), pygame.SRCALPHA)
def draw(paused=False):
    global ox, oy
    screen.fill("#1d1a3d")
    ox = BX + (random.random() - .5) * shake * S
    oy = BY + (random.random() - .5) * shake * S
    base = pygame.Color("#1d1a3d")
    for i in range(70):
        glow = .2 + .2 * math.sin(t / 20 + i)
        pygame.draw.circle(screen, base.lerp((255, 255, 255), max(0, glow)),
                           (i * 137 * 7 % SW, int(i * 53 % 280 / 360 * SH)), max(1, int(1.5 * S)))
    edge = BX / S + 20
    for color, height, speed, wide in (("#27234f", 210, .03, 90), ("#322d63", 250, .08, 55)):
        points = [(x, height + 28 * math.sin((x + p["x"] * speed * 10) / wide)
                   + 12 * math.sin((x + t * speed) / 23)) for x in range(int(-edge), int(720 + edge) + 20, 20)]
        poly(color, [(-edge, 380 + BY / S)] + points + [(points[-1][0], 380 + BY / S)])
    for s in floor:
        x, w, h = s["x"], s["w"], s["h"]
        if x <= 0:
            x, w = x - edge, w + edge
        if s["x"] + s["w"] >= 720:
            w += edge
        h += BY / S + 20
        if s.get("on") and s["v"] < 6:
            x += math.sin(t * 2.5) * 2
        rect("#6c63b5", x, s["y"], w, h); rect("#a69cf0", x, s["y"], w, 4)
    for o in traps:
        if o["k"] == "c":
            rect("#8f86d8", o["x"], o["y"], 50, 60, 4)
            spikes(o["x"] + 10, o["y"] + 60, -10)
        elif o["k"] == "w":
            circle("#ff7aa8", o["x"], 286, 11)
            for i in range(8):
                ang = -t / 4 + .785 * (i + 1)
                co, si = math.cos(ang), math.sin(ang)
                poly("#ff7aa8", [(o["x"] + u * co - v * si, 286 + u * si + v * co)
                                 for u, v in ((-3, -16), (3, -16), (3, -9), (-3, -9))])
            circle("#1d1a3d", o["x"], 286, 3)
        elif o["h"]:
            spikes(o["x"], o["y"], o["h"])
    by = math.sin(t / 15) * 3 - lift()
    rect("#b9b5e8", goal + 11, 272 - lift(), 4, 28)
    r = (20 + math.sin(t / 8) * 3) * S
    halo = pygame.Surface((int(50 * S), int(50 * S)), pygame.SRCALPHA)
    pygame.draw.circle(halo, (255, 209, 102, 64), (halo.get_width() // 2,) * 2, r)
    screen.blit(halo, P(goal - 12, 235 + by))
    circle("#ffd166", goal + 13, 260 + by, 11)
    circle("#fff3c4", goal + 13 + math.sin(t / 5), 262 + by, 5 + math.sin(t / 3))
    for i in range(5):
        age = (t + i * 14) % 70
        circle("#ffd166", goal + 13 + math.sin(age / 9 + i * 2) * 12, 250 - lift() - age * .7, 2 * (1 - age / 70))
    trail.append((p["x"], p["y"], not p["on"] and not wait))
    del trail[:-9]
    for i, (tx, ty, flying) in enumerate(trail[:-1]):
        if flying and i % 2 == 0:
            circle("#2a7f86", tx + 11, ty + 16, 2 + i * .8)
    if not wait or not shake:
        for k in (-1, 1):
            swing = math.sin(walk + k * 1.6) * 5 if p["on"] and p["vx"] else 0
            a = (p["x"] + 11 + k * 5, p["y"] + p["h"] - 5)
            b = (a[0] + swing, p["y"] + p["h"] - (0 if p["on"] else 4))
            pygame.draw.line(screen, "#2fbfa9", P(*a), P(*b), max(1, int(4 * S)))
            circle("#2fbfa9", *b, 2)
        w, h = p["w"] * (1 + p["sq"]), p["h"] * (1 - p["sq"])
        if p["on"] and not p["vx"]:
            h += math.sin(t / 18) * 1.5
        x, y = p["x"] + (p["w"] - w) / 2, p["y"] + p["h"] - h
        rect("#5eead4", x, y, w, h, 11)
        if t % 140 > 6:
            circle("#ffffff", x + w / 2 + p["vx"], y + 10, 6)
            circle("#1d1a3d", x + w / 2 + p["vx"] * 1.5, y + 10, 3)
    for q in parts:
        if "ring" in q:
            age = 24 - q["a"]
            pygame.draw.circle(screen, q["c"], P(*q["ring"]), int((8 + age * 4) * S), max(1, int(q["a"] / 5 * S)))
        else:
            circle(q["c"], q["x"], q["y"], 1 + q["a"] / 14)
    if dark():
        cx, cy = P(p["x"] + 11, p["y"] + 14)
        screen.blit(darkness, (cx - SW, cy - SH))
        circle("#ffd166", goal + 13, 260 + by, 5)
    if fade > .01:
        veil = fade_surface
        veil.fill((12, 10, 30, 255))
        pygame.draw.circle(veil, (0, 0, 0, 0), P(p["x"] + 11, p["y"] + 14), int((1 - fade) * (SW + SH)))
        screen.blit(veil, (0, 0))
    note = "   Controls reversed" if flip() else ""
    label = f"{n + 1} / 75   Deaths {deaths}{note}"
    screen.blit(font.render(label, True, "#e8e6ff"), (int(14 * S), int(9 * S)))
    if taunt_time:
        image = font.render(taunt, True, "#ffd166")
        screen.blit(image, ((SW - image.get_width()) / 2, BY + 60 * S))
    if paused:
        cover = pygame.Surface((SW, SH), pygame.SRCALPHA)
        cover.fill((8, 6, 24, 190))
        screen.blit(cover, (0, 0))
        for text, color, y in (("PAUSED", "#ffd166", 140), ("Esc / P: resume     Q: quit", "#e8e6ff", 180)):
            image = font.render(text, True, color)
            screen.blit(image, ((SW - image.get_width()) / 2, BY + y * S))
    pygame.display.flip()
SONG = Path(__file__).with_name("music.mp3")
def load_music():
    if not pygame.mixer.get_init() or not SONG.exists():
        print("No audio device or music.mp3; background music is disabled.")
        return False
    try:
        pygame.mixer.music.load(str(SONG))
    except pygame.error as error:
        print("Could not load music:", error)
        return False
    return True
def start_music():
    if load_music():
        pygame.mixer.music.play(-1)
def stop_music():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()
async def menu(clock):
    global n, best, deaths, ox, oy
    ox, oy = BX, BY
    big = pygame.font.SysFont("segoeui,arial", int(34 * S), bold=True)
    choice, frame = 0, 0
    labels = ("Continue", "New") if best > 0 else ("New",)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_w, pygame.K_s):
                choice = (choice + 1) % len(labels)
                sfx("step")
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if labels[choice] == "New":
                    n = best = deaths = 0
                    write_save()
                sfx("win")
                return
        frame += 1
        screen.fill("#14112e")
        for i, label in enumerate(labels):
            y = 130 + i * 70
            if i == choice:
                grow = math.sin(frame / 10) * 4
                rect("#4b3f91", 180 - grow, y - 8, 360 + grow * 2, 56, 16)
                circle("#ffd166", 150 + math.sin(frame / 8) * 5, y + 20, 11)
            image = big.render(label, True, "#ffd166" if i == choice else "#e8e6ff")
            screen.blit(image, ((SW - image.get_width()) / 2, BY + y * S))
        help_text = font.render("Arrows / WASD: move    Space: jump    R: retry    Esc: pause", True, "#9b93c4")
        screen.blit(help_text, ((SW - help_text.get_width()) / 2, BY + 320 * S))
        pygame.display.flip()
        clock.tick_busy_loop(60)
        await asyncio.sleep(0)
async def intro(clock):
    global ox, oy
    ox, oy = BX, BY
    big = pygame.font.SysFont("segoeui,arial", int(70 * S), bold=True)
    sparks = [(random.uniform(-80, 800), random.uniform(0, 360), random.uniform(.2, 1)) for _ in range(90)]
    letters = "LANTERN LIAR"
    widths = [big.size(c)[0] for c in letters]
    frame = 0
    start_music()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE) and frame > 20:
                sfx("win")
                return
        frame += 1
        screen.fill("#14112e")
        for x, y, speed in sparks:
            circle("#8f86d8", x, (y - frame * speed) % 360, speed * 2)
        rect("#6c63b5", -100, 300, 920, 160); rect("#a69cf0", -100, 300, 920, 4)
        x = (SW - sum(widths)) / 2
        for i, (char, width) in enumerate(zip(letters, widths)):
            age = frame - 10 - i * 5
            if age >= 0:
                drop = math.exp(-age / 9) * math.cos(age / 4) * 220
                wave_y = math.sin(frame / 14 + i * .6) * 4
                for color, shift in (("#4b3f91", 5), ("#ffd166", 0)):
                    image = big.render(char, True, color)
                    screen.blit(image, (x + shift * S, BY + (85 - drop + wave_y + shift) * S))
            if age == 6 and char != " ":
                sfx("step")
            x += width
        away = max(0, frame - 150)
        lx = 470 + min(away * 3, 170) + math.sin(frame / 20) * 4
        ly = 262 - math.sin(min(away / 57, 1) * math.pi) * 90
        circle("#5c4a3a", lx, ly, 24 + math.sin(frame / 8) * 3); circle("#ffd166", lx, ly, 14)
        rect("#b9b5e8", lx - 2, ly + 14, 4, max(0, 300 - ly - 14))
        bx = min(-40 + frame * 3, 300)
        hop = abs(math.sin(frame / 10)) * (40 if frame > 150 or bx < 300 else 8)
        squash = max(0, 8 - hop) / 2
        rect("#5eead4", bx - squash, 300 - 44 + squash - hop, 36 + squash * 2, 44 - squash, 18)
        look = 4 if away else 2
        circle("#ffffff", bx + 18 + look, 272 - hop, 9); circle("#1d1a3d", bx + 18 + look * 1.8, 272 - hop, 4)
        if frame == 150:
            sfx("flee")
        if frame > 90 and frame % 60 < 40:
            prompt = font.render("Press Enter to start", True, "#e8e6ff")
            screen.blit(prompt, ((SW - prompt.get_width()) / 2, BY + 322 * S))
        pygame.display.flip()
        clock.tick_busy_loop(60)
        await asyncio.sleep(0)
async def outro(clock):
    global ox, oy
    ox, oy = BX, BY
    stop_music()
    if pygame.mixer.get_init():
        pygame.mixer.stop()
    has_song = load_music()
    big = pygame.font.SysFont("georgia,timesnewroman", int(58 * S), bold=True)
    words = pygame.font.SysFont("georgia,timesnewroman", int(17 * S), italic=True)
    small = pygame.font.SysFont("segoeui,arial", int(13 * S), bold=True)
    script = (("THE LANTERN", "75 lights. Never asked who put them out?", "#ff5548"),
              ("THE LANTERN", "It was you. To keep me asleep.", "#ff5548"),
              ("YOU", "You're lying.", "#ffd25a"),
              ("THE LANTERN", "Then why did your feet know the way?", "#ff5548"),
              ("YOU", "I put you out once. I can do it again.", "#ffd25a"),
              ("THE LANTERN", "Go see who you left down there.", "#ff5548"))
    lines, start = [], 200
    for who, text, color in script:
        lines.append((start, who, text, color))
        start += len(text) * 2 + 165
    D = start - 890   # how much later the floor breaks, and everything after it
    last_game = screen.copy()
    far = [(random.uniform(0, 720), random.uniform(40, 280), random.uniform(.3, 1), random.uniform(0, 1))
           for _ in range(140)]
    glow = pygame.Surface((int(400 * S), int(400 * S)), pygame.SRCALPHA)
    for r in range(200, 8, -6):
        pygame.draw.circle(glow, (255, 120, 70, 2 + (200 - r) // 22), (int(200 * S),) * 2, int(r * S))
    rng = random.Random(5)
    edges = [-90]
    while edges[-1] < 810:
        edges.append(edges[-1] + rng.randint(28, 62))
    seams = [[(x, 300), (x + rng.randint(-12, 12), 318), (x + rng.randint(-16, 16), 338), (x, 430)] for x in edges]
    chunks = []
    dust_surface = pygame.Surface((SW, SH), pygame.SRCALPHA)
    for left, right in zip(seams, seams[1:]):
        for top, bottom in ((0, 1), (1, 2), (2, 3)):
            shape = [left[top], right[top], right[bottom], left[bottom]]
            cx, cy = sum(q[0] for q in shape) / 4, sum(q[1] for q in shape) / 4
            chunks.append((cx, cy, [(x - cx, y - cy) for x, y in shape], top,
                           abs(cx - 241) / 22 + top * 3 + rng.uniform(0, 5), rng.uniform(-.09, .09), rng.uniform(-.6, .6)))
    pebbles = [(rng.gauss(241, 150), rng.uniform(-2.4, 2.4), rng.uniform(1, 6), rng.uniform(1.5, 4)) for _ in range(90)]
    frame, playing, skipped = 0, False, 0
    def blob(x, y, size=1, squash=0):
        x, y = x - 11 * size * squash, y + 28 * size * squash
        rect("#5eead4", x, y, 22 * size * (1 + squash), 28 * size * (1 - squash), 11 * size)
        circle("#ffffff", x + 14 * size, y + 10 * size, 6 * size)
        circle("#1d1a3d", x + 16 * size, y + 10 * size, 3 * size)
    def trailer(tick):
        shot, age = divmod(tick, 80)
        for k in range(50):
            y = 380 - (age * (1 + k % 4) + k * 53) % 420
            circle("#7a3326", (k * 97 + age * (k % 3)) % 720, y, .8 + k % 3 * .6)
        if shot in cards:
            for k in (-1, 1):
                rect("#cd1620", 360 - min(300, age * 22), 180 + k * 40, min(600, age * 44), 2)
            place(cards[shot], 180, 1 + .5 * max(0, 1 - age / 14) ** 3 + age * .0016,
                  min(age * 14, 255 if shot == 5 else (80 - age) * 14), (age - 18) / 40)
        elif shot == 0:
            screen.blit(glow, P(160, 190))
            for k in range(46):
                y = (k * 67 - age * (14 + k % 5 * 4)) % 440 - 40
                x = (k * 37) % 190 if k % 2 else 530 + (k * 37) % 190
                rect("#3a2a55", x, y, 8 + k % 3 * 9, 50)
                rect("#ffb070", 210 + (k * 53) % 300, (y * 1.7) % 400 - 20, 1.5, 26)
            for k in range(9):
                cx, cy = 130 + k * 57 + (k - 4) * age * .7, -30 + age * (3 + k % 4) - k % 3 * 25
                turn = age / (7 + k % 4) + k
                poly("#6c63b5", [(cx + math.cos(turn + d) * r, cy + math.sin(turn + d) * r)
                                 for d, r in ((0, 26), (2.6, 13), (3.1, 26), (5.7, 13))])
            px, py = 230 + min(1, age / 50) * 110, -50 + 210 * min(1, age / 40) ** 2 + math.sin(age / 6) * 8
            for k in (-1, 1):
                wave = math.sin(age / 3 + k) * 9
                pygame.draw.line(screen, "#2fbfa9", P(px + 22, py + 24), P(px + 22 + k * 34, py - 6 + wave), int(7 * S))
                pygame.draw.line(screen, "#2fbfa9", P(px + 22, py + 40), P(px + 22 + k * 18, py + 70 - wave), int(7 * S))
            for k in range(1, 5):
                circle("#2a7f86", px + 22 - k * 9 * max(0, 1 - age / 50), py + 28 - k * 30, 15 - k * 3)
            blob(px, py, 2, -.12 * max(0, 1 - age / 45))
        elif shot == 2:
            screen.blit(glow, P(160, -40))
            sway = math.sin(age / 14) * 7
            for x in (250 + sway, 470 + sway):
                for y in range(-10, 90, 14):
                    rect("#6c5a80", x, y, 7, 11, 3)
            poly("#241633", [(x + sway, y) for x, y in ((215, 110), (290, 70), (430, 70), (505, 110), (470, 270), (250, 270))])
            for k in range(3):
                pulse = (age * 3 + k * 50) % 150
                pygame.draw.circle(screen, "#7a3326", P(360 + sway, 170), int((55 + pulse) * S), max(1, int((150 - pulse) / 50 * S)))
            circle("#c9542f", 360, 170, 50 + math.sin(age / 6) * 5); circle("#ffd9a0", 360, 170, 24)
            for x, y in ((80, 130), (130, 210), (610, 100), (650, 220), (560, 180)):
                if age > x % 50 and (age + y) % 37 > 4:
                    circle("#ff3b30", x, y, 4); circle("#ff3b30", x + 16, y, 4)
            rect("#6c63b5", -400, 300, 1520, 460); rect("#a69cf0", -400, 300, 1520, 4)
            drop, since_hit = min(1, age / 18) ** 2, age - 18
            squash = .4 * max(0, 1 - since_hit / 14) if since_hit >= 0 else -.25
            blob(150, -40 + 312 * drop, 1, squash)
            if 0 <= since_hit < 24:
                for k in range(-6, 7):
                    circle("#a69cf0", 161 + k * since_hit * 2.4, 298 - (6 - abs(k)) * since_hit * .25,
                           max(.5, 5 - since_hit / 5))
        else:
            for k in range(30):
                rect("#3b1016", (k * 97 - age * 22) % 900 - 90, 40 + (k * 41) % 250, 70, 2)
            for depth, color, speed in ((0, "#140c22", 4), (1, "#1f1330", 9)):
                for k in range(6):
                    x = (k * 170 + depth * 80 - age * speed) % 1020 - 150
                    poly(color, [(x, 300), (x + 30, 90 + depth * 70 + k % 3 * 30), (x + 60, 300)])
            rect("#6c63b5", -400, 300, 1520, 460); rect("#a69cf0", -400, 300, 1520, 4)
            x, spin = -40 + age * 4 + max(0, age - 50) * 4, age / 3
            circle("#cd1620", x, 225, 70)
            for k in range(14):
                a = spin + k * math.pi / 7
                poly("#cd1620", [(x + math.cos(a + d) * r, 225 + math.sin(a + d) * r)
                                 for d, r in ((-.16, 66), (.08, 94), (.2, 66))])
            circle("#f0b430", x, 225, 16)
            for k in range(18):
                life = (age * 3 + k * 7) % 30
                circle("#ffd25a", x + 40 - life * (3 + k % 3), 298 - life * (k % 5) * .7, 3 - life / 12)
            run, hop = 330 + age * 3.4, abs(math.sin(age / 8)) * 30
            for k in (-1, 1):
                pygame.draw.line(screen, "#2fbfa9", P(run + 13, 296 - hop),
                                 P(run + 13 + math.sin(age / 2.5) * 14 * k, 308 - hop), int(5 * S))
            blob(run, 268 - hop, 1.2, .18 * max(0, 1 - hop / 10))
        if shot not in cards:
            camera(1.16 - .16 * min(1, age / 70) ** .5, 360, 200)
        veil((255, 214, 150), 190 - age * 30 if shot else 0)
    def show(typeface, text, color, y, alpha, x=360):
        if alpha > 0:
            image = typeface.render(text, True, color)
            image.set_alpha(min(255, int(alpha)))
            screen.blit(image, (BX + x * S - image.get_width() / 2, BY + y * S))
    def veil(color, alpha):
        if alpha > 0:
            if color not in veils:
                veils[color] = pygame.Surface((SW, SH))
                veils[color].fill(color)
            cover = veils[color]
            cover.set_alpha(min(255, int(alpha)))
            screen.blit(cover, (0, 0))
    RED = ((255, 120, 100), (205, 22, 32), (105, 4, 16))
    GOLD = ((255, 245, 190), (240, 180, 48), (150, 92, 14))
    def metal(text, size, tones):
        face = pygame.font.SysFont("georgia,timesnewroman", int(size * S), bold=True)
        mask = face.render(text, True, (255, 255, 255)).convert_alpha()
        w, h = mask.get_size()
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(h):
            f = y / h
            a, b, m = (tones[0], tones[1], f * 2) if f < .5 else (tones[1], tones[2], f * 2 - 1)
            pygame.draw.line(shade, [int(a[k] + (b[k] - a[k]) * m) for k in range(3)], (0, y), (w, y))
        shade.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        depth = max(3, int(size * S / 11))
        out = pygame.Surface((w + depth, h + depth), pygame.SRCALPHA)
        side = face.render(text, True, (70, 40, 6) if tones is RED else (80, 8, 14))
        for d in range(depth, 0, -1):
            out.blit(side, (d, d))
        edge = face.render(text, True, GOLD[1] if tones is RED else RED[1])
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            out.blit(edge, (dx, dy))
        out.blit(shade, (0, 0))
        return out
    end_logo = metal("THE END", 66, GOLD)
    name_logo = metal("LANTERN LIAR II", 62, RED)
    sub_logo = metal("BELOW THE LIGHT", 27, GOLD)
    def place(image, y, zoom=1, alpha=255, sweep=-1):
        if alpha <= 0:
            return
        image = image.copy()
        w, h = image.get_size()
        if 0 <= sweep <= 1:
            shine = pygame.Surface((w, h), pygame.SRCALPHA)
            x = -h + sweep * (w + 2 * h)
            for k, power in ((36, 40), (20, 70), (7, 130)):
                half = k * S / 2
                pygame.draw.polygon(shine, (power, power, power, 0),
                                    [(x - half, h), (x + h / 2 - half, 0), (x + h / 2 + half, 0), (x + half, h)])
            image.blit(shine, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        if zoom != 1:
            image = pygame.transform.smoothscale(image, (int(w * zoom), int(h * zoom)))
        image.set_alpha(min(255, int(alpha)))
        screen.blit(image, image.get_rect(center=(SW / 2 + ox - BX, BY + y * S + oy - BY)))
    def flare(y, strength):
        if strength > 0:
            beam = pygame.Surface((SW, int(40 * S)))
            for k, part in ((40, .12), (18, .3), (7, .6), (2, 1)):
                color = [int(c * part * min(1, strength)) for c in (255, 170, 90)]
                pygame.draw.ellipse(beam, color, (0, (40 - k) * S / 2, SW, max(1, k * S)))
            screen.blit(beam, (0, BY + (y - 20) * S), special_flags=pygame.BLEND_RGB_ADD)
    # soft dark edges, built once
    gx, gy = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(-1, 1, 90), indexing="ij")
    edge_dark = pygame.Surface((160, 90), pygame.SRCALPHA)
    alpha_view = pygame.surfarray.pixels_alpha(edge_dark)
    alpha_view[:] = (np.clip((np.sqrt(gx * gx + gy * gy) - .55) / .8, 0, 1) * 215).astype(np.uint8)
    del alpha_view
    vignette = pygame.transform.smoothscale(edge_dark, (SW, SH)).convert_alpha()
    camera_image = pygame.Surface((SW, SH)).convert()
    grains = []
    for _ in range(4):
        speck = np.random.randint(0, 11, (SW // 3 + 1, SH // 3 + 1)).astype(np.uint8)
        grain = pygame.surfarray.make_surface(np.repeat(speck[:, :, None], 3, axis=2))
        grains.append(pygame.transform.scale(grain, (SW, SH)).convert())
    def camera(zoom, x=360, y=180):
        if zoom > 1.001:
            view = pygame.Rect(0, 0, int(SW / zoom), int(SH / zoom))
            view.center = P(x, y)
            view.clamp_ip(screen.get_rect())
            pygame.transform.smoothscale(screen.subsurface(view), (SW, SH), camera_image)
            screen.blit(camera_image, (0, 0))
    def split(amount):
        shift = int(amount * S)
        if shift > 0:
            cyan = screen.copy()
            screen.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
            screen.scroll(-shift)
            screen.fill((0, 0, 0), (SW - shift, 0, shift, SH))
            cyan.fill((0, 255, 255), special_flags=pygame.BLEND_RGB_MULT)
            cyan.scroll(shift)
            cyan.fill((0, 0, 0), (0, 0, shift, SH))
            screen.blit(cyan, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    def film():
        screen.blit(vignette, (0, 0))
        screen.blit(grains[frame // 2 % 4], (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    cues = {250: "rumble", 320: "heart", 390: "heart", 450: "heart", 520: "hit", 800 + D: "rumble",
            850 + D: "rumble", 890 + D: "crumble", 891 + D: "hit", 1294 + D: "riser", 1390 + D: "hit",
            1448 + D: "win"}
    cues.update({step_at: "step" for step_at in (22, 44, 66, 88, 110, 132)})   # walk-in footfalls
    cues.update({at + D: name for at, name in ((910, "flee"), (990, "hit"), (1070, "drop"), (1088, "boom"),
                 (1150, "hit"), (1230, "saw"), (1255, "land"), (1280, "land"), (1310, "hit"))})
    slams = [pygame.transform.smoothscale_by(name_logo, 1 + 1.4 * ((18 - i) / 18) ** 2) for i in range(18)]
    previous = 0
    veils = {}
    cards = {1: metal("75 ROOMS WERE ONLY THE DOOR", 32, GOLD),
             3: metal("REMEMBER WHAT YOU LIT", 40, GOLD),
             5: metal("NOW THE LIGHT HUNTS YOU", 36, RED)}
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and frame > 90:
                if frame > 1510 + D:
                    stop_music()
                    return
                target = 909 + D if frame < 909 + D else max(frame, 1389 + D)
                skipped += target - frame if playing else 0
                frame = target
        frame += 1
        if playing and has_song and pygame.mixer.music.get_pos() >= 0:
            target = 910 + D + pygame.mixer.music.get_pos() * 60 // 1000 + skipped
            if abs(target - frame) > 3:
                frame = target
        if 0 < frame - previous < 10:
            for moment, name in cues.items():
                if previous < moment <= frame:
                    sfx(name)
        previous = frame
        ox, oy = BX, BY
        screen.fill("#07060f")
        if frame < 910 + D:
            rumble = max(0, frame - 800 - D) / 40
            ox += random.uniform(-rumble, rumble) * S
            oy += random.uniform(-rumble, rumble) * S
            wake = max(0, frame - 320) / 260
            for x, y, depth, order in far:
                if order < wake:
                    drift = x - frame * depth * .08
                    circle("#5a2b33", drift % 720, y, 5 * depth); circle("#ffb070", drift % 720, y, 1.8 * depth)
            rise = min(1, max(0, frame - 250) / 320)
            top = 300 - 240 * rise
            if rise:
                poly("#150d1f", [(330, 380), (385, top + 90), (430, top + 25), (490, top), (550, top + 25),
                                 (595, top + 90), (650, 380)])
                opening = min(1, max(0, frame - 520) / 60)
                if opening:
                    poly("#ff5a3c", [(450, top + 55), (490, top + 55 - 13 * opening), (530, top + 55),
                                     (490, top + 55 + 13 * opening)])
                    circle("#ffe3a0", 490, top + 55, 6 * opening)
            bright = 1 + min(1, max(0, frame - 180) / 300) * .5
            flame = 236 - min(70, max(0, frame - 180) / 3) + math.sin(frame / 25) * 4
            screen.blit(glow, P(490 - 200, flame - 200))
            circle("#c9542f", 490, flame, 13 * bright + math.sin(frame / 5))
            circle("#ffd9a0", 490, flame, 7 * bright)
            broken = max(0, frame - 890 - D)
            for cx, cy, shape, row, lag, spin, drift in chunks:
                age = max(0, broken - lag)
                turn, x, y = spin * age, cx + drift * age, cy + .2 * age * age
                co, si = math.cos(turn), math.sin(turn)
                points = [(x + u * co - v * si, y + u * si + v * co) for u, v in shape]
                poly("#6c63b5", points)
                if age:
                    pygame.draw.lines(screen, "#0c0a14", True, [P(*q) for q in points], max(1, int(2 * S)))
                if row == 0:
                    pygame.draw.line(screen, "#a69cf0", P(*points[0]), P(*points[1]), max(2, int(3 * S)))
            if broken:
                for x, vx, up, size in pebbles:
                    rect("#6b6191", x + vx * broken, 300 - up * broken + .22 * broken * broken, size, size)
                dust_surface.fill((0, 0, 0, 0))
                for k in range(18):
                    age = max(0, broken - k % 9)
                    if age:
                        where = P((k * 79) % 760 - 20 + math.sin(k) * age * .5, 306 - age * (.4 + k % 4 * .25))
                        pygame.draw.circle(dust_surface, (150, 135, 160, max(0, int(50 - age * 1.2))),
                                           where, int((4 + age * .35) * S))
                screen.blit(dust_surface, (0, 0))
                jolt = max(0, 18 - broken) / 2
                ox += random.uniform(-jolt, jolt) * S
                oy += random.uniform(-jolt, jolt) * S
            px = min(230, -30 + frame * 1.7)
            fall = max(0, broken - 4)
            walking = px < 230
            bob = abs(math.sin(frame / 7)) * 4 if walking else math.sin(frame / 22)
            py = 272 - bob + .3 * fall * fall
            for k in (-1, 1):
                swing = math.sin(frame / 5 + k * 1.6) * 6 if walking else k * 2 + fall * k / 4
                pygame.draw.line(screen, "#2fbfa9", P(px + 11 + k * 5, py + 23), P(px + 11 + k * 5 + swing, py + 28),
                                 max(2, int(4 * S)))
            rect("#5eead4", px, py, 22, 28, 11)
            if frame % 170 > 6:
                circle("#ffffff", px + 14, py + 10, 6)
                circle("#1d1a3d", px + 16, py + 9 - min(3, max(0, frame - 260) / 40), 3)
            zoom = 1 + .14 * min(1, max(0, frame - 190) / 480) + .09 * min(1, max(0, frame - 890 - D) / 40)
            if zoom > 1:
                w, h = int(SW / zoom), int(SH / zoom)
                focus = P(360 + 80 * min(1, max(0, frame - 450) / 200), 188 + 32 * min(1, max(0, frame - 780 - D) / 60))
                view = pygame.Rect(0, 0, w, h)
                view.center = focus
                view.clamp_ip(screen.get_rect())
                pygame.transform.smoothscale(screen.subsurface(view), (SW, SH), camera_image)
                screen.blit(camera_image, (0, 0))
            flare(190, (frame - 520) / 20 if frame < 560 else 1 - (frame - 560) / 50)
            split(max(0, 14 - abs(frame - 866)) / 2)
            film()
            if frame < 70:
                last_game.set_alpha(int(255 * (1 - frame / 70)))
                screen.blit(last_game, (0, 0))
            ox, oy = BX, BY
            if frame < 190:
                alpha = min((frame - 20) * 4, (190 - frame) * 8)
                place(end_logo, 128, 1 + max(0, 60 - frame) / 90 - .4 * max(0, frame - 145) / 45, alpha, (frame - 80) / 60)
                show(small, f"DEATHS  {deaths}", "#9b93c4", 176, alpha - 60)
            spoken = [line for line in lines if frame >= line[0]]
            if spoken and frame < 890 + D:
                begin, who, text, color = spoken[-1]
                age = frame - begin
                panel = pygame.Surface((SW, int(42 * S)), pygame.SRCALPHA)
                panel.fill((5, 4, 12, min(190, age * 16)))
                screen.blit(panel, (0, BY + 314 * S))
                show(small, who, color, 318, age * 12)
                show(words, text[:age // 2], "#f4ead2", 333, 255)
                if age % 6 == 0 and age // 2 < len(text):
                    sfx("tick")
        elif frame < 1390 + D:
            if not playing:
                playing = True
                if has_song:
                    pygame.mixer.music.play(-1)
            age = (frame - 910 - D) % 80
            kick = max(0, 12 - age) / 2
            ox += random.uniform(-kick, kick) * S
            oy += random.uniform(-kick, kick) * S
            trailer(frame - 910 - D)
            split(max(0, 9 - age) * .8)
            film()
        else:
            since = frame - 1390 - D
            if not playing:
                playing = True
                if has_song:
                    pygame.mixer.music.play(-1)
            jolt = max(0, 24 - since) / 2
            ox += random.uniform(-jolt, jolt) * S
            oy += random.uniform(-jolt, jolt) * S
            screen.blit(glow, P(160, -50))
            for i in range(90):
                age = (since * (1 + i % 3) + i * 41) % 400
                circle("#ff8a4c", (i * 89) % 720 + math.sin(age / 30 + i) * 10, 380 - age, .8 + i % 3 * .7)
            slam = max(0, 18 - since) / 18
            for k in range(14):
                angle = k * math.pi / 7 + since / 240
                ray = pygame.Color("#2a060a")
                pygame.draw.polygon(screen, ray, [P(360, 140), P(360 + math.cos(angle) * 620, 140 + math.sin(angle) * 620),
                                                  P(360 + math.cos(angle + .13) * 620, 140 + math.sin(angle + .13) * 620)])
            if since < 18:
                image = slams[max(0, since)]
                screen.blit(image, image.get_rect(center=(SW / 2 + ox - BX, BY + 138 * S + oy - BY)))
            else:
                place(name_logo, 138, 1 + min(since - 18, 600) * .00018, 255, ((since - 40) % 220) / 55)
            for radius in (since * 14, since * 14 - 120):
                if 0 < radius < 620:
                    pygame.draw.circle(screen, "#f0b430", P(360, 138), int(radius * S), max(1, int(3 * S)))
            line = min(1, since / 45)
            rect("#f0b430", 360 - 230 * line, 186, 460 * line, 2)
            rect("#cd1620", 360 - 180 * line, 191, 360 * line, 3)
            place(sub_logo, 219, 1 + max(0, 80 - since) / 100, (since - 55) * 8, (since - 100) / 50)
            flare(186, 1 - abs(since - 58) / 40)
            if since > 130 and since % 80 < 55:
                show(small, "PRESS ENTER", "#f0b430", 310, 255)
            film()
            veil((255, 214, 150), 255 - since * 14)
        pygame.display.flip()
        clock.tick_busy_loop(60)
        await asyncio.sleep(0)
async def main():
    global n, best, finished, deaths
    clock = pygame.time.Clock()
    await intro(clock)
    await menu(clock)
    stop_music()
    load()
    paused = False
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (paused and event.type == pygame.KEYDOWN and event.key == pygame.K_q):
                pygame.quit()
                sys.exit()
            if event.type == pygame.WINDOWFOCUSLOST:
                paused = True
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                paused = not paused
            if event.key == pygame.K_r and not paused:
                load()
        if paused:
            draw(paused=True)
            clock.tick(30)
            await asyncio.sleep(0)
            continue
        step(pygame.key.get_pressed())
        if finished:
            finished = False
            await outro(clock)
            n = best = 0
            deaths = 0
            write_save()
            await menu(clock)
            stop_music()
            load()
        draw()
        clock.tick_busy_loop(60)
        await asyncio.sleep(0)
if __name__ == "__main__":
    asyncio.run(main())