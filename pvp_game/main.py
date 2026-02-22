import pygame
import sys
import random
import os

pygame.init()
WIN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = WIN.get_size()
pygame.display.set_caption("2D PvP Game")

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
FPS = 60
FONT = pygame.font.SysFont('Arial', 24)
SMALL = pygame.font.SysFont('Arial', 20)
STAT_FONT = pygame.font.SysFont('Arial', 26, bold=True)

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(_SCRIPT_DIR, "game imgs")  # uses your folder with a space
_PRINTED_MISS = set()

# Robust image discovery that tolerates different run working directories
def _candidates_for(stem, side):
    names = [
        f"{stem}_{side}.png",
        f"{stem}_{side}.PNG",
        f"{stem}_{side}.webp",
        f"{stem}_{side}.jpg",
        f"{stem}_{side}.jpeg",
    ]
    bases = [
        ASSETS_DIR,
        _SCRIPT_DIR,         # script directory
        os.getcwd(),         # current working directory (e.g., PyCharm config)
    ]
    for base in bases:
        for name in names:
            yield os.path.join(base, name)

def load_image_any(stem, side):
    for path in _candidates_for(stem, side):
        if os.path.isfile(path):
            try:
                return pygame.image.load(path).convert_alpha()
            except Exception as e:
                if path not in _PRINTED_MISS:
                    print(f"[IMG ERROR] Failed to load {path}: {e}")
                    _PRINTED_MISS.add(path)
                return None
    key = f"{stem}_{side}"
    if key not in _PRINTED_MISS:
        tried = list(_candidates_for(stem, side))
        print(f"[IMG MISSING] Could not find image for {stem} ({side}). Tried: {', '.join(tried)}")
        _PRINTED_MISS.add(key)
    return None

# Character stats
CHARACTERS = {
    "Snail":      {"health": 200, "speed": 2, "ability": "larger projectile"},
    "Bird":       {"health": 100, "speed": 6, "ability": "fly"},            # uses Hawk_* images
    "Bear":       {"health": 150, "speed": 3, "ability": "melee dash"},
    "Crocodile":  {"health": 120, "speed": 5, "ability": "one shot melee"},            # uses Croc_* images
    "Snake":      {"health":  80, "speed": 3, "ability": "poison projectile"},
    "Cheetah":    {"health":  70, "speed": 8, "ability": "speed boost"},
}

# Map character -> base filename stem for images
IMAGE_NAME = {
    "Snail": "Snail",
    "Bird": "Hawk",          # Hawk art
    "Bear": "Bear",
    "Crocodile": "Croc",     # Croc art
    "Snake": "Snake",
    "Cheetah": "Cheetah",
}

EDGE_WALLS = [
    pygame.Rect(0, 0, WIDTH, 10),                # Top
    pygame.Rect(0, HEIGHT - 10, WIDTH, 10),      # Bottom
    pygame.Rect(0, 0, 10, HEIGHT),               # Left
    pygame.Rect(WIDTH - 10, 0, 10, HEIGHT),      # Right
]

def i(x): return int(x)

ARENAS = {
    "Simple Maze": EDGE_WALLS + [
        pygame.Rect(i(WIDTH*0.10), i(HEIGHT*0.10), i(WIDTH*0.35), 10),
        pygame.Rect(i(WIDTH*0.55), i(HEIGHT*0.10), i(WIDTH*0.35), 10),
        pygame.Rect(i(WIDTH*0.10), i(HEIGHT*0.90), i(WIDTH*0.35), 10),
        pygame.Rect(i(WIDTH*0.55), i(HEIGHT*0.90), i(WIDTH*0.35), 10),
        pygame.Rect(i(WIDTH*0.10), i(HEIGHT*0.10), 10, i(HEIGHT*0.35)),
        pygame.Rect(i(WIDTH*0.10), i(HEIGHT*0.55), 10, i(HEIGHT*0.35)),
        pygame.Rect(i(WIDTH*0.90-10), i(HEIGHT*0.10), 10, i(HEIGHT*0.35)),
        pygame.Rect(i(WIDTH*0.90-10), i(HEIGHT*0.55), 10, i(HEIGHT*0.35)),
        pygame.Rect(i(WIDTH*0.20), i(HEIGHT*0.20), i(WIDTH*0.60), 10),
        pygame.Rect(i(WIDTH*0.20), i(HEIGHT*0.80), i(WIDTH*0.60), 10),
        pygame.Rect(i(WIDTH*0.20), i(HEIGHT*0.20), 10, i(HEIGHT*0.25)),
        pygame.Rect(i(WIDTH*0.20), i(HEIGHT*0.55), 10, i(HEIGHT*0.25)),
        pygame.Rect(i(WIDTH*0.80-10), i(HEIGHT*0.20), 10, i(HEIGHT*0.25)),
        pygame.Rect(i(WIDTH*0.80-10), i(HEIGHT*0.55), 10, i(HEIGHT*0.25)),
        pygame.Rect(i(WIDTH*0.50), i(HEIGHT*0.20), 10, i(HEIGHT*0.10)),
        pygame.Rect(i(WIDTH*0.50), i(HEIGHT*0.70), 10, i(HEIGHT*0.10)),
        pygame.Rect(i(WIDTH*0.30), i(HEIGHT*0.30), i(WIDTH*0.15), 10),
        pygame.Rect(i(WIDTH*0.55), i(HEIGHT*0.30), i(WIDTH*0.15), 10),
        pygame.Rect(i(WIDTH*0.30), i(HEIGHT*0.70), i(WIDTH*0.15), 10),
        pygame.Rect(i(WIDTH*0.55), i(HEIGHT*0.70), i(WIDTH*0.15), 10),
        pygame.Rect(i(WIDTH*0.30), i(HEIGHT*0.30), 10, i(HEIGHT*0.40)),
        pygame.Rect(i(WIDTH*0.70-10), i(HEIGHT*0.30), 10, i(HEIGHT*0.40)),
        pygame.Rect(i(WIDTH*0.30), i(HEIGHT*0.48), i(WIDTH*0.10), 10),
        pygame.Rect(i(WIDTH*0.60), i(HEIGHT*0.48), i(WIDTH*0.10), 10),
        pygame.Rect(i(WIDTH*0.40), i(HEIGHT*0.40), i(WIDTH*0.20), 10),
        pygame.Rect(i(WIDTH*0.40), i(HEIGHT*0.60), i(WIDTH*0.20), 10),
        pygame.Rect(i(WIDTH*0.50), i(HEIGHT*0.45), 10, i(HEIGHT*0.10)),
    ]
}

WALLS = []

# ---------- Image helpers ----------
def load_image(path):
    try:
        surf = pygame.image.load(path).convert_alpha()
        return surf
    except Exception:
        return None


def get_char_images(character, size):
    """
    Returns dict {'R': surface, 'L': surface} scaled to `size`.
    Looks for images in "game imgs" (next to this script) and also tries
    script dir & working dir. If one side missing, mirrors the other.
    """
    stem = IMAGE_NAME[character]
    img_r = load_image_any(stem, "R")
    img_l = load_image_any(stem, "L")

    if img_r is None and img_l is not None:
        img_r = pygame.transform.flip(img_l, True, False)
    if img_l is None and img_r is not None:
        img_l = pygame.transform.flip(img_r, True, False)

    if img_r is None and img_l is None:
        dummy = pygame.Surface(size, pygame.SRCALPHA)
        dummy.fill((255, 0, 255, 180))
        return {'R': dummy, 'L': dummy}

    img_r = pygame.transform.smoothscale(img_r, size)
    img_l = pygame.transform.smoothscale(img_l, size)
    return {'R': img_r, 'L': img_l}

# Helper for left-aligned cartoon layered stat text
def draw_cartoon_text_left(surface, text, font, topleft, base_color=(255, 230, 80)):
    x, y = topleft
    # four-way shadow/outline
    for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
        s = font.render(text, True, (0, 0, 0))
        surface.blit(s, (x + dx, y + dy))
    # inner dark layer
    s2 = font.render(text, True, (30, 100, 40))
    surface.blit(s2, (x, y))
    # bright top fill
    s3 = font.render(text, True, base_color)
    surface.blit(s3, (x, y))

def draw_layered_text(surface, text, font, center, base_color=(255, 230, 80)):
    """Center-aligned cartoon/outlined text used for big titles."""
    x, y = center
    shadow_offsets = [(-6, -6), (6, -6), (-6, 6), (6, 6)]
    for dx, dy in shadow_offsets:
        s = font.render(text, True, (0, 0, 0))
        surface.blit(s, (x - s.get_width()//2 + dx, y - s.get_height()//2 + dy))
    s2 = font.render(text, True, (30, 100, 40))
    surface.blit(s2, (x - s2.get_width()//2, y - s2.get_height()//2))
    s3 = font.render(text, True, base_color)
    surface.blit(s3, (x - s3.get_width()//2, y - s3.get_height()//2))

def build_jungle_bg(width, height):
    """Procedurally create the cartoon jungle background as a Surface."""
    bg = pygame.Surface((width, height), pygame.SRCALPHA)

    # Sky gradient
    for y in range(height):
        t = y / max(1, height)
        r = int(180 - 60*t)
        g = int(230 - 40*t)
        b = int(200 - 90*t)
        pygame.draw.line(bg, (r, g, b), (0, y), (width, y))

    # Ground band
    ground_h = int(height * 0.18)
    pygame.draw.rect(bg, (40, 120, 60), (0, height - ground_h, width, ground_h))

    # Canopy blobs at top
    import random as _rnd
    _rnd.seed(42)
    for _ in range(42):
        w = _rnd.randint(int(width*0.06), int(width*0.14))
        h = _rnd.randint(int(height*0.05), int(height*0.12))
        x = _rnd.randint(-int(width*0.05), width - w + int(width*0.05))
        y = _rnd.randint(-int(height*0.02), int(height*0.12))
        color = _rnd.choice([(24, 100, 44), (28, 110, 50), (20, 90, 40)])
        pygame.draw.ellipse(bg, color, (x, y, w, h))

    # Vines with simple leaf clusters
    for x0 in range(100, width, 220):
        vine_color = (22, 80, 42)
        x, y = x0, -20
        dy = int(height*0.08)
        points = []
        while y < height - ground_h:
            points.append((x, y))
            x += _rnd.choice([-20, -10, 10, 20])
            y += dy
        if len(points) > 1:
            pygame.draw.lines(bg, vine_color, False, points, 6)
        for (lx, ly) in points[1::2]:
            pygame.draw.ellipse(bg, (34, 140, 60), (lx-26, ly-10, 52, 20))
            pygame.draw.ellipse(bg, (30, 120, 52), (lx-18, ly+6, 40, 16))

    # Foreground bushes
    for _ in range(22):
        w = _rnd.randint(int(width*0.06), int(width*0.12))
        h = _rnd.randint(int(height*0.06), int(height*0.12))
        x = _rnd.randint(-40, width - w + 40)
        y = _rnd.randint(height - ground_h - h//2, height - int(ground_h*0.2))
        pygame.draw.ellipse(bg, (18, 90, 38), (x, y, w, h))
        pygame.draw.ellipse(bg, (14, 78, 32), (x+12, y+6, int(w*0.8), int(h*0.7)))

    return bg

# --------- Gameplay background ---------
def build_gameplay_bg(width, height):
    """Create a different cartoon background for actual gameplay.
    Sky + distant hills + savanna ground with scattered bushes/rocks.
    """
    bg = pygame.Surface((width, height), pygame.SRCALPHA)

    # Sky gradient (blue to light)
    for y in range(height):
        t = y / max(1, height)
        r = int(120 - 40*t)
        g = int(180 - 60*t)
        b = int(240 - 80*t)
        pygame.draw.line(bg, (r, g, b), (0, y), (width, y))

    # Distant hills (soft layered arcs)
    import math, random as _rnd
    _rnd.seed(7)
    horizon = int(height * 0.62)
    for layer, col in enumerate([(90, 160, 100), (70, 140, 90), (52, 120, 78)]):
        base_y = horizon - layer * int(height*0.06)
        span = int(width * (1.2 - 0.2*layer))
        cx = width//2 + _rnd.randint(-80, 80)
        rx = span//2
        ry = int(height * (0.10 + 0.03*layer))
        # draw an arc-like series of ellipses to form gentle hills
        for i in range(-3, 4):
            ex = cx + i * int(rx*0.45) + _rnd.randint(-15, 15)
            ey = base_y + _rnd.randint(-10, 10)
            pygame.draw.ellipse(bg, col, (ex - rx, ey - ry, rx*2, ry*2))

    # Ground band (savanna)
    ground_h = int(height * 0.28)
    ground_top = height - ground_h
    pygame.draw.rect(bg, (210, 185, 120), (0, ground_top, width, ground_h))

    # Sparse grass clumps and small rocks on the ground
    for _ in range(60):
        gx = _rnd.randint(0, width)
        gy = _rnd.randint(ground_top + 6, height - 8)
        if _rnd.random() < 0.7:
            # grass tufts
            w = _rnd.randint(10, 26)
            h = _rnd.randint(6, 14)
            pygame.draw.ellipse(bg, (80, 150, 70), (gx, gy, w, h))
            pygame.draw.ellipse(bg, (60, 120, 60), (gx+4, gy+2, int(w*0.7), int(h*0.7)))
        else:
            # little rocks
            w = _rnd.randint(8, 14)
            h = _rnd.randint(6, 10)
            pygame.draw.ellipse(bg, (130, 120, 110), (gx, gy, w, h))
            pygame.draw.ellipse(bg, (115, 105, 98), (gx+2, gy+1, int(w*0.7), int(h*0.7)))

    return bg
# ---------- Game classes ----------
class Projectile:
    def __init__(self, x, y, vx, vy, color, damage, size):
        self.rect = pygame.Rect(x, y, size, size)
        self.vx = vx
        self.vy = vy
        self.color = color
        self.speed = 8
        self.damage = damage

    def move(self):
        self.rect.x += self.vx * self.speed
        self.rect.y += self.vy * self.speed

    def draw(self, win):
        pygame.draw.rect(win, self.color, self.rect)

class Player:
    def __init__(self, x, y, controls, color, character):
        size_map = {
            "Snail": (44, 35),
            "Bird": (50, 35),
            "Bear": (60, 35),
            "Crocodile": (60, 35),
            "Snake": (56, 35),
            "Cheetah": (60, 35),
        }
        width, height = size_map.get(character, (140, 140))
        self.rect = pygame.Rect(x, y, width, height)
        self.controls = controls
        self.color = color
        self.character = character
        self.max_health = CHARACTERS[character]["health"]
        self.health = self.max_health
        self.speed = CHARACTERS[character]["speed"]
        self.projectiles = []
        self.ability_used = False
        self.ability_timer = 0
        self.last_dir = (1, 0)  # default face right

        # load images for this character in both directions
        self.images = get_char_images(character, (width, height))
        self.face = 'R'

    def move(self, keys):
        old_position = self.rect.copy()
        dx = dy = 0
        if keys[self.controls["left"]]:
            self.rect.x -= self.speed
            dx, dy = -1, 0
        if keys[self.controls["right"]]:
            self.rect.x += self.speed
            dx, dy = 1, 0
        if keys[self.controls["up"]]:
            self.rect.y -= self.speed
            if dx == 0 and dy == 0:
                dx, dy = self.last_dir  # keep facing
        if keys[self.controls["down"]]:
            self.rect.y += self.speed
            if dx == 0 and dy == 0:
                dx, dy = self.last_dir

        # update facing from horizontal movement
        if dx != 0 or dy != 0:
            self.last_dir = (dx, dy)
            if dx < 0:
                self.face = 'L'
            elif dx > 0:
                self.face = 'R'

        for wall in WALLS:
            if self.rect.colliderect(wall):
                self.rect = old_position
                break

    def attack(self, other):
        # melee special cases
        if self.character == "Crocodile":
            if self.rect.colliderect(other.rect):
                other.health = 0
            return
        elif self.character == "Snake":
            self.speed = CHARACTERS[self.character]["speed"] + 2
            if self.rect.colliderect(other.rect):
                other.health -= 1
        if len(self.projectiles) > 5:
            return

        size = {"Bird": 10, "Cheetah": 10, "Snail": 25, "Bear": 25, "Snake": 12}.get(self.character, 15)
        damage = {"Bird": 10, "Cheetah": 10, "Snail": 20, "Bear": 20, "Snake": 12}.get(self.character, 10)
        vx, vy = self.last_dir
        if vx == 0 and vy == 0: vx = 1
        offset = 30
        spawn_x = max(0, min(WIDTH - size, self.rect.centerx + offset * vx))
        spawn_y = max(0, min(HEIGHT - size, self.rect.centery + offset * vy))
        self.projectiles.append(Projectile(spawn_x, spawn_y, vx, vy, self.color, damage, size))

    def draw(self, win):
        win.blit(self.images[self.face], self.rect.topleft)
        # health bar
        bar_width, bar_height = 60, 8
        bar_x = self.rect.x
        bar_y = self.rect.y - 14
        pygame.draw.rect(win, BLACK, (bar_x, bar_y, bar_width, bar_height))
        current_width = int(bar_width * (self.health / self.max_health))
        pygame.draw.rect(win, self.color, (bar_x, bar_y, current_width, bar_height))

# ---------- UI ----------
def draw_scoreboard(score1, score2, target):
    score_text = FONT.render(f"Score: {score1} - {score2} / {target}", True, BLACK)
    WIN.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 10))

def character_selection_screen():
    """
    Shows two sequential screens: Player 1 then Player 2.
    Displays _R image + stats in a clickable row for each character.
    """
    choices = list(CHARACTERS.keys())
    thumb_h = 90
    row_h = thumb_h + 16
    margin_x = 120
    gap_y = 14
    selection_bg = build_jungle_bg(WIDTH, HEIGHT)
    selection_title_font = pygame.font.SysFont("Arial", 64, bold=True)

    def pick_for_player(player_idx, color):
        while True:
            WIN.blit(selection_bg, (0, 0))
            draw_layered_text(WIN, f"Player {player_idx} Selection", selection_title_font, (WIDTH // 2, 60))

            rows = []
            y = 110
            for name in choices:
                stem = IMAGE_NAME[name]
                img_r = load_image_any(stem, "R")
                if img_r is None:
                    img_l = load_image_any(stem, "L")
                    if img_l is not None:
                        img_r = pygame.transform.flip(img_l, True, False)
                # thumbnail size
                if img_r is not None:
                    w = int(img_r.get_width() * (thumb_h / img_r.get_height()))
                    thumb = pygame.transform.smoothscale(img_r, (w, thumb_h))
                else:
                    w = thumb_h
                    thumb = pygame.Surface((w, thumb_h), pygame.SRCALPHA)
                    thumb.fill((220, 220, 220, 255))
                    pygame.draw.rect(thumb, (0, 0, 0), thumb.get_rect(), 2)

                # draw row
                row_width = int(WIDTH * 0.80)  # longer row box so stats fit comfortably
                row_rect = pygame.Rect(margin_x - 40, y, row_width, thumb_h)
                pygame.draw.rect(WIN, (245, 245, 245), row_rect, border_radius=12)
                pygame.draw.rect(WIN, (200, 200, 200), row_rect, 2, border_radius=12)
                WIN.blit(thumb, (margin_x, y))

                # stats
                stats = CHARACTERS[name]
                stat_str = f"{name}  |  HP {stats['health']}  |  SPD {stats['speed']}  |  Ability: {stats['ability']}"
                stat_x = margin_x + max(w, 160) + 20
                # approximate vertical centering using STAT_FONT metrics
                stat_y = y + thumb_h//2 - STAT_FONT.get_height()//2
                # draw layered/cartoon style text left-aligned
                # use team color as the bright fill to keep per-player feel
                draw_cartoon_text_left(WIN, stat_str, STAT_FONT, (stat_x, stat_y), base_color=color)

                rows.append((row_rect, name))
                y += row_h + gap_y

            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    m = pygame.mouse.get_pos()
                    for rect, name in rows:
                        if rect.collidepoint(m):
                            return name

    p1 = pick_for_player(1, RED)
    p2 = pick_for_player(2, BLUE)
    return p1, p2

def pause_menu():
    paused = True
    popup_width = WIDTH // 3
    popup_height = HEIGHT // 2 + 140
    popup_x = (WIDTH - popup_width) // 2
    popup_y = (HEIGHT - popup_height) // 2
    popup_rect = pygame.Rect(popup_x, popup_y, popup_width, popup_height)

    while paused:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    paused = False
                elif event.key == pygame.K_q:
                    pygame.quit(); sys.exit()

        pygame.draw.rect(WIN, (200, 200, 200), popup_rect)
        pygame.draw.rect(WIN, BLACK, popup_rect, 3)

        pause_text = FONT.render("Paused", True, BLACK)
        resume_text = FONT.render("Press R to Resume", True, BLACK)
        quit_text = FONT.render("Press Q to Quit", True, BLACK)

        WIN.blit(pause_text, (popup_x + popup_width // 2 - pause_text.get_width() // 2, popup_y + 30))
        WIN.blit(resume_text, (popup_x + 20, popup_y + 80))
        WIN.blit(quit_text, (popup_x + 20, popup_y + 120))
        pygame.display.update()

# ---------- Main ----------
def main():
    global WALLS

    def get_target_score():
        """New target score selection screen with title, jungle background,
        centered prompt, and clickable options 1, 3, 5, 7, 10.
        Returns the chosen target score as int.
        """
        # --- Fonts ---
        title_font = pygame.font.SysFont("Arial", 96, bold=True)
        prompt_font = pygame.font.SysFont("Arial", 48, bold=True)
        btn_font = pygame.font.SysFont("Arial", 44, bold=True)

        # --- Prebuild a cartoon jungle background on a surface ---
        bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        # Sky gradient
        for y in range(HEIGHT):
            t = y / max(1, HEIGHT)
            # soft teal-to-green gradient
            r = int(180 - 60*t)
            g = int(230 - 40*t)
            b = int(200 - 90*t)
            pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))

        # Ground band
        ground_h = int(HEIGHT * 0.18)
        pygame.draw.rect(bg, (40, 120, 60), (0, HEIGHT - ground_h, WIDTH, ground_h))

        # Canopy blobs at top
        import random as _rnd
        _rnd.seed(42)
        for _ in range(42):
            w = _rnd.randint(int(WIDTH*0.06), int(WIDTH*0.14))
            h = _rnd.randint(int(HEIGHT*0.05), int(HEIGHT*0.12))
            x = _rnd.randint(-int(WIDTH*0.05), WIDTH - w + int(WIDTH*0.05))
            y = _rnd.randint(-int(HEIGHT*0.02), int(HEIGHT*0.12))
            color = _rnd.choice([(24, 100, 44), (28, 110, 50), (20, 90, 40)])
            ellipse_rect = pygame.Rect(x, y, w, h)
            pygame.draw.ellipse(bg, color, ellipse_rect)

        # Vines with simple leaf clusters
        for x0 in range(100, WIDTH, 220):
            vine_color = (22, 80, 42)
            x = x0
            y = -20
            dy = int(HEIGHT*0.08)
            points = []
            while y < HEIGHT - ground_h:
                points.append((x, y))
                # wiggle
                x += _rnd.choice([-20, -10, 10, 20])
                y += dy
            if len(points) > 1:
                pygame.draw.lines(bg, vine_color, False, points, 6)
            # leaves along vine
            for (lx, ly) in points[1::2]:
                leaf_rect = pygame.Rect(lx-26, ly-10, 52, 20)
                pygame.draw.ellipse(bg, (34, 140, 60), leaf_rect)
                leaf_rect2 = pygame.Rect(lx-18, ly+6, 40, 16)
                pygame.draw.ellipse(bg, (30, 120, 52), leaf_rect2)

        # Foreground bushes
        for _ in range(22):
            w = _rnd.randint(int(WIDTH*0.06), int(WIDTH*0.12))
            h = _rnd.randint(int(HEIGHT*0.06), int(HEIGHT*0.12))
            x = _rnd.randint(-40, WIDTH- w + 40)
            y = _rnd.randint(HEIGHT - ground_h - h//2, HEIGHT - int(ground_h*0.2))
            pygame.draw.ellipse(bg, (18, 90, 38), (x, y, w, h))
            pygame.draw.ellipse(bg, (14, 78, 32), (x+12, y+6, int(w*0.8), int(h*0.7)))

        # --- Build buttons for the options ---
        options = [1, 3, 5, 7, 10]
        btn_w, btn_h = 120, 64
        gap = 28
        total_w = len(options)*btn_w + (len(options)-1)*gap
        start_x = (WIDTH - total_w)//2
        y_btn = int(HEIGHT*0.60)

        buttons = []
        for i, val in enumerate(options):
            rect = pygame.Rect(start_x + i*(btn_w+gap), y_btn, btn_w, btn_h)
            buttons.append((rect, val))

        # title & prompt positions
        title_y = int(HEIGHT*0.12)
        prompt_y = int(HEIGHT*0.38)

        # helper for layered "cartoon" title text
        def draw_layered_text(surface, text, font, center, base_color=(255, 230, 80)):
            x, y = center
            shadow_offsets = [(-6, -6), (6, -6), (-6, 6), (6, 6)]
            # heavy black outline/shadow
            for dx, dy in shadow_offsets:
                s = font.render(text, True, (0, 0, 0))
                surface.blit(s, (x - s.get_width()//2 + dx, y - s.get_height()//2 + dy))
            # inner dark green layer
            s2 = font.render(text, True, (30, 100, 40))
            surface.blit(s2, (x - s2.get_width()//2, y - s2.get_height()//2))
            # bright top fill
            s3 = font.render(text, True, base_color)
            surface.blit(s3, (x - s3.get_width()//2, y - s3.get_height()//2))

        clock = pygame.time.Clock()
        while True:
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    # number shortcuts
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        return 1
                    if event.key in (pygame.K_3, pygame.K_KP3):
                        return 3
                    if event.key in (pygame.K_5, pygame.K_KP5):
                        return 5
                    if event.key in (pygame.K_7, pygame.K_KP7):
                        return 7
                    if event.key in (pygame.K_0, pygame.K_KP0):
                        return 10
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = pygame.mouse.get_pos()
                    for rect, val in buttons:
                        if rect.collidepoint((mx, my)):
                            return val

            # draw background
            WIN.blit(bg, (0, 0))

            # title
            draw_layered_text(WIN, "Animal Battles", title_font, (WIDTH//2, title_y))

            # prompt
            prompt = prompt_font.render("Choose Target Score", True, (20, 40, 20))
            # add soft shadow
            WIN.blit(prompt, (WIDTH//2 - prompt.get_width()//2 + 3, prompt_y + 3))
            WIN.blit(prompt_font.render("Choose Target Score", True, (250, 255, 250)),
                      (WIDTH//2 - prompt.get_width()//2, prompt_y))

            # draw buttons
            mx, my = pygame.mouse.get_pos()
            for rect, val in buttons:
                hovered = rect.collidepoint((mx, my))
                # button base
                base_col = (60, 160, 90) if hovered else (46, 140, 80)
                outline = (20, 80, 40)
                pygame.draw.rect(WIN, base_col, rect, border_radius=12)
                pygame.draw.rect(WIN, outline, rect, 3, border_radius=12)
                # label
                label = btn_font.render(str(val), True, (255, 255, 255))
                WIN.blit(label, (rect.centerx - label.get_width()//2, rect.centery - label.get_height()//2))

            pygame.display.update()

    target_score = get_target_score()
    p1_char, p2_char = character_selection_screen()
    score1, score2 = 0, 0
    arena_name = "Simple Maze"
    WALLS = ARENAS[arena_name]
    game_bg = build_gameplay_bg(WIDTH, HEIGHT)

    p1_controls = {"left": pygame.K_a, "right": pygame.K_d, "up": pygame.K_w, "down": pygame.K_s, "attack": pygame.K_SPACE}
    p2_controls = {"left": pygame.K_LEFT, "right": pygame.K_RIGHT, "up": pygame.K_UP, "down": pygame.K_DOWN, "attack": pygame.K_RETURN}

    def get_valid_spawn(x_range, y_range, walls):
        for _ in range(1000):
            x = random.randint(*x_range)
            y = random.randint(*y_range)
            rect = pygame.Rect(x, y, 60, 60)
            if not any(rect.colliderect(w) for w in walls):
                return x, y
        return x_range[0], y_range[0]

    mid_x = WIDTH // 2
    x_margin = 100
    y_range = (50, HEIGHT - 100)
    p1_x, p1_y = get_valid_spawn((x_margin, mid_x - 60), y_range, WALLS)
    p2_x, p2_y = get_valid_spawn((mid_x + 10, WIDTH - x_margin - 60), y_range, WALLS)

    player1 = Player(p1_x, p1_y, p1_controls, RED, p1_char)
    player2 = Player(p2_x, p2_y, p2_controls, BLUE, p2_char)

    clock = pygame.time.Clock()
    run = True
    while run:
        clock.tick(FPS)
        keys = pygame.key.get_pressed()
        current_time = pygame.time.get_ticks()

        # Abilities
        if keys[pygame.K_e]:
            if player1.character == "Bird" and not player1.ability_used:
                player1.ability_used = True
                player1.rect.y = max(0, player1.rect.y - 200)
            elif player1.character == "Cheetah" and not player1.ability_used:
                player1.ability_used = True
                player1.speed += 3
                player1.ability_timer = current_time

        if keys[pygame.K_RSHIFT]:
            if player2.character == "Bird" and not player2.ability_used:
                player2.ability_used = True
                player2.rect.y = max(0, player2.rect.y - 200)
            elif player2.character == "Cheetah" and not player2.ability_used:
                player2.ability_used = True
                player2.speed += 3
                player2.ability_timer = current_time

        # speed boost expires (Cheetah)
        for p in (player1, player2):
            if p.character == "Cheetah" and p.ability_used:
                if current_time - p.ability_timer > 5000:
                    p.speed = CHARACTERS[p.character]["speed"]

        if keys[pygame.K_ESCAPE]:
            pause_menu()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        # reset base speeds each tick
        player1.speed = CHARACTERS[player1.character]["speed"]
        player2.speed = CHARACTERS[player2.character]["speed"]

        # movement + facing
        player1.move(keys)
        player2.move(keys)

        # attacks
        if keys[p1_controls["attack"]]:
            player1.attack(player2)
        if keys[p2_controls["attack"]]:
            player2.attack(player1)

        # projectile updates & collisions
        for self_p, other_p in [(player1, player2), (player2, player1)]:
            for proj in self_p.projectiles[:]:
                proj.move()
                hit_wall = any(proj.rect.colliderect(w) for w in WALLS)
                oob = (proj.rect.right < 0 or proj.rect.left > WIDTH or proj.rect.bottom < 0 or proj.rect.top > HEIGHT)
                if hit_wall or oob:
                    self_p.projectiles.remove(proj); continue
                if proj.rect.colliderect(other_p.rect):
                    other_p.health -= proj.damage
                    self_p.projectiles.remove(proj)

        # draw
        WIN.blit(game_bg, (0, 0))
        for wall in WALLS:
            pygame.draw.rect(WIN, GRAY, wall)
        player1.draw(WIN)
        player2.draw(WIN)
        for proj in player1.projectiles + player2.projectiles:
            proj.draw(WIN)
        draw_scoreboard(score1, score2, target_score)
        pygame.display.update()

        # round logic
        if player1.health <= 0 or player2.health <= 0:
            if player2.health <= 0: score1 += 1
            else: score2 += 1

            if score1 >= target_score or score2 >= target_score:
                final_winner = "Player 1" if score1 >= target_score else "Player 2"
                WIN.fill(WHITE)
                text = FONT.render(f"{final_winner} wins the match!", True, BLACK)
                WIN.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2))
                pygame.display.update()
                pygame.time.delay(3000)
                run = False
            else:
                # reset round
                player1.health = player1.max_health
                player2.health = player2.max_health
                player1.ability_used = False
                player2.ability_used = False
                p1_x, p1_y = get_valid_spawn((100, WIDTH // 2 - 60), (50, HEIGHT - 100), WALLS)
                p2_x, p2_y = get_valid_spawn((WIDTH // 2 + 10, WIDTH - 150), (50, HEIGHT - 100), WALLS)
                player1.rect.topleft = (p1_x, p1_y)
                player2.rect.topleft = (p2_x, p2_y)
                player1.projectiles.clear()
                player2.projectiles.clear()
                pygame.time.delay(800)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()