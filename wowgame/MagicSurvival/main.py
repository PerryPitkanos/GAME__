import pygame
import random
import math
import sys

from settings import (
    WIDTH, HEIGHT, FPS, WHITE, BLACK, DARK_GRAY,
    RED, CYAN, BLUE, YELLOW, ORANGE, UPGRADE_INFO
)
from assets_loader import load_all_assets, update_music
from entities import (
    Player, Enemy, Projectile, Explosion, ManaGem,
    generate_ground_spots, draw_tiled_background
)
from ui import menu_screen, pause_menu

pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Magic Survival Clone")
clock = pygame.time.Clock()

fonts = (
    pygame.font.SysFont("arial", 18),
    pygame.font.SysFont("arial", 24, bold=True),
    pygame.font.SysFont("arial", 42, bold=True),
)
font_sm, font_md, font_lg = fonts

def game_loop(char_data, zone_data, sprites):
    player = Player(char_data, sprites["heroes"][char_data["skin"]])
    spots = generate_ground_spots()
    enemies = []
    projectiles = []
    explosions = []
    gems = []

    for _ in range(35):
        gems.append(ManaGem(random.randint(-700, 700), random.randint(-700, 700), random.choice([5, 15])))

    start_ticks = pygame.time.get_ticks()
    paused_ticks = 0
    spawn_timer = 0
    banner_timer = 180

    choosing = False
    choices = []

    running = True
    while running:
        dt = clock.tick(FPS)
        update_music()
        now = pygame.time.get_ticks() - paused_ticks
        elapsed_sec = (now - start_ticks) // 1000
        minutes = elapsed_sec / 60.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not choosing:
                    t_pause_start = pygame.time.get_ticks()
                    action = pause_menu(screen, clock, fonts, player)
                    paused_ticks += pygame.time.get_ticks() - t_pause_start
                    if action == "menu":
                        return
                    elif action == "quit":
                        pygame.quit()
                        sys.exit()

                elif event.key in (pygame.K_SPACE, pygame.K_LSHIFT) and not choosing:
                    player.trigger_dash(now, pygame.key.get_pressed(), pygame.mouse.get_pos())

                elif choosing:
                    idx = -1
                    if event.key == pygame.K_1:
                        idx = 0
                    elif event.key == pygame.K_2:
                        idx = 1
                    elif event.key == pygame.K_3:
                        idx = 2
                    if 0 <= idx < len(choices):
                        key = choices[idx]
                        if key == "heal":
                            player.max_hp += 15
                            player.hp = min(player.max_hp, player.hp + int(player.max_hp * 0.4))
                        else:
                            player.spells[key] += 1
                        choosing = False

        if choosing:
            paused_ticks += dt
        else:
            keys = pygame.key.get_pressed()
            mouse_buttons = pygame.mouse.get_pressed()
            mx, my = pygame.mouse.get_pos()

            player.move(keys, now, dt)

            spawn_delay = max(160, int(880 - minutes * 150))
            if now - spawn_timer > spawn_delay and len(enemies) < 135:
                angle = random.uniform(0, math.tau)
                dist = max(WIDTH, HEIGHT) * 0.65
                ex = player.x + math.cos(angle) * dist
                ey = player.y + math.sin(angle) * dist
                enemies.append(Enemy(ex, ey, minutes, zone_data["enemy_hp_mult"], sprites))
                spawn_timer = now

            is_firing = mouse_buttons[0] or keys[pygame.K_f]
            aim_angle = math.atan2(my - HEIGHT // 2, mx - WIDTH // 2)

            lvl_mb = player.spells["magic_bolt"]
            if is_firing and lvl_mb > 0 and now - player.timers["magic_bolt"] > max(220, 620 - lvl_mb * 55):
                count = 1 + (lvl_mb // 2)
                for i in range(count):
                    spread = (i - (count - 1) / 2) * 0.16 + random.uniform(-0.03, 0.03)
                    ang = aim_angle + spread
                    projectiles.append(
                        Projectile(player.x, player.y, math.cos(ang), math.sin(ang), 14 + lvl_mb * 5, 9, 4, CYAN)
                    )
                player.timers["magic_bolt"] = now

            lvl_fb = player.spells["fireball"]
            if is_firing and lvl_fb > 0 and now - player.timers["fireball"] > max(850, 1900 - lvl_fb * 160):
                ang = aim_angle + random.uniform(-0.06, 0.06)
                projectiles.append(
                    Projectile(player.x, player.y, math.cos(ang), math.sin(ang), 34 + lvl_fb * 15, 6, 8, ORANGE, explosive=True)
                )
                player.timers["fireball"] = now

            lvl_ez = player.spells["electric_zone"]
            ez_radius = 75 + lvl_ez * 18
            if lvl_ez > 0 and now - player.timers["electric_zone"] > 350:
                for e in enemies:
                    if math.hypot(e.x - player.x, e.y - player.y) <= ez_radius + e.radius:
                        e.hp -= 6 + lvl_ez * 4
                player.timers["electric_zone"] = now

            lvl_sat = player.spells["satellite"]
            if lvl_sat > 0:
                player.sat_angle += 0.04 + lvl_sat * 0.005
                sat_count = min(5, lvl_sat)
                orbit_r = 95
                for i in range(sat_count):
                    a = player.sat_angle + (math.tau / sat_count) * i
                    sx = player.x + math.cos(a) * orbit_r
                    sy = player.y + math.sin(a) * orbit_r
                    for e in enemies:
                        if math.hypot(e.x - sx, e.y - sy) < e.radius + 9:
                            e.hp -= 2 + lvl_sat
            for p in projectiles[:]:
                p.update()
                if p.life <= 0:
                    projectiles.remove(p)
                    continue
                for e in enemies:
                    if math.hypot(p.x - e.x, p.y - e.y) < e.radius + p.radius:
                        if p.explosive:
                            boom_r = 75 + lvl_fb * 10
                            explosions.append(Explosion(p.x, p.y, boom_r))
                            for other in enemies:
                                if math.hypot(other.x - p.x, other.y - p.y) <= boom_r:
                                    other.hp -= p.damage
                        else:
                            e.hp -= p.damage
                        if p in projectiles:
                            projectiles.remove(p)
                        break

            for e in enemies[:]:
                e.update(player, now, dt)
                if e.hp <= 0:
                    gems.append(ManaGem(e.x, e.y, e.xp_value))
                    enemies.remove(e)
                elif math.hypot(e.x - player.x, e.y - player.y) > 1300:
                    enemies.remove(e)

            for g in gems[:]:
                dist = math.hypot(g.x - player.x, g.y - player.y)
                if dist < player.pickup_radius:
                    g.x += (player.x - g.x) * 0.15
                    g.y += (player.y - g.y) * 0.15
                if dist < player.radius + 8:
                    gems.remove(g)
                    if player.add_xp(g.value):
                        choosing = True
                        pool = list(UPGRADE_INFO.keys())
                        random.shuffle(pool)
                        choices = pool[:3]

            if player.hp <= 0:
                running = False

        cam_x = player.x - WIDTH // 2
        cam_y = player.y - HEIGHT // 2

        draw_tiled_background(screen, cam_x, cam_y, zone_data, spots)

        if player.spells["electric_zone"] > 0:
            ez_r = 75 + player.spells["electric_zone"] * 18
            pygame.draw.circle(screen, (80, 180, 220), (WIDTH // 2, HEIGHT // 2), ez_r, 1)

        for g in gems:
            g.draw(screen, cam_x, cam_y)
        for e in enemies:
            e.draw(screen, cam_x, cam_y)
        for p in projectiles:
            p.draw(screen, cam_x, cam_y)
        for ex in explosions[:]:
            ex.draw(screen, cam_x, cam_y)
            if ex.timer <= 0:
                explosions.remove(ex)

        if player.spells["satellite"] > 0:
            sat_count = min(5, player.spells["satellite"])
            for i in range(sat_count):
                a = player.sat_angle + (math.tau / sat_count) * i
                sx = int(WIDTH // 2 + math.cos(a) * 95)
                sy = int(HEIGHT // 2 + math.sin(a) * 95)
                pygame.draw.circle(screen, YELLOW, (sx, sy), 8)

        player.draw(screen, now)

        if not choosing:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.circle(screen, CYAN, (mx, my), 9, 1)
            pygame.draw.line(screen, CYAN, (mx - 13, my), (mx + 13, my), 1)
            pygame.draw.line(screen, CYAN, (mx, my - 13), (mx, my + 13), 1)

        if banner_timer > 0:
            b_txt = font_lg.render(zone_data["name"], True, WHITE)
            screen.blit(b_txt, (WIDTH // 2 - b_txt.get_width() // 2, HEIGHT // 2 - 110))
            pygame.draw.line(screen, WHITE, (WIDTH // 2 - 140, HEIGHT // 2 - 55), (WIDTH // 2 + 140, HEIGHT // 2 - 55), 2)
            banner_timer -= 1

        pygame.draw.rect(screen, (25, 28, 32), (0, 0, WIDTH, 44))
        xp_ratio = player.xp / player.xp_to_next
        pygame.draw.rect(screen, BLUE, (0, 40, int(WIDTH * xp_ratio), 4))

        lvl_txt = font_md.render(f"Lv. {player.level}", True, CYAN)
        screen.blit(lvl_txt, (16, 10))

        mins, secs = divmod(elapsed_sec, 60)
        time_txt = font_md.render(f"{mins:02d} : {secs:02d}", True, WHITE)
        screen.blit(time_txt, (WIDTH // 2 - time_txt.get_width() // 2, 10))

        if choosing:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            screen.blit(overlay, (0, 0))

            head = font_md.render("ПОВЫШЕНИЕ УРОВНЯ (нажми 1, 2 или 3)", True, YELLOW)
            screen.blit(head, (WIDTH // 2 - head.get_width() // 2, 160))

            for i, key in enumerate(choices):
                y = 230 + i * 130
                name, desc = UPGRADE_INFO[key]
                lvl_str = "" if key == "heal" else f" (Lv.{player.spells[key]} -> {player.spells[key] + 1})"
                pygame.draw.rect(screen, DARK_GRAY, (40, y, WIDTH - 80, 105), border_radius=8)
                pygame.draw.rect(screen, CYAN, (40, y, WIDTH - 80, 105), 2, border_radius=8)

                t1 = font_md.render(f"[{i + 1}] {name}{lvl_str}", True, YELLOW)
                t2 = font_sm.render(desc, True, WHITE)
                screen.blit(t1, (60, y + 18))
                screen.blit(t2, (60, y + 58))

        pygame.display.flip()

    screen.fill(BLACK)
    mins, secs = divmod(elapsed_sec, 60)
    over = font_lg.render("ВЫ ПОГИБЛИ", True, RED)
    res = font_md.render(f"Время выживания: {mins:02d}:{secs:02d} | Уровень: {player.level}", True, WHITE)
    screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 60))
    screen.blit(res, (WIDTH // 2 - res.get_width() // 2, HEIGHT // 2 + 10))
    pygame.display.flip()
    pygame.time.wait(2500)

if __name__ == "__main__":
    sprites = load_all_assets()
    while True:
        chosen_class, chosen_zone = menu_screen(screen, clock, fonts, sprites)
        if chosen_class is None:
            break
        game_loop(chosen_class, chosen_zone, sprites)
    pygame.quit()
