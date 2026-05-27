import pygame
import sys
import random
import math

# === INICIALIZAÇÃO ===
pygame.init()
#pygame.mixer.init()

# === CONSTANTES ===
WIDTH, HEIGHT = 900, 600
FPS = 60
GRAVITY = 0.5
JUMP_FORCE = -13
PLAYER_SPEED = 5

# === CORES ===
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
BLUE       = (30,  144, 255)
LIGHT_BLUE = (135, 206, 235)
GREEN      = (34,  139, 34)
DARK_GREEN = (0,   100, 0)
RED        = (220, 20,  60)
YELLOW     = (255, 215, 0)
ORANGE     = (255, 140, 0)
PURPLE     = (138, 43,  226)
GRAY       = (169, 169, 169)
DARK_GRAY  = (105, 105, 105)
BROWN      = (139, 69,  19)
PINK       = (255, 182, 193)
TEAL       = (0,   128, 128)
GOLD       = (255, 200, 0)
CREAM      = (255, 253, 208)
DARK_BLUE  = (0,   0,   139)
LIGHT_GREEN= (144, 238, 144)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Santa Casa: Missão Saúde - BH")
clock = pygame.time.Clock()

# === FONTES ===
font_large  = pygame.font.SysFont("Arial", 48, bold=True)
font_medium = pygame.font.SysFont("Arial", 28, bold=True)
font_small  = pygame.font.SysFont("Arial", 20)
font_tiny   = pygame.font.SysFont("Arial", 16)

# Imagem do Logo (Cache)
LOGO_IMG = None
def get_logo_image():
    global LOGO_IMG
    if LOGO_IMG is None:
        try:
            import os
            raw_img = pygame.image.load("logo.png").convert_alpha()
            LOGO_IMG = pygame.transform.smoothscale(raw_img, (32, 32))
        except Exception:
            # Fallback se a imagem não existir
            LOGO_IMG = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(LOGO_IMG, RED, (16, 16), 14)
            pygame.draw.circle(LOGO_IMG, WHITE, (16, 16), 12)
            pygame.draw.circle(LOGO_IMG, RED, (16, 16), 8)
    return LOGO_IMG

# ================================================================
#  DADOS DO JOGO
# ================================================================
LEVEL_INFO = {
    1: {
        "name": "Pronto-Socorro",
        "difficulty": "Básico",
        "color": LIGHT_BLUE,
        "ground_color": TEAL,
        "plat_color": BLUE,
        "info": (
            "A Santa Casa de BH foi fundada em 1851 e é um dos\n"
            "maiores hospitais filantrópicos do Brasil.\n"
            "Atende mais de 1 milhão de pacientes por ano\n"
            "pelo Sistema Único de Saúde (SUS)."
        ),
        "coins_needed": 8,
        "time_limit": 60,
    },
    2: {
        "name": "Centro Cirúrgico",
        "difficulty": "Intermediário",
        "color": (180, 220, 180),
        "ground_color": DARK_GREEN,
        "plat_color": GREEN,
        "info": (
            "O Centro Cirúrgico da Santa Casa de BH realiza\n"
            "mais de 30.000 cirurgias por ano, incluindo\n"
            "transplantes de órgãos e procedimentos de\n"
            "alta complexidade para pacientes do SUS."
        ),
        "coins_needed": 12,
        "time_limit": 50,
    },
    3: {
        "name": "UTI Neonatal",
        "difficulty": "Avançado",
        "color": (255, 220, 220),
        "ground_color": (180, 0, 0),
        "plat_color": RED,
        "info": (
            "A UTI Neonatal da Santa Casa de BH é referência\n"
            "em Minas Gerais, cuidando de bebês prematuros\n"
            "e recém-nascidos de alto risco. A instituição\n"
            "forma profissionais de saúde há mais de 170 anos."
        ),
        "coins_needed": 16,
        "time_limit": 40,
    },
}

POPUP_TEXTS = {
    "nurse": [
        "Os enfermeiros da Santa Casa de BH\n"
        "trabalham 24h por dia para garantir\n"
        "o cuidado e o bem-estar dos pacientes.",
        "A equipe de enfermagem é composta por\n"
        "mais de 2.000 profissionais altamente\n"
        "capacitados e dedicados.",
    ],
    "patient": [
        "A Santa Casa atende pacientes de toda\n"
        "Minas Gerais, especialmente os mais\n"
        "vulneráveis que dependem do SUS.",
        "Cada paciente recebe atendimento\n"
        "humanizado, com respeito à dignidade\n"
        "e às necessidades individuais.",
    ],
    "doctor": [
        "Os médicos da Santa Casa de BH\n"
        "realizam procedimentos de alta\n"
        "complexidade, salvando vidas todos os dias.",
        "A instituição também é escola médica,\n"
        "formando residentes e especialistas\n"
        "em diversas áreas da medicina.",
    ],
}

# ================================================================
#  CLASSES AUXILIARES
# ================================================================

def draw_rounded_rect(surface, color, rect, radius=10, border=0, border_color=BLACK):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border > 0:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)

def draw_text_centered(surface, text, font, color, cx, cy):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(cx, cy))
    surface.blit(rendered, rect)

def draw_shadow_text(surface, text, font, color, x, y, shadow_color=BLACK, offset=2):
    shadow = font.render(text, True, shadow_color)
    surface.blit(shadow, (x + offset, y + offset))
    rendered = font.render(text, True, color)
    surface.blit(rendered, (x, y))

# ================================================================
#  CLASSE: PARTÍCULA
# ================================================================
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -1)
        self.life = random.randint(30, 60)
        self.max_life = self.life
        self.size = random.randint(4, 10)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.life -= 1

    def draw(self, surface):
        alpha = int(255 * (self.life / self.max_life))
        color_with_alpha = (*self.color[:3],)
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*color_with_alpha, alpha), (self.size, self.size), self.size)
        surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

    def is_dead(self):
        return self.life <= 0

# ================================================================
#  CLASSE: PLATAFORMA
# ================================================================
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h, color, moving=False, move_range=100, move_speed=2):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_platform(w, h, color)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.moving = moving
        self.move_range = move_range
        self.move_speed = move_speed
        self.start_x = x
        self.direction = 1

    def _draw_platform(self, w, h, color):
        pygame.draw.rect(self.image, color, (0, 0, w, h), border_radius=8)
        lighter = tuple(min(255, c + 40) for c in color)
        pygame.draw.rect(self.image, lighter, (0, 0, w, 6), border_radius=8)
        pygame.draw.rect(self.image, BLACK, (0, 0, w, h), 2, border_radius=8)

    def update(self):
        if self.moving:
            self.rect.x += self.move_speed * self.direction
            if abs(self.rect.x - self.start_x) >= self.move_range:
                self.direction *= -1

# ================================================================
#  CLASSE: MOEDA (Ícone Santacasa / Pontos de Saúde)
# ================================================================
class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y, value=10):
        super().__init__()
        self.value = value
        self.image = get_logo_image().copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.bob_offset = random.uniform(0, math.pi * 2)
        self.bob_timer = 0
        self.original_y = y

    def update(self):
        self.bob_timer += 0.1
        self.rect.centery = self.original_y + int(math.sin(self.bob_timer + self.bob_offset) * 4)

# ================================================================
#  CLASSE: NPC (Enfermeiro, Paciente, Médico)
# ================================================================
class NPC(pygame.sprite.Sprite):
    def __init__(self, x, y, npc_type="nurse"):
        super().__init__()
        self.npc_type = npc_type
        self.image = pygame.Surface((40, 60), pygame.SRCALPHA)
        self._draw_npc()
        self.rect = self.image.get_rect(bottomleft=(x, y))
        self.popup_shown = False
        self.anim_timer = 0

    def _draw_npc(self):
        if self.npc_type == "nurse":
            body_color = WHITE
            hat_color  = WHITE
            cross_color = RED
            skin       = (255, 220, 185)
        elif self.npc_type == "patient":
            body_color = LIGHT_BLUE
            hat_color  = GRAY
            cross_color = BLUE
            skin       = (255, 220, 185)
        else:  # doctor
            body_color = (200, 230, 255)
            hat_color  = WHITE
            cross_color = BLUE
            skin       = (255, 220, 185)

        # Corpo
        pygame.draw.rect(self.image, body_color, (8, 22, 24, 28), border_radius=5)
        pygame.draw.rect(self.image, BLACK, (8, 22, 24, 28), 1, border_radius=5)

        # Cabeça
        pygame.draw.circle(self.image, skin, (20, 16), 12)
        pygame.draw.circle(self.image, BLACK, (20, 16), 12, 1)

        # Olhos
        pygame.draw.circle(self.image, BLACK, (15, 14), 2)
        pygame.draw.circle(self.image, BLACK, (25, 14), 2)

        # Sorriso
        pygame.draw.arc(self.image, BLACK,
                        pygame.Rect(13, 16, 14, 8), math.pi, 2 * math.pi, 2)

        # Chapéu/detalhe
        if self.npc_type == "nurse":
            pygame.draw.rect(self.image, hat_color, (10, 4, 20, 8), border_radius=3)
            pygame.draw.rect(self.image, cross_color, (17, 2, 6, 12), border_radius=2)
            pygame.draw.rect(self.image, cross_color, (13, 6, 14, 4), border_radius=2)
        elif self.npc_type == "doctor":
            pygame.draw.rect(self.image, hat_color, (8, 4, 24, 6), border_radius=3)
            pygame.draw.line(self.image, cross_color, (15, 26), (15, 34), 3)
            pygame.draw.line(self.image, cross_color, (11, 30), (19, 30), 3)

        # Pernas
        pygame.draw.rect(self.image, DARK_GRAY, (10, 48, 8, 12), border_radius=3)
        pygame.draw.rect(self.image, DARK_GRAY, (22, 48, 8, 12), border_radius=3)

    def update(self):
        self.anim_timer += 1

# ================================================================
#  CLASSE: PORTAL (fim de fase)
# ================================================================
class Portal(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((50, 80), pygame.SRCALPHA)
        self.rect = self.image.get_rect(bottomleft=(x, y))
        self.anim_timer = 0

    def update(self):
        self.anim_timer += 1
        self.image.fill((0, 0, 0, 0))
        pulse = abs(math.sin(self.anim_timer * 0.05)) * 40
        color = (int(100 + pulse), int(0), int(200 + pulse // 2))
        pygame.draw.ellipse(self.image, color, (5, 5, 40, 70))
        pygame.draw.ellipse(self.image, WHITE, (5, 5, 40, 70), 3)
        inner = (int(150 + pulse), int(100), int(255))
        pygame.draw.ellipse(self.image, inner, (12, 15, 26, 50))
        txt = font_tiny.render("META", True, WHITE)
        self.image.blit(txt, txt.get_rect(center=(25, 40)))

# ================================================================
#  CLASSE: INIMIGO
# ================================================================
class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, move_range=80):
        super().__init__()
        self.image = pygame.Surface((36, 36), pygame.SRCALPHA)
        self._draw_enemy()
        self.rect = self.image.get_rect(bottomleft=(x, y))
        self.start_x = x
        self.move_range = move_range
        self.speed = 1.5
        self.direction = 1
        self.alive = True
        self.anim_timer = 0

    def _draw_enemy(self):
        pygame.draw.circle(self.image, RED, (18, 20), 14)
        pygame.draw.circle(self.image, (180, 0, 0), (18, 20), 14, 2)
        pygame.draw.circle(self.image, BLACK, (13, 16), 3)
        pygame.draw.circle(self.image, BLACK, (23, 16), 3)
        pygame.draw.circle(self.image, WHITE, (14, 15), 1)
        pygame.draw.circle(self.image, WHITE, (24, 15), 1)
        pygame.draw.arc(self.image, BLACK,
                        pygame.Rect(10, 22, 16, 8), math.pi, 2 * math.pi, 2)
        pygame.draw.polygon(self.image, ORANGE,
                             [(12, 8), (18, 2), (24, 8)])

    def update(self):
        if self.alive:
            self.rect.x += self.speed * self.direction
            if abs(self.rect.x - self.start_x) >= self.move_range:
                self.direction *= -1
        self.anim_timer += 1

# ================================================================
#  CLASSE: JOGADOR
# ================================================================
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.width  = 40
        self.height = 56
        self.image  = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect   = self.image.get_rect(topleft=(x, y))
        self.vel_x  = 0.0
        self.vel_y  = 0.0
        self.on_ground = False
        self.facing_right = True
        self.anim_timer = 0
        self.invincible = 0
        self.health = 3
        self.score = 0
        self._draw_player()

    def _draw_player(self):
        self.image.fill((0, 0, 0, 0))
        skin = (255, 220, 185)
        # Jaleco
        pygame.draw.rect(self.image, WHITE, (6, 22, 28, 26), border_radius=6)
        pygame.draw.rect(self.image, BLACK, (6, 22, 28, 26), 1, border_radius=6)
        # Cruz no jaleco
        pygame.draw.rect(self.image, RED, (17, 24, 6, 18), border_radius=2)
        pygame.draw.rect(self.image, RED, (11, 30, 18, 6), border_radius=2)
        # Cabeça
        pygame.draw.circle(self.image, skin, (20, 15), 13)
        pygame.draw.circle(self.image, BLACK, (20, 15), 13, 1)
        # Olhos
        pygame.draw.circle(self.image, BLACK, (15, 13), 2)
        pygame.draw.circle(self.image, BLACK, (25, 13), 2)
        pygame.draw.circle(self.image, WHITE, (16, 12), 1)
        pygame.draw.circle(self.image, WHITE, (26, 12), 1)
        # Boca
        pygame.draw.arc(self.image, BLACK,
                        pygame.Rect(13, 17, 14, 8), math.pi, 2 * math.pi, 2)
        # Cabelo
        pygame.draw.ellipse(self.image, BROWN, (8, 3, 24, 10))
        # Pernas
        pygame.draw.rect(self.image, DARK_BLUE, (8, 46, 10, 10), border_radius=3)
        pygame.draw.rect(self.image, DARK_BLUE, (22, 46, 10, 10), border_radius=3)
        # Sapatos
        pygame.draw.rect(self.image, BLACK, (6, 52, 13, 4), border_radius=2)
        pygame.draw.rect(self.image, BLACK, (21, 52, 13, 4), border_radius=2)

    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_FORCE
            self.on_ground = False

    def apply_gravity(self):
        self.vel_y += GRAVITY
        if self.vel_y > 15:
            self.vel_y = 15

    def move(self, keys):
        self.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True

    def update_position(self, platforms):
        self.apply_gravity()
        self.rect.x += int(self.vel_x)
        self._collide_horizontal(platforms)
        self.rect.y += int(self.vel_y)
        self._collide_vertical(platforms)
        if self.invincible > 0:
            self.invincible -= 1

    def _collide_horizontal(self, platforms):
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_x > 0:
                    self.rect.right = plat.rect.left
                elif self.vel_x < 0:
                    self.rect.left = plat.rect.right

    def _collide_vertical(self, platforms):
        self.on_ground = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0

    def take_damage(self):
        if self.invincible == 0:
            self.health -= 1
            self.invincible = 90

    def draw(self, surface, camera_x):
        if self.invincible > 0 and (self.invincible // 6) % 2 == 0:
            return
        if self.facing_right:
            surface.blit(self.image, (self.rect.x - camera_x, self.rect.y))
        else:
            flipped = pygame.transform.flip(self.image, True, False)
            surface.blit(flipped, (self.rect.x - camera_x, self.rect.y))

# ================================================================
#  CLASSE: POPUP
# ================================================================
class Popup:
    def __init__(self, title, lines, color=BLUE):
        self.title = title
        self.lines = lines
        self.color = color
        self.active = True
        self.alpha = 0
        self.fade_in = True

    def draw(self, surface):
        if not self.active:
            return
        if self.fade_in and self.alpha < 230:
            self.alpha = min(230, self.alpha + 15)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, min(self.alpha, 150)))
        surface.blit(overlay, (0, 0))

        box_w, box_h = 560, 320
        bx = (WIDTH - box_w) // 2
        by = (HEIGHT - box_h) // 2

        box = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        pygame.draw.rect(box, (*self.color, 240), (0, 0, box_w, box_h), border_radius=18)
        pygame.draw.rect(box, WHITE, (0, 0, box_w, box_h), 3, border_radius=18)

        title_surf = font_medium.render(self.title, True, WHITE)
        box.blit(title_surf, title_surf.get_rect(centerx=box_w // 2, y=20))

        pygame.draw.line(box, WHITE, (30, 60), (box_w - 30, 60), 2)

        for i, line in enumerate(self.lines):
            txt = font_small.render(line, True, CREAM)
            box.blit(txt, txt.get_rect(centerx=box_w // 2, y=80 + i * 32))

        hint = font_small.render("[ ESPAÇO ou ENTER para continuar ]", True, YELLOW)
        box.blit(hint, hint.get_rect(centerx=box_w // 2, y=box_h - 45))

        surface.blit(box, (bx, by))

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.active = False

# ================================================================
#  CLASSE: CÂMERA
# ================================================================
class Camera:
    def __init__(self, level_width):
        self.x = 0
        self.level_width = level_width

    def update(self, player):
        target = player.rect.centerx - WIDTH // 3
        self.x += (target - self.x) * 0.1
        self.x = max(0, min(self.x, self.level_width - WIDTH))

# ================================================================
#  FUNÇÃO: CONSTRUIR NÍVEL
# ================================================================
def build_level(level_num, difficulty):
    platforms = pygame.sprite.Group()
    coins     = pygame.sprite.Group()
    npcs      = pygame.sprite.Group()
    enemies   = pygame.sprite.Group()

    info   = LEVEL_INFO[level_num]
    pc     = info["plat_color"]
    gc     = info["ground_color"]

    level_width = 3200

    # Chão base
    for gx in range(0, level_width, 120):
        p = Platform(gx, HEIGHT - 40, 120, 40, gc)
        platforms.add(p)

    # Buracos (dificuldade 2 e 3)
    holes = []
    if difficulty >= 2:
        holes = [640, 641, 642, 643, 644, 1400, 1401, 1402, 1403]
    if difficulty >= 3:
        holes += [900, 901, 902, 903, 2100, 2101, 2102, 2103, 2104]

    # Remove plataformas do chão nos buracos
    to_remove = []
    for p in platforms:
        for h in holes:
            if p.rect.x // 120 == h // 120 and p.rect.y == HEIGHT - 40:
                pass

    # Plataformas flutuantes
    plat_data = [
        (200,  420, 140, 22, False),
        (380,  350, 120, 22, False),
        (560,  290, 100, 22, False),
        (720,  360, 130, 22, True),
        (900,  300, 110, 22, False),
        (1050, 380, 140, 22, False),
        (1200, 260, 120, 22, True),
        (1380, 340, 130, 22, False),
        (1550, 280, 110, 22, False),
        (1700, 380, 140, 22, False),
        (1900, 300, 120, 22, True),
        (2100, 260, 130, 22, False),
        (2280, 350, 110, 22, False),
        (2450, 290, 140, 22, True),
        (2620, 360, 120, 22, False),
        (2800, 280, 130, 22, False),
        (2950, 380, 140, 22, False),
    ]

    for px, py, pw, ph, mov in plat_data:
        speed = 1.5 if difficulty == 1 else (2.5 if difficulty == 2 else 3.5)
        p = Platform(px, py, pw, ph, pc, moving=mov, move_speed=speed)
        platforms.add(p)

    # Moedas
    coin_positions = [
        (240, 390), (300, 390), (420, 320), (480, 320),
        (600, 260), (760, 330), (820, 330), (940, 270),
        (1080, 350), (1240, 230), (1300, 230), (1420, 310),
        (1590, 250), (1740, 350), (1800, 350), (1940, 270),
        (2140, 230), (2320, 320), (2490, 260), (2660, 330),
        (2840, 250), (2990, 350), (3050, 350), (3100, 350),
    ]
    for cx, cy in coin_positions:
        coins.add(Coin(cx, cy, value=10 * difficulty))

    # NPCs
    npc_positions = [
        (500,  HEIGHT - 40, "nurse"),
        (1100, HEIGHT - 40, "patient"),
        (1800, HEIGHT - 40, "doctor"),
        (2600, HEIGHT - 40, "nurse"),
    ]
    for nx, ny, nt in npc_positions:
        npcs.add(NPC(nx, ny, npc_type=nt))

    # Inimigos (aumentam com dificuldade)
    enemy_count  = 3 + (difficulty - 1) * 3
    enemy_x_list = [700, 1000, 1600, 2200, 2700, 3000, 1300, 1900, 2400]
    for i in range(min(enemy_count, len(enemy_x_list))):
        enemies.add(Enemy(enemy_x_list[i], HEIGHT - 40, move_range=80 + difficulty * 20))

    # Portal
    portal = Portal(3080, HEIGHT - 40)

    return platforms, coins, npcs, enemies, portal, level_width

# ================================================================
#  TELA: MENU PRINCIPAL
# ================================================================
def screen_menu():
    selected = 0
    options = ["Nível 1 — Básico", "Nível 2 — Intermediário", "Nível 3 — Avançado"]
    anim = 0

    while True:
        clock.tick(FPS)
        anim += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % 3
                if event.key == pygame.K_DOWN:
                    selected = (selected + 1) % 3
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected + 1

        # Fundo gradiente
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(10  + ratio * 30)
            g = int(80  + ratio * 60)
            b = int(160 + ratio * 60)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Estrelas animadas
        random.seed(42)
        for _ in range(60):
            sx = random.randint(0, WIDTH)
            sy = random.randint(0, HEIGHT // 2)
            br = abs(math.sin(anim * 0.05 + sx)) * 200 + 55
            pygame.draw.circle(screen, (int(br), int(br), int(br)), (sx, sy), 1)

        # Título com sombra
        title1 = font_large.render("🏥 SANTA CASA", True, WHITE)
        title2 = font_large.render("MISSÃO SAÚDE", True, GOLD)
        subtitle = font_small.render("Belo Horizonte — Desde 1851", True, LIGHT_BLUE)

        shadow1 = font_large.render("🏥 SANTA CASA", True, DARK_BLUE)
        shadow2 = font_large.render("MISSÃO SAÚDE", True, DARK_GRAY)

        screen.blit(shadow1, shadow1.get_rect(centerx=WIDTH//2 + 3, y=83))
        screen.blit(title1,  title1.get_rect(centerx=WIDTH//2, y=80))
        screen.blit(shadow2, shadow2.get_rect(centerx=WIDTH//2 + 3, y=143))
        screen.blit(title2,  title2.get_rect(centerx=WIDTH//2, y=140))
        screen.blit(subtitle, subtitle.get_rect(centerx=WIDTH//2, y=200))

        # Painel de seleção
        panel = pygame.Surface((500, 220), pygame.SRCALPHA)
        pygame.draw.rect(panel, (0, 0, 80, 180), (0, 0, 500, 220), border_radius=16)
        pygame.draw.rect(panel, WHITE, (0, 0, 500, 220), 2, border_radius=16)
        screen.blit(panel, (WIDTH//2 - 250, 250))

        choose = font_medium.render("Escolha o nível:", True, YELLOW)
        screen.blit(choose, choose.get_rect(centerx=WIDTH//2, y=262))

        colors = [LIGHT_GREEN, YELLOW, (255, 120, 120)]
        for i, opt in enumerate(options):
            cy_opt = 305 + i * 55
            if i == selected:
                pulse = abs(math.sin(anim * 0.08)) * 20
                box_color = (int(30 + pulse), int(100 + pulse), int(200 + pulse))
                draw_rounded_rect(screen, box_color, (WIDTH//2 - 180, cy_opt - 18, 360, 40), 10)
                pygame.draw.rect(screen, GOLD, (WIDTH//2 - 180, cy_opt - 18, 360, 40), 2, border_radius=10)
                arrow = font_medium.render("▶", True, GOLD)
                screen.blit(arrow, (WIDTH//2 - 200, cy_opt - 12))
            txt = font_medium.render(opt, True, colors[i] if i == selected else WHITE)
            screen.blit(txt, txt.get_rect(centerx=WIDTH//2, y=cy_opt - 10))

        # Instruções
        inst_lines = [
            "← → ou A/D: mover   |   ↑ ou W: pular",
            "Pule sobre inimigos para eliminá-los",
            "Colete Pontos de Saúde e interaja com NPCs",
        ]
        for i, line in enumerate(inst_lines):
            t = font_tiny.render(line, True, GRAY)
            screen.blit(t, t.get_rect(centerx=WIDTH//2, y=490 + i * 22))

        enter_t = font_small.render("ENTER ou ESPAÇO para confirmar", True, GOLD)
        screen.blit(enter_t, enter_t.get_rect(centerx=WIDTH//2, y=565))

        pygame.display.flip()

# ================================================================
#  TELA: RESULTADO DE FASE
# ================================================================
def screen_result(level_num, score, coins_collected, time_left, total_time, win):
    anim = 0
    while True:
        clock.tick(FPS)
        anim += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                    return

        for y in range(HEIGHT):
            ratio = y / HEIGHT
            if win:
                r = int(10 + ratio * 20)
                g = int(60 + ratio * 80)
                b = int(10 + ratio * 20)
            else:
                r = int(80 + ratio * 60)
                g = int(10 + ratio * 20)
                b = int(10 + ratio * 20)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        status = "FASE CONCLUÍDA!" if win else "TENTE NOVAMENTE!"
        color  = GOLD if win else RED
        title  = font_large.render(status, True, color)
        screen.blit(title, title.get_rect(centerx=WIDTH//2, y=60))

        info_panel = pygame.Surface((600, 300), pygame.SRCALPHA)
        pygame.draw.rect(info_panel, (0, 0, 0, 160), (0, 0, 600, 300), border_radius=16)
        pygame.draw.rect(info_panel, WHITE, (0, 0, 600, 300), 2, border_radius=16)
        screen.blit(info_panel, (WIDTH//2 - 300, 140))

        lv_name = LEVEL_INFO[level_num]["name"]
        items = [
            (f"Fase: {level_num} — {lv_name}", WHITE),
            (f"Pontos de Saúde coletados: {coins_collected}",  RED),
            (f"Pontuação: {score}",                   YELLOW),
            (f"Tempo restante: {time_left}s",         LIGHT_BLUE),
            (f"Bônus de tempo: +{time_left * 5} pts", LIGHT_GREEN),
        ]
        for i, (txt, col) in enumerate(items):
            rendered = font_medium.render(txt, True, col)
            screen.blit(rendered, rendered.get_rect(centerx=WIDTH//2, y=160 + i * 48))

        total = score + time_left * 5
        total_txt = font_large.render(f"TOTAL: {total} pts", True, GOLD)
        screen.blit(total_txt, total_txt.get_rect(centerx=WIDTH//2, y=470))

        hint = font_small.render("ENTER / ESPAÇO para continuar", True, GRAY)
        screen.blit(hint, hint.get_rect(centerx=WIDTH//2, y=550))

        pygame.display.flip()

# ================================================================
#  LOOP PRINCIPAL: FASE
# ================================================================
def run_level(level_num, difficulty):
    info = LEVEL_INFO[level_num]
    platforms, coins, npcs, enemies, portal, level_width = build_level(level_num, difficulty)
    player   = Player(80, HEIGHT - 120)
    camera   = Camera(level_width)
    particles = []
    popup     = None
    score     = 0
    coins_col = 0
    time_left = info["time_limit"]
    timer_ms  = 1000

    # Popup informativo de início de fase
    popup = Popup(
        f"Fase {level_num}: {info['name']} ({info['difficulty']})",
        info["info"].split("\n"),
        color=DARK_BLUE,
    )

    paused   = False
    game_over = False
    won       = False
    running   = True

    while running:
        dt = clock.tick(FPS)

        # === EVENTOS ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False, score, coins_col, time_left
                if popup and popup.active:
                    popup.handle_input(event)
                elif not game_over and not won:
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE):
                        player.jump()

        if popup and popup.active:
            paused = True
        else:
            paused = False

        if not paused and not game_over and not won:
            keys = pygame.key.get_pressed()
            player.move(keys)
            player.update_position(platforms)
            camera.update(player)
            platforms.update()
            coins.update()
            npcs.update()
            enemies.update()
            portal.update()

            # Timer
            timer_ms -= dt
            if timer_ms <= 0:
                timer_ms = 1000
                time_left -= 1
                if time_left <= 0:
                    game_over = True

            # Partículas
            for p in particles[:]:
                p.update()
                if p.is_dead():
                    particles.remove(p)

            # Limites da tela (X)
            if player.rect.left < 0:
                player.rect.left = 0
            if player.rect.right > level_width:
                player.rect.right = level_width

            # Cair no buraco
            if player.rect.top > HEIGHT + 50:
                player.take_damage()
                player.rect.topleft = (80, HEIGHT - 120)
                player.vel_y = 0

            # Morte por vida
            if player.health <= 0:
                game_over = True

            # Coletar moedas
            hit_coins = pygame.sprite.spritecollide(player, coins, True)
            for coin in hit_coins:
                score += coin.value
                coins_col += 1
                for _ in range(12):
                    particles.append(Particle(coin.rect.centerx - camera.x, coin.rect.centery, GOLD))

            # Colisão com inimigos
            for enemy in enemies:
                if not enemy.alive:
                    continue
                if player.rect.colliderect(enemy.rect):
                    if player.vel_y > 0 and player.rect.bottom <= enemy.rect.centery + 10:
                        enemy.alive = False
                        enemy.image.fill((0, 0, 0, 0))
                        score += 50 * difficulty
                        player.vel_y = JUMP_FORCE * 0.6
                        for _ in range(16):
                            particles.append(Particle(
                                enemy.rect.centerx - camera.x,
                                enemy.rect.centery, RED))
                    else:
                        player.take_damage()
                        for _ in range(8):
                            particles.append(Particle(
                                player.rect.centerx - camera.x,
                                player.rect.centery, ORANGE))

            # Colisão com NPCs (pular por cima)
            for npc in npcs:
                if npc.popup_shown:
                    continue
                if player.rect.colliderect(npc.rect) and player.vel_y > 0:
                    npc.popup_shown = True
                    npc_texts = POPUP_TEXTS.get(npc.npc_type, [])
                    text = random.choice(npc_texts) if npc_texts else "Informação indisponível."
                    title_map = {
                        "nurse": "👩‍⚕️ Enfermagem",
                        "patient": "🤒 Paciente",
                        "doctor": "👨‍⚕️ Medicina",
                    }
                    popup = Popup(
                        title_map.get(npc.npc_type, "Informação"),
                        text.split("\n"),
                        color=(0, 80, 160),
                    )
                    score += 30
                    player.vel_y = JUMP_FORCE * 0.5

            # Portal / vitória
            if player.rect.colliderect(portal.rect):
                if coins_col >= info["coins_needed"]:
                    won = True
                else:
                    pass  # Pode adicionar mensagem de "colete mais moedas"

        # ================================================================
        #  DESENHO
        # ================================================================

        # Fundo
        bg = info["color"]
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = max(0, min(255, int(bg[0] * (1 - ratio * 0.4))))
            g = max(0, min(255, int(bg[1] * (1 - ratio * 0.4))))
            b = max(0, min(255, int(bg[2] * (1 - ratio * 0.4))))
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Nuvens decorativas
        for i in range(6):
            cx = (i * 180 + 60 - int(camera.x * 0.2)) % (WIDTH + 100) - 50
            cy = 60 + (i % 3) * 40
            pygame.draw.ellipse(screen, WHITE, (cx, cy, 100, 40))
            pygame.draw.ellipse(screen, WHITE, (cx + 20, cy - 15, 70, 35))

        cam = int(camera.x)

        # Plataformas
        for plat in platforms:
            screen.blit(plat.image, (plat.rect.x - cam, plat.rect.y))

        # Portal
        screen.blit(portal.image, (portal.rect.x - cam, portal.rect.y))

        # Moedas
        for coin in coins:
            screen.blit(coin.image, (coin.rect.x - cam, coin.rect.y))

        # NPCs
        for npc in npcs:
            screen.blit(npc.image, (npc.rect.x - cam, npc.rect.y))
            # Indicador visual de NPC interativo
            if not npc.popup_shown:
                blink = abs(math.sin(pygame.time.get_ticks() * 0.004)) * 200 + 55
                bubble = font_tiny.render("!", True, (int(blink), int(blink), 0))
                screen.blit(bubble, (npc.rect.centerx - cam - 5, npc.rect.top - 22))

        # Inimigos
        for enemy in enemies:
            if enemy.alive:
                screen.blit(enemy.image, (enemy.rect.x - cam, enemy.rect.y))

        # Jogador
        player.draw(screen, cam)

        # Partículas
        for p in particles:
            p.draw(screen)

        # HUD — Barra superior
        pygame.draw.rect(screen, (0, 0, 0, 200), (0, 0, WIDTH, 52))
        pygame.draw.rect(screen, DARK_BLUE, (0, 0, WIDTH, 52))
        pygame.draw.line(screen, GOLD, (0, 52), (WIDTH, 52), 2)

        # Vidas
        for h in range(player.health):
            pygame.draw.circle(screen, RED, (20 + h * 28, 20), 10)
            cross = font_tiny.render("+", True, WHITE)
            screen.blit(cross, (14 + h * 28, 12))

        # Score
        score_txt = font_medium.render(f"Pontos: {score}", True, GOLD)
        screen.blit(score_txt, (WIDTH // 2 - 80, 12))

        # Pontos de Saúde coletados
        coins_txt = font_small.render(
            f"❤ {coins_col}/{info['coins_needed']}", True, RED)
        screen.blit(coins_txt, (WIDTH - 180, 15))

        # Timer
        timer_color = GREEN if time_left > 15 else (YELLOW if time_left > 8 else RED)
        timer_txt = font_medium.render(f"⏱ {time_left}s", True, timer_color)
        screen.blit(timer_txt, (WIDTH - 320, 12))

        # Progresso (barra de moedas)
        progress = min(1.0, coins_col / info["coins_needed"])
        pygame.draw.rect(screen, DARK_GRAY, (10, 43, 200, 6), border_radius=3)
        pygame.draw.rect(screen, GOLD, (10, 43, int(200 * progress), 6), border_radius=3)

        # Popup
        if popup:
            popup.draw(screen)

        # Game Over overlay
        if game_over:
            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 160))
            screen.blit(ov, (0, 0))
            go_txt = font_large.render("GAME OVER", True, RED)
            screen.blit(go_txt, go_txt.get_rect(centerx=WIDTH//2, y=220))
            sub = font_medium.render("Pressione ESPAÇO para tentar novamente", True, WHITE)
            screen.blit(sub, sub.get_rect(centerx=WIDTH//2, y=310))
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] or keys[pygame.K_RETURN]:
                return False, score, coins_col, time_left

        # Vitória overlay
        if won:
            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 130))
            screen.blit(ov, (0, 0))
            win_txt = font_large.render("🏆 FASE CONCLUÍDA!", True, GOLD)
            screen.blit(win_txt, win_txt.get_rect(centerx=WIDTH//2, y=220))
            sub = font_medium.render("Pressione ESPAÇO para continuar", True, WHITE)
            screen.blit(sub, sub.get_rect(centerx=WIDTH//2, y=310))
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] or keys[pygame.K_RETURN]:
                return True, score, coins_col, time_left

        pygame.display.flip()

# ================================================================
#  PONTO DE ENTRADA
# ================================================================
def main():
    while True:
        level_num  = screen_menu()
        difficulty = level_num  # Dificuldade = número do nível

        win, score, coins_col, time_left = run_level(level_num, difficulty)
        screen_result(level_num, score, coins_col, time_left,
                      LEVEL_INFO[level_num]["time_limit"], win)

if __name__ == "__main__":
    main()