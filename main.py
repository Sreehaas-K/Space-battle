import pygame
import random
import os

# Constants
WIDTH, HEIGHT = 1000, 500
PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_VEL, PLAYER_LIVES = 40, 50, 7, 3
ASTEROID_WIDTH, ASTEROID_HEIGHT, INITIAL_ASTEROID_VEL = 20, 40, 3
POWERUP_WIDTH, POWERUP_HEIGHT, POWERUP_VEL = 20, 20, 2
WHITE = (255, 255, 255)

# Initialize
pygame.init()
pygame.font.init()
pygame.mixer.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Battle")
FONT = pygame.font.SysFont("comicsans", 30)
BIG_FONT = pygame.font.SysFont("comicsans", 60)
SMALL_FONT = pygame.font.SysFont("comicsans", 22)

# Load, cache, and optimize images
def load_img(name, size): 
    img = pygame.transform.scale(pygame.image.load(os.path.join(name)), size)
    return img.convert_alpha()
BG = load_img("assets/spaceee.png", (WIDTH, HEIGHT))
BG.set_alpha(100)
PLAYER_SPRITE = load_img("assets/spaceship.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
ASTEROID_SPRITE = load_img("assets/asteroid.png", (ASTEROID_WIDTH, ASTEROID_HEIGHT))
EXPLOSION_SPRITE = load_img("assets/explosion.png", (50, 50))
POWERUP_SPRITE = load_img("assets/powerup.png", (POWERUP_WIDTH, POWERUP_HEIGHT))

# Load and cache sounds
EXPLOSION_SOUND = pygame.mixer.Sound("explosion.wav")
POWERUP_SOUND = pygame.mixer.Sound("powerup.wav")
pygame.mixer.music.load("background_music.mp3")

def draw(player, elapsed_time, score, lives, asteroids, powerups, explosion):
    WIN.fill((0, 0, 0))
    WIN.blit(BG, (0, 0))
    WIN.blit(FONT.render(f"Time: {int(elapsed_time)}s", 1, WHITE), (10, 10))
    WIN.blit(FONT.render(f"Score: {score}", 1, WHITE), (10, 40))
    WIN.blit(FONT.render(f"Lives: {lives}", 1, WHITE), (10, 70))
    WIN.blit(PLAYER_SPRITE, player.topleft)
    for a in asteroids: WIN.blit(ASTEROID_SPRITE, a.topleft)
    for p in powerups:  WIN.blit(POWERUP_SPRITE, p.topleft)
    if explosion: WIN.blit(EXPLOSION_SPRITE, (player.x-5, player.y-5))
    pygame.display.flip()

def intro_screen():
    animate = True
    offset = 0
    while animate:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                animate = False
        WIN.fill((0,0,0))
        WIN.blit(BG, (0, 0))
        # Fancy title shimmer effect
        title_surf = BIG_FONT.render("SPACE BATTLE", True, (255, 255, (offset // 4) % 255))
        WIN.blit(title_surf, (WIDTH//2-title_surf.get_width()//2, HEIGHT//3))
        # Instructions
        inst_surf = FONT.render("Press any key to begin", True, WHITE)
        WIN.blit(inst_surf, (WIDTH//2-inst_surf.get_width()//2, HEIGHT//2+60))
        note_surf = SMALL_FONT.render("Move with arrow keys. Collect powerups. Avoid asteroids.", True, WHITE)
        WIN.blit(note_surf, (WIDTH//2-note_surf.get_width()//2, HEIGHT//2+110))
        pygame.display.update()
        pygame.time.delay(30)
        offset += 5

def main():
    run, clock = True, pygame.time.Clock()
    start = pygame.time.get_ticks()
    player = pygame.Rect(WIDTH//2, HEIGHT-PLAYER_HEIGHT-10, PLAYER_WIDTH, PLAYER_HEIGHT)
    asteroids, powerups = [], []
    asteroid_count, powerup_count, score, lives = 0, 0, 0, PLAYER_LIVES
    explosion_timer = 0
    asteroid_speed = INITIAL_ASTEROID_VEL
    pygame.mixer.music.play(-1)
    while run:
        dt = clock.tick(60)
        elapsed_time = (pygame.time.get_ticks() - start) / 1000

        asteroid_count += dt
        powerup_count += dt

        if asteroid_count > max(500, 2000 - int(elapsed_time * 10)):
            for _ in range(min(5, 1 + int(elapsed_time//10))):
                ax = random.randint(0, WIDTH-ASTEROID_WIDTH)
                asteroids.append(pygame.Rect(ax, -ASTEROID_HEIGHT, ASTEROID_WIDTH, ASTEROID_HEIGHT))
            asteroid_count = 0
            score += 10
        
        if powerup_count > random.randint(5000, 10000):
            px = random.randint(0, WIDTH-POWERUP_WIDTH)
            powerups.append(pygame.Rect(px, -POWERUP_HEIGHT, POWERUP_WIDTH, POWERUP_HEIGHT))
            powerup_count = 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player.x-PLAYER_VEL >= 0: player.x -= PLAYER_VEL
        if keys[pygame.K_RIGHT] and player.x+PLAYER_VEL+player.width <= WIDTH: player.x += PLAYER_VEL

        # Move asteroids and check collisions
        asteroids = [a for a in asteroids if a.y < HEIGHT]
        for a in asteroids[:]:
            a.y += asteroid_speed
            if a.colliderect(player) and not explosion_timer:
                EXPLOSION_SOUND.play()
                lives -= 1
                explosion_timer = 30
                asteroids.remove(a)
                if lives == 0: run = False

        # Move power-ups and check collisions with conditional effects
        powerups = [p for p in powerups if p.y < HEIGHT]
        for p in powerups[:]:
            p.y += POWERUP_VEL
            if p.colliderect(player):
                POWERUP_SOUND.play()
                if lives < 3:
                    lives += 1
                    asteroid_speed += 0.3  # Increase difficulty when extra life gained
                    score += 10  # Optional small score bonus
                else:
                    score += 50
                powerups.remove(p)

        explosion = explosion_timer > 0
        if explosion_timer > 0:
            explosion_timer -= 1

        asteroid_speed += 0.005
        draw(player, elapsed_time, score, lives, asteroids, powerups, explosion)

    pygame.mixer.music.stop()
    WIN.blit(BIG_FONT.render("GAME OVER!", 1, WHITE), (WIDTH//2-150, HEIGHT//2-50))
    WIN.blit(BIG_FONT.render(f"Final Score: {score}", 1, WHITE), (WIDTH//2-170, HEIGHT//2+10))
    pygame.display.update()
    pygame.time.delay(3000)
    pygame.quit()

if __name__ == "__main__":
    intro_screen()
    main()


