import pygame
import os
import glob
import random
from settings import SETTINGS, BLACK, RED, CYAN, ORANGE, GREEN

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PLAYLIST = []
_track_idx = 0

def init_playlist():
    global PLAYLIST, _track_idx
    music_dir = os.path.join(BASE_DIR, "assets", "music")
    PLAYLIST = glob.glob(os.path.join(music_dir, "*.mp3")) + glob.glob(os.path.join(music_dir, "*.ogg"))
    random.shuffle(PLAYLIST)
    _track_idx = 0
    play_next_track()

def play_next_track():
    global _track_idx
    if not PLAYLIST or not pygame.mixer.get_init():
        return
    track = PLAYLIST[_track_idx % len(PLAYLIST)]
    _track_idx += 1
    pygame.mixer.music.load(track)
    pygame.mixer.music.set_volume(SETTINGS["music_vol"])
    pygame.mixer.music.play(0)

def update_music():
    if PLAYLIST and pygame.mixer.get_init() and not pygame.mixer.music.get_busy():
        play_next_track()

def slice_grid(sheet, frame_w, frame_h, rows, cols, scale=1.0):
    frames = []
    sw, sh = sheet.get_size()
    for r in range(rows):
        for c in range(cols):
            x, y = c * frame_w, r * frame_h
            if x + frame_w <= sw and y + frame_h <= sh:
                rect = pygame.Rect(x, y, frame_w, frame_h)
                frame = sheet.subsurface(rect).copy()
                if scale != 1.0:
                    new_size = (int(frame_w * scale), int(frame_h * scale))
                    frame = pygame.transform.scale(frame, new_size)
                frames.append(frame)
    return frames

def make_fallback_frames(radius, color):
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(surf, BLACK, (radius, radius), radius)
    pygame.draw.circle(surf, color, (radius, radius), radius, 2)
    return [surf]

def find_file(subfolder, name_part):
    pattern = os.path.join(BASE_DIR, "assets", subfolder, f"*{name_part}*")
    matches = glob.glob(pattern)
    return matches[0] if matches else None

def load_hero_sprites(name, fallback_color, target_size=54):
    path = find_file("heroes", name)
    if path:
        sheet = pygame.image.load(path).convert_alpha()
        cols, rows = 3, 4
        fw = sheet.get_width() // cols
        fh = sheet.get_height() // rows
        scale = target_size / max(fw, fh)

        directions = ["up", "right", "down", "left"]
        hero_anims = {}
        for r, dir_name in enumerate(directions):
            row_frames = []
            for c in range(cols):
                rect = pygame.Rect(c * fw, r * fh, fw, fh)
                frame = sheet.subsurface(rect).copy()
                new_size = (int(fw * scale), int(fh * scale))
                frame = pygame.transform.scale(frame, new_size)
                row_frames.append(frame)
            hero_anims[dir_name] = row_frames
        return hero_anims

    fb = make_fallback_frames(18, fallback_color)
    return {"up": fb, "right": fb, "down": fb, "left": fb}

def load_all_assets():
    init_playlist()

    bonio_path = find_file("sprites", "bonio")
    if bonio_path:
        bonio_sheet = pygame.image.load(bonio_path).convert_alpha()
        fw = bonio_sheet.get_width() // 4
        skeleton_frames = slice_grid(bonio_sheet, fw, fw, rows=1, cols=4, scale=1.0)
    else:
        skeleton_frames = make_fallback_frames(15, RED)

    andro_path = find_file("sprites", "andromalius")
    if andro_path:
        andro_sheet = pygame.image.load(andro_path).convert_alpha()
        fw = andro_sheet.get_width() // 8
        fh = andro_sheet.get_height() // 3
        medusa_frames = slice_grid(andro_sheet, fw, fh, rows=1, cols=8, scale=0.85)
    else:
        medusa_frames = make_fallback_frames(22, RED)

    heroes = {
        "wizard": load_hero_sprites("wizard", CYAN, target_size=54),
        "pyromancer": load_hero_sprites("pyromancer", ORANGE, target_size=54),
        "shaman": load_hero_sprites("shaman", GREEN, target_size=54),
    }

    menu_bg = None
    bg_path = find_file("ui", "menu_bg")
    if bg_path:
        raw_bg = pygame.image.load(bg_path).convert()
        menu_bg = pygame.transform.scale(raw_bg, (600, 850))

    return {
        "skeleton": skeleton_frames,
        "medusa": medusa_frames,
        "heroes": heroes,
        "menu_bg": menu_bg,
    }
