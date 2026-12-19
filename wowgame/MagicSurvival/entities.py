import pygame
import random
import math
from settings import WIDTH, HEIGHT, BLACK, RED, GREEN, CYAN, YELLOW, ORANGE

class Player:
    def __init__(self, char_data, hero_anims):
        self.x = 0.0
        self.y = 0.0
        self.radius = 14
        self.char_name = char_data["name"]
        self.speed = 3.5 * char_data["speed_mult"]
        self.max_hp = char_data["hp"]
        self.hp = self.max_hp
        self.pickup_radius = 75

        self.level = 1
        self.xp = 0
        self.xp_to_next = 30

        self.spells = {
            "magic_bolt": 0,
            "electric_zone": 0,
            "fireball": 0,
            "satellite": 0,
        }
        self.spells[char_data["start_spell"]] = 1

        self.timers = {"magic_bolt": 0, "electric_zone": 0, "fireball": 0}
        self.sat_angle = 0.0

        # Параметры рывка (Dash)
        self.dash_cooldown = 2200   # перезарядка 2.2 сек
        self.dash_duration = 160    # длительность рывка 0.16 сек
        self.last_dash = -3000
        self.dash_dx = 0.0
        self.dash_dy = 0.0

        self.anims = hero_anims
        self.direction = "down"
        self.anim_index = 1
        self.anim_timer = 0

    def trigger_dash(self, now, keys, mouse_pos):
        if now - self.last_dash >= self.dash_cooldown:
            dx, dy = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx += 1

            # Если игрок стоит на месте — рывок в сторону курсора мыши
            if dx == 0 and dy == 0:
                dx = mouse_pos[0] - WIDTH // 2
                dy = mouse_pos[1] - HEIGHT // 2

            length = math.hypot(dx, dy)
            if length > 0:
                self.dash_dx = dx / length
                self.dash_dy = dy / length
                self.last_dash = now

    def is_dashing(self, now):
        return (now - self.last_dash) < self.dash_duration

    def move(self, keys, now, dt=16):
        if self.is_dashing(now):
            dash_speed = self.speed * 3.4
            self.x += self.dash_dx * dash_speed
            self.y += self.dash_dy * dash_speed
            return

        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1

        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            self.x += (dx / length) * self.speed
            self.y += (dy / length) * self.speed

            if abs(dx) > abs(dy):
                self.direction = "left" if dx < 0 else "right"
            else:
                self.direction = "up" if dy < 0 else "down"

            self.anim_timer += dt
            if self.anim_timer >= 130:
                self.anim_timer = 0
                self.anim_index = (self.anim_index + 1) % len(self.anims[self.direction])
        else:
            self.anim_index = 1

    def add_xp(self, amount):
        self.xp += amount
        if self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = int(self.xp_to_next * 1.35)
            return True
        return False

    def draw(self, surface, now=0, custom_pos=None):
        cx, cy = custom_pos if custom_pos else (WIDTH // 2, HEIGHT // 2)

        # Свечение вокруг героя во время рывка
        if custom_pos is None and self.is_dashing(now):
            pygame.draw.circle(surface, CYAN, (cx, cy), 26, 2)

        frames = self.anims[self.direction]
        img = frames[self.anim_index % len(frames)]
        rect = img.get_rect(center=(cx, cy))
        surface.blit(img, rect)

        if custom_pos is None:
            bar_w = 34
            hp_ratio = max(0, self.hp / self.max_hp)
            pygame.draw.rect(surface, RED, (cx - bar_w // 2, cy + 24, bar_w, 4))
            pygame.draw.rect(surface, GREEN, (cx - bar_w // 2, cy + 24, int(bar_w * hp_ratio), 4))

            # Полоска перезарядки рывка (голубая под HP)
            dash_ratio = min(1.0, (now - self.last_dash) / self.dash_cooldown)
            pygame.draw.rect(surface, (40, 45, 50), (cx - bar_w // 2, cy + 30, bar_w, 3))
            pygame.draw.rect(surface, CYAN if dash_ratio >= 1.0 else YELLOW, (cx - bar_w // 2, cy + 30, int(bar_w * dash_ratio), 3))

class Enemy:
    def __init__(self, x, y, minutes, hp_mult, sprites_dict):
        self.x = x
        self.y = y
        is_big = random.random() < (0.15 + minutes * 0.03)

        if is_big:
            self.frames = sprites_dict["medusa"]
            self.radius = 22
            self.speed = 1.25 + minutes * 0.12
            base_hp = 70
            self.xp_value = 15
            self.default_faces_left = False
        else:
            self.frames = sprites_dict["skeleton"]
            self.radius = 15
            self.speed = 1.85 + minutes * 0.14
            base_hp = 22
            self.xp_value = 5
            self.default_faces_left = True

        self.max_hp = int(base_hp * (1 + minutes * 0.5) * hp_mult)
        self.hp = self.max_hp
        self.damage = int((16 if is_big else 9) * (1 + minutes * 0.22))
        self.last_attack = 0

        self.anim_index = random.randint(0, len(self.frames) - 1)
        self.anim_timer = 0
        self.flip_x = False

    def update(self, player, now, dt):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            if self.default_faces_left:
                self.flip_x = dx > 0
            else:
                self.flip_x = dx < 0

        self.anim_timer += dt
        if self.anim_timer >= 120:
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(self.frames)

        # Во время рывка герой неуязвим к ударам врагов
        if not player.is_dashing(now):
            if dist < self.radius + player.radius and now - self.last_attack > 550:
                player.hp -= self.damage
                self.last_attack = now

    def draw(self, surface, cam_x, cam_y):
        sx = int(self.x - cam_x)
        sy = int(self.y - cam_y)
        if -60 <= sx <= WIDTH + 60 and -60 <= sy <= HEIGHT + 60:
            img = self.frames[self.anim_index]
            if self.flip_x:
                img = pygame.transform.flip(img, True, False)
            rect = img.get_rect(center=(sx, sy))
            surface.blit(img, rect)

class Projectile:
    def __init__(self, x, y, dx, dy, damage, speed, radius, color, explosive=False):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.damage = damage
        self.speed = speed
        self.radius = radius
        self.color = color
        self.explosive = explosive
        self.life = 120

    def update(self):
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        self.life -= 1

    def draw(self, surface, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        pygame.draw.circle(surface, self.color, (sx, sy), self.radius)

class Explosion:
    def __init__(self, x, y, max_r):
        self.x = x
        self.y = y
        self.max_r = max_r
        self.timer = 15

    def draw(self, surface, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        r = int(self.max_r * (1 - self.timer / 15))
        pygame.draw.circle(surface, ORANGE, (sx, sy), r, 3)
        self.timer -= 1

class ManaGem:
    def __init__(self, x, y, value):
        self.x = x
        self.y = y
        self.value = value
        self.color = YELLOW if value >= 15 else CYAN
        self.radius = 5 if value >= 15 else 3

    def draw(self, surface, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        if -10 <= sx <= WIDTH + 10 and -10 <= sy <= HEIGHT + 10:
            pygame.draw.circle(surface, self.color, (sx, sy), self.radius)

def generate_ground_spots():
    spots = []
    for _ in range(180):
        spots.append((random.randint(0, 1000), random.randint(0, 1000), random.randint(15, 45)))
    return spots

def draw_tiled_background(surface, cam_x, cam_y, zone, spots):
    surface.fill(zone["bg"])
    tile = 1000
    start_tx = int(cam_x // tile) - 1
    start_ty = int(cam_y // tile) - 1
    for tx in range(start_tx, start_tx + 3):
        for ty in range(start_ty, start_ty + 3):
            ox = tx * tile - cam_x
            oy = ty * tile - cam_y
            for sx, sy, sr in spots:
                pygame.draw.circle(surface, zone["spot"], (int(ox + sx), int(oy + sy)), sr)
