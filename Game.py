import pygame
import sys
import random
from collections import deque

pygame.init()

GRID_SIZE = 10
CELL_SIZE = 60
SCREEN_SIZE = GRID_SIZE * CELL_SIZE
FPS = 10
SURVIVAL_TARGET_TIME = 30  
COIN_TARGET = 10
COIN_SPAWN_INTERVAL = 5


# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = (153, 51, 153)
BUTTON_HOVER_COLOR = (230, 179, 230)
TEXT_COLOR = (255, 255, 255)
GREEN = (0, 200, 0) 
YELLOW = (255, 255, 0)

DIRECTIONS = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1)
}

# Initialize screen
screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
pygame.display.set_caption('Hide and Seek Game with Coins')
clock = pygame.time.Clock()

hider_pos = [0, 0]
seeker_pos = [GRID_SIZE - 1, GRID_SIZE - 1]
obstacles = set()
coins = set()  # Set to store coin positions
score = 0
game_won = False 

# Load images and sounds
hider_image = pygame.image.load('hider.jpg')
hider_image = pygame.transform.scale(hider_image, (CELL_SIZE, CELL_SIZE))

seeker_image = pygame.image.load('seeker.jpg')
seeker_image = pygame.transform.scale(seeker_image, (CELL_SIZE, CELL_SIZE))

rock_image = pygame.image.load('rock.jpg')
rock_image = pygame.transform.scale(rock_image, (CELL_SIZE, CELL_SIZE))

coin_image = pygame.image.load('coin.jpg')  # Make sure you have a coin.png image
coin_image = pygame.transform.scale(coin_image, (CELL_SIZE//2, CELL_SIZE//2))

caught_sound = pygame.mixer.Sound('caught.ogg')
win_sound = pygame.mixer.Sound('win.wav')  
coin_sound = pygame.mixer.Sound('coin_sound.wav')  # You'll need a coin sound file

pygame.mixer.music.load('background_music.wav')
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

font = pygame.font.SysFont('Comic Sans MS', 40)
small_font = pygame.font.SysFont('Comic Sans MS', 36)

# Colors and initialization (unchanged from previous version)
# [Previous color and initialization code remains the same...]

def is_path_available(start, target, obstacles):
    """Check if there's a path from start to target using BFS"""
    visited = set()
    queue = deque()
    queue.append(start)
    visited.add(start)
    
    while queue:
        current = queue.popleft() #Take out the current cell current to process it.
        if current == target:
            return True
            
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]: # Check all four directions: right, down, left, and up.
            nx, ny = current[0] + dx, current[1] + dy # dx and dy are the direction steps we want to try to move in.
                                                      # Try moving from the current cell by adding the change in x and y.
                                                      #You are calculating the neighbor cell in the direction (dx, dy).
            if (0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and 
                (nx, ny) not in obstacles and (nx, ny) not in visited):
                visited.add((nx, ny))
                queue.append((nx, ny))
    return False

def reset_game():
    global hider_pos, seeker_pos, obstacles, coins, score, start_ticks, game_won
    hider_pos = [0, 0]
    seeker_pos = [GRID_SIZE - 1, GRID_SIZE - 1]
    obstacles = set()
    coins = set()
    score = 0
    generate_initial_obstacles(12)
    spawn_initial_coins(5)
    start_ticks = pygame.time.get_ticks()
    game_won = False  

def generate_initial_obstacles(count):
    while len(obstacles) < count:
        x = random.randint(0, GRID_SIZE-1)
        y = random.randint(0, GRID_SIZE-1)
        pos = (x, y)
        if (pos not in [tuple(hider_pos), tuple(seeker_pos)] and 
            pos not in coins):  # Ensure obstacle doesn't spawn on coin ,hider and seeker
            temp_obstacles = obstacles.copy()
            temp_obstacles.add(pos)
            if (is_path_available(tuple(hider_pos), tuple(seeker_pos), temp_obstacles) and
                is_path_available(tuple(seeker_pos), tuple(hider_pos), temp_obstacles)):
                obstacles.add(pos)

def add_random_obstacle():
    empty_cells = [(x, y) for x in range(GRID_SIZE) for y in range(GRID_SIZE)
                   if (x, y) not in obstacles and 
                   (x, y) not in coins and  # Don't spawn on coins
                   (x, y) != tuple(hider_pos) and 
                   (x, y) != tuple(seeker_pos)]
    
    if empty_cells:
        for _ in range(100):  # Try multiple positions to find valid one
            new_obstacle = random.choice(empty_cells)
            temp_obstacles = obstacles.copy()
            temp_obstacles.add(new_obstacle)
            
            if (is_path_available(tuple(hider_pos), tuple(seeker_pos), temp_obstacles) and
                is_path_available(tuple(seeker_pos), tuple(hider_pos), temp_obstacles)):
                obstacles.add(new_obstacle)
                return

def spawn_initial_coins(count):
    """Spawn initial coins ensuring they don't overlap with obstacles"""
    while len(coins) < count:
        x = random.randint(0, GRID_SIZE-1)
        y = random.randint(0, GRID_SIZE-1)
        pos = (x, y)
        if (pos not in obstacles and 
            pos != tuple(hider_pos) and 
            pos != tuple(seeker_pos)):
            coins.add(pos)

def spawn_coin():
    """Spawn a new coin ensuring it doesn't overlap with obstacles"""
    empty_cells = [(x, y) for x in range(GRID_SIZE) for y in range(GRID_SIZE)
                  if (x, y) not in obstacles and 
                  (x, y) not in coins and 
                  (x, y) != tuple(hider_pos) and 
                  (x, y) != tuple(seeker_pos)]
    
    if empty_cells:
        coins.add(random.choice(empty_cells))

def check_coin_collision():
    """Check if hider collected any coins"""
    global score
    if tuple(hider_pos) in coins:
        coins.remove(tuple(hider_pos))
        score += 1
        coin_sound.play()

def move_seeker():
    dx = hider_pos[0] - seeker_pos[0]
    dy = hider_pos[1] - seeker_pos[1]
    next_pos = list(seeker_pos)
    if abs(dx) > abs(dy):
        next_pos[0] += (1 if dx > 0 else -1)
    else:
        next_pos[1] += (1 if dy > 0 else -1)
    
    if (next_pos[0], next_pos[1]) not in obstacles and 0 <= next_pos[0] < GRID_SIZE and 0 <= next_pos[1] < GRID_SIZE:
        seeker_pos[0], seeker_pos[1] = next_pos
    else:
        alt_pos = list(seeker_pos)
        if abs(dx) <= abs(dy):
            alt_pos[0] += (1 if dx > 0 else -1)
        else:
            alt_pos[1] += (1 if dy > 0 else -1)
        
        if (alt_pos[0], alt_pos[1]) not in obstacles and 0 <= alt_pos[0] < GRID_SIZE and 0 <= alt_pos[1] < GRID_SIZE:
            seeker_pos[0], seeker_pos[1] = alt_pos

def show_game_win_screen(survived_time):
    button_rect_new_game = pygame.Rect(SCREEN_SIZE//2 - 110, SCREEN_SIZE//2 + 10, 220, 60)
    button_rect_quit_game = pygame.Rect(SCREEN_SIZE//2 - 110, SCREEN_SIZE//2 + 90, 220, 60)

    waiting = True
    while waiting:
        screen.fill(WHITE)
        draw_grid()

        text_survived = font.render(f"You survived {survived_time:.1f} seconds!", True, BLACK)
        text_score = font.render(f"Coins collected: {score}/{COIN_TARGET}", True, BLACK)
        text_win = font.render("YOU ESCAPED!", True, GREEN)
        text_rect_survived = text_survived.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 - 100))
        text_rect_score = text_score.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 - 50))
        text_rect_win = text_win.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2))
        screen.blit(text_survived, text_rect_survived)
        screen.blit(text_score, text_rect_score)
        screen.blit(text_win, text_rect_win)

        mouse_pos = pygame.mouse.get_pos()

        if button_rect_new_game.collidepoint(mouse_pos):
            color = BUTTON_HOVER_COLOR
        else:
            color = BUTTON_COLOR
        pygame.draw.rect(screen, color, button_rect_new_game, border_radius=10)
        pygame.draw.rect(screen, BLACK, button_rect_new_game, 2, border_radius=10)

        text_new_game = small_font.render('New Game', True, TEXT_COLOR)
        text_rect_new_game = text_new_game.get_rect(center=button_rect_new_game.center)
        screen.blit(text_new_game, text_rect_new_game)

        if button_rect_quit_game.collidepoint(mouse_pos):
            color = BUTTON_HOVER_COLOR
        else:
            color = BUTTON_COLOR
        pygame.draw.rect(screen, color, button_rect_quit_game, border_radius=10)
        pygame.draw.rect(screen, BLACK, button_rect_quit_game, 2, border_radius=10)

        text_quit_game = small_font.render('Quit Game', True, TEXT_COLOR)
        text_rect_quit_game = text_quit_game.get_rect(center=button_rect_quit_game.center)
        screen.blit(text_quit_game, text_rect_quit_game)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect_new_game.collidepoint(event.pos):
                    waiting = False
                    reset_game()
                elif button_rect_quit_game.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

def show_game_over_screen(survived_time):
    button_rect_new_game = pygame.Rect(SCREEN_SIZE//2 - 110, SCREEN_SIZE//2 + 10, 220, 60)
    button_rect_quit_game = pygame.Rect(SCREEN_SIZE//2 - 110, SCREEN_SIZE//2 + 90, 220, 60)

    waiting = True
    while waiting:
        screen.fill(WHITE)
        draw_grid()

        text_survived = font.render(f"You survived for {survived_time:.1f} seconds!", True, BLACK)
        text_score = font.render(f"Coins collected: {score}/{COIN_TARGET}", True, BLACK)
        text_rect_survived = text_survived.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 - 70))
        text_rect_score = text_score.get_rect(center=(SCREEN_SIZE//2, SCREEN_SIZE//2 - 20))
        screen.blit(text_survived, text_rect_survived)
        screen.blit(text_score, text_rect_score)

        mouse_pos = pygame.mouse.get_pos()

        if button_rect_new_game.collidepoint(mouse_pos):
            color = BUTTON_HOVER_COLOR
        else:
            color = BUTTON_COLOR
        pygame.draw.rect(screen, color, button_rect_new_game, border_radius=10)
        pygame.draw.rect(screen, BLACK, button_rect_new_game, 2, border_radius=10)

        text_new_game = small_font.render('New Game', True, TEXT_COLOR)
        text_rect_new_game = text_new_game.get_rect(center=button_rect_new_game.center)
        screen.blit(text_new_game, text_rect_new_game)

        if button_rect_quit_game.collidepoint(mouse_pos):
            color = BUTTON_HOVER_COLOR
        else:
            color = BUTTON_COLOR
        pygame.draw.rect(screen, color, button_rect_quit_game, border_radius=10)
        pygame.draw.rect(screen, BLACK, button_rect_quit_game, 2, border_radius=10)

        text_quit_game = small_font.render('Quit Game', True, TEXT_COLOR)
        text_rect_quit_game = text_quit_game.get_rect(center=button_rect_quit_game.center)
        screen.blit(text_quit_game, text_rect_quit_game)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect_new_game.collidepoint(event.pos):
                    waiting = False
                    reset_game()
                elif button_rect_quit_game.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

def draw_grid():
    for x in range(0, SCREEN_SIZE, CELL_SIZE):
        for y in range(0, SCREEN_SIZE, CELL_SIZE):
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, WHITE, rect, 1)

def main():
    global hider_pos, seeker_pos, obstacles, coins, score, start_ticks, game_won
    reset_game()
    running = True
    ai_move_counter = 0
    ai_move_delay = 2
    obstacle_timer = 0
    obstacle_add_interval = 30
    last_coin_spawn = pygame.time.get_ticks()

    while running:
        clock.tick(FPS)
        current_time_ms = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        for key in DIRECTIONS:
            if keys[key]:
                move = DIRECTIONS[key]
                new_x = hider_pos[0] + move[0]
                new_y = hider_pos[1] + move[1]
                if (0 <= new_x < GRID_SIZE and 0 <= new_y < GRID_SIZE and
                    (new_x, new_y) not in obstacles):
                    hider_pos = [new_x, new_y]
                    check_coin_collision()

        ai_move_counter += 1
        if ai_move_counter >= ai_move_delay:
            move_seeker()
            ai_move_counter = 0

        obstacle_timer += 1
        if obstacle_timer >= obstacle_add_interval:
            add_random_obstacle()
            obstacle_timer = 0

        # Spawn new coins periodically
        if (current_time_ms - last_coin_spawn) / 1000 >= COIN_SPAWN_INTERVAL:
            spawn_coin()
            last_coin_spawn = current_time_ms

        current_time = (current_time_ms - start_ticks) / 1000  

        if not game_won and (current_time >= SURVIVAL_TARGET_TIME or score >= COIN_TARGET):
            game_won = True
            win_sound.play()  
            show_game_win_screen(current_time)
            continue

        if hider_pos == seeker_pos and not game_won:  
            survived_time = current_time
            caught_sound.play()
            show_game_over_screen(survived_time)

        screen.fill(WHITE)
        draw_grid()

        # Draw obstacles first
        for obs in obstacles:
            screen.blit(rock_image, (obs[0] * CELL_SIZE, obs[1] * CELL_SIZE))

        # Then draw coins (guaranteed not to be on obstacles)
        for coin in coins:
            screen.blit(coin_image, (coin[0] * CELL_SIZE + CELL_SIZE//4, coin[1] * CELL_SIZE + CELL_SIZE//4))

        # Draw characters
        screen.blit(hider_image, (hider_pos[0] * CELL_SIZE, hider_pos[1] * CELL_SIZE))
        screen.blit(seeker_image, (seeker_pos[0] * CELL_SIZE, seeker_pos[1] * CELL_SIZE))

        # Display UI
        timer_color = GREEN if current_time > SURVIVAL_TARGET_TIME * 0.8 else BLACK
        timer_text = small_font.render(f"Time: {current_time:.1f}/{SURVIVAL_TARGET_TIME}", True, timer_color)
        score_color = GREEN if score >= COIN_TARGET else YELLOW
        score_text = small_font.render(f"Coins: {score}/{COIN_TARGET}", True, score_color)
        screen.blit(timer_text, (10, 10))
        screen.blit(score_text, (10, 50))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()