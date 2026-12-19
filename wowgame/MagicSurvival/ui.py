import pygame
import random
from settings import WIDTH, HEIGHT, FPS, WHITE, BLACK, DARK_GRAY, CYAN, YELLOW, GREEN, RED, SETTINGS, CLASSES, ZONES
from entities import Player
from assets_loader import play_next_track, update_music

def apply_audio_settings():
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(SETTINGS["music_vol"])

def settings_screen(screen, clock, fonts):
    font_sm, font_md, font_lg = fonts
    music_bar = pygame.Rect(80, 210, WIDTH - 160, 26)
    next_btn = pygame.Rect(140, 265, WIDTH - 280, 44)
    back_btn = pygame.Rect(140, 720, WIDTH - 280, 56)

    controls = [
        ("W A S D / Стрелки", "Движение персонажа"),
        ("ЛКМ (зажать) / F", "Стрельба по курсору"),
        ("ПРОБЕЛ / Shift", "Рывок (неуязвимость)"),
        ("1 / 2 / 3", "Выбор улучшения уровня"),
        ("ESC", "Пауза и настройки"),
    ]

    while True:
        update_music()
        screen.fill(BLACK)
        title = font_lg.render("НАСТРОЙКИ", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 75))

        m_pct = int(SETTINGS["music_vol"] * 100)
        screen.blit(font_md.render(f"Громкость музыки: {m_pct}%", True, YELLOW), (80, 170))
        pygame.draw.rect(screen, DARK_GRAY, music_bar, border_radius=6)
        fill_m = pygame.Rect(music_bar.x, music_bar.y, int(music_bar.width * SETTINGS["music_vol"]), music_bar.height)
        pygame.draw.rect(screen, YELLOW, fill_m, border_radius=6)
        pygame.draw.rect(screen, WHITE, music_bar, 2, border_radius=6)

        mx, my = pygame.mouse.get_pos()

        hov_next = next_btn.collidepoint(mx, my)
        pygame.draw.rect(screen, DARK_GRAY, next_btn, border_radius=8)
        pygame.draw.rect(screen, YELLOW if hov_next else CYAN, next_btn, 2, border_radius=8)
        n_lbl = font_sm.render("СЛЕДУЮЩИЙ ТРЕК (N)", True, YELLOW if hov_next else CYAN)
        screen.blit(n_lbl, (next_btn.centerx - n_lbl.get_width() // 2, next_btn.centery - n_lbl.get_height() // 2))

        ctrl_box = pygame.Rect(50, 345, WIDTH - 100, 335)
        pygame.draw.rect(screen, DARK_GRAY, ctrl_box, border_radius=12)
        pygame.draw.rect(screen, (80, 85, 95), ctrl_box, 2, border_radius=12)

        c_head = font_md.render("УПРАВЛЕНИЕ", True, CYAN)
        screen.blit(c_head, (WIDTH // 2 - c_head.get_width() // 2, 362))
        pygame.draw.line(screen, (70, 75, 85), (80, 400), (WIDTH - 80, 400), 1)

        for i, (key_name, action_desc) in enumerate(controls):
            y = 420 + i * 48
            k_txt = font_sm.render(key_name, True, YELLOW)
            d_txt = font_sm.render(action_desc, True, WHITE)
            screen.blit(k_txt, (75, y))
            screen.blit(d_txt, (WIDTH - 75 - d_txt.get_width(), y))

        hover_back = back_btn.collidepoint(mx, my)
        pygame.draw.rect(screen, DARK_GRAY, back_btn, border_radius=8)
        pygame.draw.rect(screen, YELLOW if hover_back else GREEN, back_btn, 2, border_radius=8)
        b_lbl = font_md.render("НАЗАД (ESC)", True, YELLOW if hover_back else GREEN)
        screen.blit(b_lbl, (back_btn.centerx - b_lbl.get_width() // 2, back_btn.centery - b_lbl.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)

        if pygame.mouse.get_pressed()[0]:
            if music_bar.inflate(0, 20).collidepoint(mx, my):
                SETTINGS["music_vol"] = max(0.0, min(1.0, (mx - music_bar.x) / music_bar.width))
                apply_audio_settings()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if next_btn.collidepoint(event.pos):
                    play_next_track()
                elif back_btn.collidepoint(event.pos):
                    return True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return True
                elif event.key == pygame.K_n:
                    play_next_track()
                elif event.key == pygame.K_LEFT:
                    SETTINGS["music_vol"] = round(max(0.0, SETTINGS["music_vol"] - 0.05), 2)
                    apply_audio_settings()
                elif event.key == pygame.K_RIGHT:
                    SETTINGS["music_vol"] = round(min(1.0, SETTINGS["music_vol"] + 0.05), 2)
                    apply_audio_settings()
def menu_screen(screen, clock, fonts, sprites):
    font_sm, font_md, font_lg = fonts
    selected_class = 0
    selected_zone = 0

    preview_players = [Player(c, sprites["heroes"][c["skin"]]) for c in CLASSES]
    menu_bg = sprites.get("menu_bg")

    particles = [
        [random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.4, 1.3), random.randint(1, 3)]
        for _ in range(45)
    ]

    btn_prev_class = pygame.Rect(50, 225, 44, 44)
    btn_next_class = pygame.Rect(WIDTH - 94, 225, 44, 44)
    btn_prev_zone = pygame.Rect(50, 445, 44, 44)
    btn_next_zone = pygame.Rect(WIDTH - 94, 445, 44, 44)

    btn_play = pygame.Rect(80, 585, WIDTH - 160, 62)
    btn_settings = pygame.Rect(80, 665, WIDTH - 160, 52)
    btn_quit = pygame.Rect(80, 735, WIDTH - 160, 52)

    while True:
        update_music()
        mx, my = pygame.mouse.get_pos()
        c = CLASSES[selected_class]
        z = ZONES[selected_zone]
        accent = c["accent"]

        if menu_bg:
            screen.blit(menu_bg, (0, 0))
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 115))
            screen.blit(dim, (0, 0))
        else:
            screen.fill(BLACK)

        for p in particles:
            p[1] -= p[2]
            if p[1] < -5:
                p[1] = HEIGHT + 5
                p[0] = random.randint(0, WIDTH)
            pygame.draw.circle(screen, accent, (int(p[0]), int(p[1])), p[3])

        title_shadow = font_lg.render("MAGIC SURVIVAL", True, (20, 22, 28))
        title = font_lg.render("MAGIC SURVIVAL", True, WHITE)
        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 58))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 55))
        pygame.draw.line(screen, accent, (120, 115), (WIDTH - 120, 115), 2)

        card_class = pygame.Rect(40, 140, WIDTH - 80, 245)
        pygame.draw.rect(screen, DARK_GRAY, card_class, border_radius=12)
        pygame.draw.rect(screen, accent, card_class, 2, border_radius=12)

        pedestal_center = (WIDTH // 2, 225)
        pygame.draw.circle(screen, (20, 22, 26), pedestal_center, 44)
        pygame.draw.circle(screen, accent, pedestal_center, 44, 1)

        p_obj = preview_players[selected_class]
        p_obj.anim_timer += 16
        if p_obj.anim_timer >= 180:
            p_obj.anim_timer = 0
            p_obj.anim_index = (p_obj.anim_index + 1) % len(p_obj.anims["down"])

        preview_surf = pygame.Surface((80, 80), pygame.SRCALPHA)
        p_obj.draw(preview_surf, custom_pos=(40, 42))
        scaled_skin = pygame.transform.scale(preview_surf, (112, 112))
        screen.blit(scaled_skin, (pedestal_center[0] - 56, pedestal_center[1] - 58))

        for rect, sym in [(btn_prev_class, "<"), (btn_next_class, ">")]:
            hov = rect.collidepoint(mx, my)
            pygame.draw.rect(screen, (40, 45, 55) if hov else (22, 24, 28), rect, border_radius=8)
            pygame.draw.rect(screen, YELLOW if hov else accent, rect, 2, border_radius=8)
            s_txt = font_md.render(sym, True, YELLOW if hov else WHITE)
            screen.blit(s_txt, (rect.centerx - s_txt.get_width() // 2, rect.centery - s_txt.get_height() // 2))

        c_name = font_md.render(c["name"].upper(), True, accent)
        c_desc = font_sm.render(c["desc"], True, WHITE)
        c_stats = font_sm.render(c["stats"], True, YELLOW)
        screen.blit(c_name, (WIDTH // 2 - c_name.get_width() // 2, 282))
        screen.blit(c_desc, (WIDTH // 2 - c_desc.get_width() // 2, 316))
        screen.blit(c_stats, (WIDTH // 2 - c_stats.get_width() // 2, 346))

        card_zone = pygame.Rect(40, 405, WIDTH - 80, 145)
        pygame.draw.rect(screen, DARK_GRAY, card_zone, border_radius=12)
        pygame.draw.rect(screen, (90, 95, 105), card_zone, 2, border_radius=12)

        zone_lbl = font_sm.render("ЛОКАЦИЯ ВЫСАДКИ", True, (160, 165, 175))
        screen.blit(zone_lbl, (WIDTH // 2 - zone_lbl.get_width() // 2, 416))

        z_preview = pygame.Rect(110, 445, WIDTH - 220, 44)
        pygame.draw.rect(screen, z["bg"], z_preview, border_radius=8)
        pygame.draw.rect(screen, WHITE, z_preview, 1, border_radius=8)
        z_name = font_md.render(z["name"], True, WHITE)
        screen.blit(z_name, (z_preview.centerx - z_name.get_width() // 2, z_preview.centery - z_name.get_height() // 2))

        for rect, sym in [(btn_prev_zone, "<"), (btn_next_zone, ">")]:
            hov = rect.collidepoint(mx, my)
            pygame.draw.rect(screen, (40, 45, 55) if hov else (22, 24, 28), rect, border_radius=8)
            pygame.draw.rect(screen, GREEN if hov else WHITE, rect, 2, border_radius=8)
            s_txt = font_md.render(sym, True, GREEN if hov else WHITE)
            screen.blit(s_txt, (rect.centerx - s_txt.get_width() // 2, rect.centery - s_txt.get_height() // 2))

        mult_txt = font_sm.render(f"Множитель здоровья врагов: x{z['enemy_hp_mult']}", True, GREEN)
        screen.blit(mult_txt, (WIDTH // 2 - mult_txt.get_width() // 2, 505))

        buttons = [
            (btn_play, "ВОЙТИ В ЗОНУ", accent, True),
            (btn_settings, "НАСТРОЙКИ И УПРАВЛЕНИЕ", CYAN, False),
            (btn_quit, "ВЫХОД", RED, False),
        ]
        for rect, text, col, is_primary in buttons:
            hov = rect.collidepoint(mx, my)
            bg_col = col if (is_primary and hov) else ((45, 50, 60) if hov else DARK_GRAY)
            txt_col = BLACK if (is_primary and hov) else (YELLOW if hov else col)
            pygame.draw.rect(screen, bg_col, rect, border_radius=10)
            pygame.draw.rect(screen, col, rect, 2, border_radius=10)
            lbl = font_md.render(text, True, txt_col)
            screen.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_prev_class.collidepoint(event.pos):
                    selected_class = (selected_class - 1) % len(CLASSES)
                elif btn_next_class.collidepoint(event.pos):
                    selected_class = (selected_class + 1) % len(CLASSES)
                elif btn_prev_zone.collidepoint(event.pos):
                    selected_zone = (selected_zone - 1) % len(ZONES)
                elif btn_next_zone.collidepoint(event.pos):
                    selected_zone = (selected_zone + 1) % len(ZONES)
                elif btn_play.collidepoint(event.pos):
                    return CLASSES[selected_class], ZONES[selected_zone]
                elif btn_settings.collidepoint(event.pos):
                    if not settings_screen(screen, clock, fonts):
                        return None, None
                elif btn_quit.collidepoint(event.pos):
                    return None, None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_class = (selected_class - 1) % len(CLASSES)
                elif event.key == pygame.K_RIGHT:
                    selected_class = (selected_class + 1) % len(CLASSES)
                elif event.key == pygame.K_a:
                    selected_zone = (selected_zone - 1) % len(ZONES)
                elif event.key == pygame.K_d:
                    selected_zone = (selected_zone + 1) % len(ZONES)
                elif event.key == pygame.K_s:
                    if not settings_screen(screen, clock, fonts):
                        return None, None
                elif event.key == pygame.K_RETURN:
                    return CLASSES[selected_class], ZONES[selected_zone]

def pause_menu(screen, clock, fonts, player):
    font_sm, font_md, font_lg = fonts
    options = ["Продолжить (ESC)", "Настройки и управление", "Выйти в главное меню"]
    selected = 0
    bg_snapshot = screen.copy()

    while True:
        update_music()
        screen.blit(bg_snapshot, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        screen.blit(overlay, (0, 0))

        title = font_lg.render("ПАУЗА", True, YELLOW)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 140))

        stats = font_sm.render(f"Класс: {player.char_name} | Уровень: {player.level} | HP: {max(0, player.hp)}/{player.max_hp}", True, WHITE)
        screen.blit(stats, (WIDTH // 2 - stats.get_width() // 2, 210))

        mx, my = pygame.mouse.get_pos()
        option_rects = []
        for i, text in enumerate(options):
            y = 300 + i * 85
            rect = pygame.Rect(90, y, WIDTH - 180, 60)
            option_rects.append(rect)
            if rect.collidepoint(mx, my):
                selected = i
            border_col = YELLOW if i == selected else CYAN
            pygame.draw.rect(screen, DARK_GRAY, rect, border_radius=8)
            pygame.draw.rect(screen, border_col, rect, 2, border_radius=8)

            lbl = font_md.render(text, True, YELLOW if i == selected else WHITE)
            screen.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(option_rects):
                    if rect.collidepoint(event.pos):
                        if i == 0:
                            return "resume"
                        elif i == 1:
                            if not settings_screen(screen, clock, fonts):
                                return "quit"
                        elif i == 2:
                            return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "resume"
                elif event.key == pygame.K_UP:
                    selcted = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    if selected == 0:
                        return "resume"
                    elif selcted == 1:
                        if not settings_screen(screen, clock, fonts):
                            return "quit"
                        elif selected == 2:
                            return "menu"
