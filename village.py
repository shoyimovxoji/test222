"""Запуск: python village.py (рядом должны лежать game.py, main.py и rpg.py)."""
import math
import random

import pygame

import game

T, W, H = game.T, game.SCREEN_W, game.SCREEN_H
base_world = game.pretty_world
base_minimap = game.draw_minimap
chimneys, water, cache = [], [], {}


def find_sign_spot(walls):
    """Ближайшее к центру деревни свободное место под табличку."""
    start = pygame.Rect(28 * T + 30, 19 * T, 26, 32).inflate(20, 20)
    center = pygame.Vector2(28 * T, 18 * T)
    spots = sorted(((x * T // 2, y * T // 2) for x in range(30, 80) for y in range(20, 60)),
                   key=center.distance_to)
    for spot in spots:
        area = pygame.Rect(0, 0, 230, 100)
        area.midbottom = spot
        if area.collidelist(walls) == -1 and not area.colliderect(start):
            return area
    return pygame.Rect(27 * T, 16 * T, 230, 100)


def draw_sign(world, area):
    shadow = pygame.Surface((240, 30), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 70), shadow.get_rect())
    world.blit(shadow, (area.x, area.bottom - 18))
    for x in (area.x + 35, area.right - 45):
        pygame.draw.rect(world, (85, 55, 30), (x, area.y + 45, 12, 52))
    board = pygame.Rect(area.x, area.y, area.width, 62)
    pygame.draw.rect(world, (145, 95, 50), board, border_radius=10)
    for y in (board.y + 20, board.y + 41):
        pygame.draw.line(world, (125, 80, 42), (board.x + 6, y), (board.right - 6, y), 2)
    pygame.draw.rect(world, (75, 45, 22), board, 5, border_radius=10)
    for x in (board.x + 13, board.right - 13):
        for y in (board.y + 13, board.bottom - 13):
            pygame.draw.circle(world, (210, 180, 100), (x, y), 3)
    font = pygame.font.SysFont("georgia", 28, bold=True)
    for color, shift in (((50, 28, 12), 2), ((255, 232, 170), 0)):
        text = font.render("Hamma Village", True, color)
        world.blit(text, text.get_rect(center=(board.centerx + shift, board.centery + shift)))


def better_world():
    world, walls, houses = base_world()

    # мягкие тени от домов
    for house in houses:
        area = house.clip(world.get_rect())
        original = world.subsurface(area).copy()
        shade = pygame.Surface(world.get_size(), pygame.SRCALPHA)
        for grow in (16, 10, 4):
            pygame.draw.rect(shade, (0, 0, 0, 28),
                             house.move(12, 12).inflate(grow, grow), border_radius=12)
        world.blit(shade, (0, 0))
        world.blit(original, area)
        chimneys.append((house.x + house.width * 0.75, house.y + 8))

    # точки на воде для бликов
    rng = random.Random(3)
    for _ in range(6000):
        x, y = rng.randrange(world.get_width()), rng.randrange(world.get_height())
        r, g, b, _ = world.get_at((x, y))
        if b > r + 40 and b > g + 10 and len(water) < 90:
            water.append((x, y))

    sign = find_sign_spot(walls)
    draw_sign(world, sign)
    walls.append(pygame.Rect(sign.x + 30, sign.bottom - 20, sign.width - 60, 18))
    return world, walls, houses


def effects(screen, world, player, npcs):
    now = pygame.time.get_ticks() / 1000
    cam = pygame.Vector2(
        max(0, min(player.centerx - W // 2, game.MAP_W * T - W)),
        max(0, min(player.centery - H // 2, game.MAP_H * T - H)))

    for i, point in enumerate(water):
        wave = math.sin(now * 2 + i)
        if wave > 0.6:
            x, y = pygame.Vector2(point) - cam
            pygame.draw.line(screen, (200, 235, 255), (x - 6 * wave, y), (x + 6 * wave, y), 2)

    if "puff" not in cache:
        cache["puff"] = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(cache["puff"], (225, 225, 225, 255), (12, 12), 11)
    for n, chimney in enumerate(chimneys):
        x, y = pygame.Vector2(chimney) - cam
        if -50 < x < W + 50 and -50 < y < H + 90:
            for i in range(4):
                life = (now * 0.35 + i / 4 + n * 0.13) % 1
                size = int(8 + life * 16)
                puff = pygame.transform.smoothscale(cache["puff"], (size, size))
                puff.set_alpha(int(130 * (1 - life)))
                screen.blit(puff, (x + life * 22 - size / 2, y - life * 60 - size / 2))

    # лёгкое затемнение по краям экрана
    if "edge" not in cache:
        small = pygame.Surface((32, 24), pygame.SRCALPHA)
        for x in range(32):
            for y in range(24):
                d = math.hypot((x - 15.5) / 16, (y - 11.5) / 12)
                small.set_at((x, y), (0, 0, 0, int(max(0, min(1, d - 0.65)) * 130)))
        cache["edge"] = pygame.transform.smoothscale(small, (W, H))
    screen.blit(cache["edge"], (0, 0))
    base_minimap(screen, world, player, npcs)


game.pretty_world = better_world
game.draw_minimap = effects

if __name__ == "__main__":
    game.main()
