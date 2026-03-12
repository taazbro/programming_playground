import math
import os
import sys
import time

import pygame

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ball Click Tracker")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)

ball_pos = [400.0, 300.0]
ball_radius = 20
ball_vel = [3.0, 3.0]
clicks = 0

AUTO_EXIT_SECONDS = float(os.getenv("AUTO_EXIT_SECONDS", "0"))
start_time = time.time()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            distance = math.hypot(mx - ball_pos[0], my - ball_pos[1])
            if distance <= ball_radius:
                clicks += 1

    for i in range(2):
        limit = WIDTH if i == 0 else HEIGHT
        ball_pos[i] += ball_vel[i]
        if ball_pos[i] < ball_radius or ball_pos[i] > limit - ball_radius:
            ball_vel[i] *= -1

    if AUTO_EXIT_SECONDS > 0 and time.time() - start_time >= AUTO_EXIT_SECONDS:
        running = False

    screen.fill((255, 0, 0))
    pygame.draw.circle(
        screen,
        (0, 0, 255),
        (int(ball_pos[0]), int(ball_pos[1])),
        ball_radius,
    )
    text = font.render(f"Clicks: {clicks}", True, (255, 255, 255))
    screen.blit(text, (30, 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
