import pygame
import random

# ===============================
# CONFIG
# ===============================
WIDTH, HEIGHT = 800, 600
FPS = 60

PLAYER_SIZE = (40, 40)
PLAYER_SPEED = 5

BULLET_SIZE = (10, 20)
BULLET_SPEED = 10

ENEMY_SIZE = (40, 40)
ENEMY_SPEED = 3
ENEMY_SPAWN_RATE = 40  # frames

COLOR_BG = (0, 0, 0)
COLOR_PLAYER = (0, 255, 0)
COLOR_BULLET = (0, 0, 255)
COLOR_ENEMY = (255, 0, 0)
COLOR_TEXT = (255, 255, 255)


# ===============================
# INIT
# ===============================
pygame.init()

# Mixer + sound
pygame.mixer.init()
try:
    pygame.mixer.music.load("pistol.mp3")
    HAS_SOUND = True
    print("Loaded sound: pistol.mp3")
except pygame.error as e:
    print("Failed to load pistol.mp3:", e)
    HAS_SOUND = False

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pixel Shooter")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

# Game state globals
player = pygame.Rect(
    WIDTH // 2 - PLAYER_SIZE[0] // 2,
    HEIGHT - 80,
    *PLAYER_SIZE
)
bullets = []
enemies = []
score = 0
frame_count = 0
game_over = False


# ===============================
# GAME STATE HELPERS
# ===============================
def reset_game():
    """Reset all game state after game over."""
    global bullets, enemies, score, game_over, frame_count, player
    bullets = []
    enemies = []
    score = 0
    frame_count = 0
    game_over = False
    player.x = WIDTH // 2 - PLAYER_SIZE[0] // 2
    player.y = HEIGHT - 80


# ===============================
# INPUT / EVENTS
# ===============================
def handle_events():
    """Handle all Pygame events (quit, shooting, restart)."""
    global game_over

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.KEYDOWN:
            # Shoot
            if not game_over and event.key == pygame.K_SPACE:
                bullet = pygame.Rect(
                    player.centerx - BULLET_SIZE[0] // 2,
                    player.top,
                    *BULLET_SIZE
                )
                bullets.append(bullet)

                if HAS_SOUND:
                    # Restart music each shot to get a "pew"
                    pygame.mixer.music.stop()
                    pygame.mixer.music.play()

            # Restart after game over
            if game_over and event.key == pygame.K_r:
                reset_game()

    return True


def handle_player_movement():
    """Move player based on keyboard input."""
    keys = pygame.key.get_pressed()
    if game_over:
        return

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= PLAYER_SPEED
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += PLAYER_SPEED
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player.y -= PLAYER_SPEED
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player.y += PLAYER_SPEED

    # Clamp to screen
    player.x = max(0, min(WIDTH - player.width, player.x))
    player.y = max(0, min(HEIGHT - player.height, player.y))


# ===============================
# UPDATE
# ===============================
def spawn_enemies():
    """Spawn enemies at a fixed frame rate."""
    global frame_count
    if game_over:
        return

    if frame_count % ENEMY_SPAWN_RATE == 0:
        enemy = pygame.Rect(
            random.randint(0, WIDTH - ENEMY_SIZE[0]),
            -ENEMY_SIZE[1],
            *ENEMY_SIZE
        )
        enemies.append(enemy)


def update_bullets():
    """Move bullets and remove off-screen ones."""
    if game_over:
        return

    for bullet in bullets[:]:
        bullet.y -= BULLET_SPEED
        if bullet.bottom < 0:
            bullets.remove(bullet)


def update_enemies():
    """Move enemies and trigger game over if they pass bottom."""
    global game_over

    if game_over:
        return

    for enemy in enemies[:]:
        enemy.y += ENEMY_SPEED
        if enemy.top > HEIGHT:
            game_over = True


def handle_collisions():
    """Handle bullet–enemy and enemy–player collisions."""
    global score, game_over

    if game_over:
        return

    # Enemy hits player
    for enemy in enemies[:]:
        if enemy.colliderect(player):
            game_over = True
            return

    # Bullets hit enemies
    for enemy in enemies[:]:
        for bullet in bullets[:]:
            if enemy.colliderect(bullet):
                enemies.remove(enemy)
                bullets.remove(bullet)
                score += 1
                break  # stop checking this enemy


# ===============================
# DRAW
# ===============================
def draw():
    """Render everything for the current frame."""
    screen.fill(COLOR_BG)

    # Player
    pygame.draw.rect(screen, COLOR_PLAYER, player)

    # Bullets
    for bullet in bullets:
        pygame.draw.rect(screen, COLOR_BULLET, bullet)

    # Enemies
    for enemy in enemies:
        pygame.draw.rect(screen, COLOR_ENEMY, enemy)

    # Score
    score_text = font.render(f"Score: {score}", True, COLOR_TEXT)
    screen.blit(score_text, (10, 10))

    # Game over overlay
    if game_over:
        go_text = font.render("GAME OVER", True, COLOR_TEXT)
        restart_text = font.render("Press R to Restart", True, COLOR_TEXT)
        screen.blit(go_text, (WIDTH // 2 - 100, HEIGHT // 2 - 30))
        screen.blit(restart_text, (WIDTH // 2 - 150, HEIGHT // 2 + 10))

    pygame.display.flip()


# ===============================
# MAIN LOOP
# ===============================
def main():
    global frame_count

    running = True
    while running:
        clock.tick(FPS)
        frame_count += 1

        # 1) Events / input
        running = handle_events()
        if not running:
            break
        handle_player_movement()

        # 2) Game updates
        spawn_enemies()
        update_bullets()
        update_enemies()
        handle_collisions()

        # 3) Draw
        draw()

    pygame.quit()


if __name__ == "__main__":
    main()
