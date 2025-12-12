import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 600, 700
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")

FONT = pygame.font.SysFont("arial", 26)
BIG_FONT = pygame.font.SysFont("arial", 50)
clock = pygame.time.Clock()


class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 25, HEIGHT - 80, 50, 50)
        self.speed = 5
        self.lives = 3
        self.invincible = False
        self.inv_timer = 0

    def move(self, keys):
        if keys[pygame.K_a] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_d] and self.rect.right < WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_w] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_s] and self.rect.bottom < HEIGHT:
            self.rect.y += self.speed

    def draw(self):
        color = (0, 255, 0) if not self.invincible else (0, 150, 0)
        pygame.draw.rect(WIN, color, self.rect)

    def update_inv(self):
        if self.invincible:
            self.inv_timer -= 1
            if self.inv_timer <= 0:
                self.invincible = False


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 5, 10)
        self.speed = 8.5

    def update(self):
        self.rect.y -= self.speed

    def draw(self):
        pygame.draw.rect(WIN, (255, 255, 0), self.rect)


class Enemy:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(0, WIDTH - 40), -50, 40, 40)
        self.speed = 2

    def update(self):
        self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(WIN, (255, 0, 0), self.rect)


class Heart:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.speed = 2

    def update(self):
        self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(WIN, (255, 100, 200), self.rect)


class RapidFire:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 28, 28)
        self.speed = 2

    def update(self):
        self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(WIN, (0, 200, 255), self.rect)


# Tela de game over
def game_over_screen():
    while True:
        WIN.fill((0, 0, 0))

        t = BIG_FONT.render("GAME OVER", True, (255, 0, 0))
        WIN.blit(t, (WIDTH // 2 - t.get_width() // 2, 200))

        btn = pygame.Rect(WIDTH // 2 - 120, 350, 240, 60)
        pygame.draw.rect(WIN, (60, 60, 60), btn)

        tt = FONT.render("Tentar Novamente", True, (255, 255, 255))
        WIN.blit(tt, (btn.centerx - tt.get_width() // 2, btn.centery - tt.get_height() // 2))

        pygame.display.update()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if btn.collidepoint(e.pos):
                    return


def main():
    player = Player()
    bullets = []
    enemies = []
    hearts = []
    powerups = []

    score = 0

    enemy_timer = 0
    enemy_spawn_delay = 80

    heart_timer = 0
    heart_delay = 600

    shoot_delay = 12
    dynamic_shoot_delay = shoot_delay
    shoot_timer = 0

    rapid_fire = False
    rapid_fire_timer = 0

    muzzle_flash = 0

    while True:
        clock.tick(60)
        WIN.fill((10, 10, 20))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        player.move(keys)

        # Tiro com cooldown
        shoot_timer += 1
        dynamic_shoot_delay = max(6, shoot_delay - score // 20)

        if rapid_fire:
            dynamic_shoot_delay = 4

        if keys[pygame.K_SPACE] and shoot_timer >= dynamic_shoot_delay:
            bullets.append(Bullet(player.rect.centerx, player.rect.top))
            shoot_timer = 0
            muzzle_flash = 3

        # Atualizar balas
        for b in bullets[:]:
            b.update()
            if b.rect.bottom < 0:
                bullets.remove(b)

        # Inimigos
        enemy_timer += 1
        if enemy_timer >= enemy_spawn_delay:
            enemies.append(Enemy())
            enemy_timer = 0

        for e in enemies[:]:
            e.update()

            if e.rect.colliderect(player.rect) and not player.invincible:
                player.lives -= 1
                player.invincible = True
                player.inv_timer = 120
                enemies.remove(e)

                if player.lives <= 0:
                    game_over_screen()
                    return main()

            if e.rect.top > HEIGHT:
                enemies.remove(e)

        # Colisões bala-inimigo
        for e in enemies[:]:
            for b in bullets[:]:
                if e.rect.colliderect(b.rect):
                    bullets.remove(b)
                    enemies.remove(e)
                    score += 1
                    break

        # Corações
        heart_timer += 1
        if heart_timer > heart_delay:
            if random.random() < 0.3:
                hearts.append(Heart(random.randint(20, WIDTH - 20), -30))
            heart_timer = 0

        for h in hearts[:]:
            h.update()
            if h.rect.colliderect(player.rect):
                if player.lives < 3:
                    player.lives += 1
                hearts.remove(h)
            elif h.rect.top > HEIGHT:
                hearts.remove(h)

        # Power-ups
        if random.random() < 0.002:
            powerups.append(RapidFire(random.randint(20, WIDTH - 20), -30))

        for p in powerups[:]:
            p.update()
            if p.rect.colliderect(player.rect):
                rapid_fire = True
                rapid_fire_timer = 300
                powerups.remove(p)
            elif p.rect.top > HEIGHT:
                powerups.remove(p)

        if rapid_fire:
            rapid_fire_timer -= 1
            if rapid_fire_timer <= 0:
                rapid_fire = False

        player.update_inv()

        # Desenho
        player.draw()

        for b in bullets:
            b.draw()
            pygame.draw.line(WIN, (255, 255, 100),
                             (b.rect.centerx, b.rect.bottom),
                             (b.rect.centerx, b.rect.bottom + 10), 2)

        for e in enemies:
            e.draw()

        for h in hearts:
            h.draw()

        for p in powerups:
            p.draw()

        if muzzle_flash > 0:
            pygame.draw.circle(WIN, (255, 255, 150), (player.rect.centerx, player.rect.top), 10)
            muzzle_flash -= 1

        # Barra de cooldown
        bar_w = 80
        bar_h = 8
        bar_x = player.rect.centerx - bar_w // 2
        bar_y = player.rect.bottom + 8
        pct = min(shoot_timer / dynamic_shoot_delay, 1)

        pygame.draw.rect(WIN, (80, 80, 80), (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.rect(WIN, (0, 255, 255), (bar_x, bar_y, bar_w * pct, bar_h))

        WIN.blit(FONT.render(f"Pontos: {score}", True, (255, 255, 255)), (10, 10))
        WIN.blit(FONT.render(f"Vidas: {player.lives}", True, (255, 200, 200)), (10, 40))

        pygame.display.update()


main()
