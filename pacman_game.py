import pygame
import sys
import random
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
CELL_SIZE = 30
FPS = 10

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (0, 0, 139)

class Direction(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3

class Pacman:
    """Pacman character class"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.mouth_open = True

    def move(self, maze):
        """Move Pacman based on current direction"""
        new_x, new_y = self.x, self.y

        # Try to move in the next direction first
        if self.next_direction == Direction.UP:
            new_y = self.y - 1
        elif self.next_direction == Direction.DOWN:
            new_y = self.y + 1
        elif self.next_direction == Direction.LEFT:
            new_x = self.x - 1
        elif self.next_direction == Direction.RIGHT:
            new_x = self.x + 1

        # Check if the next direction is valid
        if maze.is_valid_move(new_x, new_y):
            self.x, self.y = new_x, new_y
            self.direction = self.next_direction
        else:
            # Continue in current direction if next direction is blocked
            new_x, new_y = self.x, self.y
            if self.direction == Direction.UP:
                new_y = self.y - 1
            elif self.direction == Direction.DOWN:
                new_y = self.y + 1
            elif self.direction == Direction.LEFT:
                new_x = self.x - 1
            elif self.direction == Direction.RIGHT:
                new_x = self.x + 1

            if maze.is_valid_move(new_x, new_y):
                self.x, self.y = new_x, new_y

        self.mouth_open = not self.mouth_open

    def draw(self, screen):
        """Draw Pacman on the screen"""
        center_x = self.x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.y * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 2

        if self.mouth_open:
            # Draw Pacman with mouth open
            if self.direction == Direction.RIGHT:
                pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)
                pygame.draw.polygon(screen, BLACK, [
                    (center_x, center_y),
                    (center_x + radius, center_y - radius // 2),
                    (center_x + radius, center_y + radius // 2)
                ])
            elif self.direction == Direction.LEFT:
                pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)
                pygame.draw.polygon(screen, BLACK, [
                    (center_x, center_y),
                    (center_x - radius, center_y - radius // 2),
                    (center_x - radius, center_y + radius // 2)
                ])
            elif self.direction == Direction.UP:
                pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)
                pygame.draw.polygon(screen, BLACK, [
                    (center_x, center_y),
                    (center_x - radius // 2, center_y - radius),
                    (center_x + radius // 2, center_y - radius)
                ])
            elif self.direction == Direction.DOWN:
                pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)
                pygame.draw.polygon(screen, BLACK, [
                    (center_x, center_y),
                    (center_x - radius // 2, center_y + radius),
                    (center_x + radius // 2, center_y + radius)
                ])
        else:
            # Draw Pacman with mouth closed
            pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)

class Ghost:
    """Ghost enemy class"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.direction = random.choice(list(Direction))
        self.frightened = False
        self.frightened_timer = 0

    def move(self, maze, pacman):
        """Move ghost with simple AI"""
        if self.frightened_timer > 0:
            self.frightened_timer -= 1
            if self.frightened_timer == 0:
                self.frightened = False

        # Simple AI: occasionally try to move towards Pacman, otherwise random
        if not self.frightened and random.random() < 0.3:
            # Chase Pacman
            dx = pacman.x - self.x
            dy = pacman.y - self.y

            if abs(dx) > abs(dy):
                self.direction = Direction.RIGHT if dx > 0 else Direction.LEFT
            else:
                self.direction = Direction.DOWN if dy > 0 else Direction.UP
        else:
            # Random movement or flee when frightened
            if random.random() < 0.2:
                self.direction = random.choice(list(Direction))

        # Try to move in current direction
        new_x, new_y = self.x, self.y
        if self.direction == Direction.UP:
            new_y = self.y - 1
        elif self.direction == Direction.DOWN:
            new_y = self.y + 1
        elif self.direction == Direction.LEFT:
            new_x = self.x - 1
        elif self.direction == Direction.RIGHT:
            new_x = self.x + 1

        if maze.is_valid_move(new_x, new_y):
            self.x, self.y = new_x, new_y
        else:
            # Change direction if blocked
            self.direction = random.choice(list(Direction))

    def make_frightened(self):
        """Make ghost frightened (edible by Pacman)"""
        self.frightened = True
        self.frightened_timer = 50

    def reset_position(self, x, y):
        """Reset ghost to starting position"""
        self.x = x
        self.y = y
        self.frightened = False
        self.frightened_timer = 0

    def draw(self, screen):
        """Draw ghost on the screen"""
        center_x = self.x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.y * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 2

        color = BLUE if self.frightened else self.color

        # Draw ghost body (circle + wavy bottom)
        pygame.draw.circle(screen, color, (center_x, center_y), radius)
        pygame.draw.rect(screen, color, (center_x - radius, center_y, radius * 2, radius))

        # Draw eyes
        eye_radius = 3
        if not self.frightened:
            pygame.draw.circle(screen, WHITE, (center_x - 5, center_y - 5), eye_radius)
            pygame.draw.circle(screen, WHITE, (center_x + 5, center_y - 5), eye_radius)
            pygame.draw.circle(screen, BLACK, (center_x - 5, center_y - 5), eye_radius - 1)
            pygame.draw.circle(screen, BLACK, (center_x + 5, center_y - 5), eye_radius - 1)

class Maze:
    """Maze/Board class"""
    def __init__(self):
        # 0 = empty, 1 = wall, 2 = dot, 3 = power pellet
        self.layout = [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 3, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 3, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 2, 1],
            [1, 2, 2, 2, 2, 1, 2, 2, 2, 1, 1, 2, 2, 2, 1, 2, 2, 2, 2, 1],
            [1, 1, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 1, 1],
            [1, 1, 1, 1, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 1, 1, 1, 1],
            [1, 1, 1, 1, 2, 1, 2, 1, 1, 0, 0, 1, 1, 2, 1, 2, 1, 1, 1, 1],
            [2, 2, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 1, 2, 2, 2, 2, 2, 2, 2],
            [1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1],
            [1, 1, 1, 1, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 1, 1, 1, 1],
            [1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 2, 1],
            [1, 3, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 3, 1],
            [1, 1, 2, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 2, 1, 2, 1, 1],
            [1, 2, 2, 2, 2, 1, 2, 2, 2, 1, 1, 2, 2, 2, 1, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
        ]
        self.total_dots = self.count_dots()

    def count_dots(self):
        """Count total dots in the maze"""
        count = 0
        for row in self.layout:
            for cell in row:
                if cell == 2 or cell == 3:
                    count += 1
        return count

    def is_valid_move(self, x, y):
        """Check if a position is valid (not a wall)"""
        if 0 <= y < len(self.layout) and 0 <= x < len(self.layout[0]):
            return self.layout[y][x] != 1
        return False

    def get_cell(self, x, y):
        """Get cell value at position"""
        if 0 <= y < len(self.layout) and 0 <= x < len(self.layout[0]):
            return self.layout[y][x]
        return 1

    def set_cell(self, x, y, value):
        """Set cell value at position"""
        if 0 <= y < len(self.layout) and 0 <= x < len(self.layout[0]):
            self.layout[y][x] = value

    def draw(self, screen):
        """Draw the maze"""
        for y, row in enumerate(self.layout):
            for x, cell in enumerate(row):
                pos_x = x * CELL_SIZE
                pos_y = y * CELL_SIZE

                if cell == 1:  # Wall
                    pygame.draw.rect(screen, BLUE, (pos_x, pos_y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(screen, DARK_BLUE, (pos_x, pos_y, CELL_SIZE, CELL_SIZE), 1)
                elif cell == 2:  # Dot
                    center_x = pos_x + CELL_SIZE // 2
                    center_y = pos_y + CELL_SIZE // 2
                    pygame.draw.circle(screen, WHITE, (center_x, center_y), 3)
                elif cell == 3:  # Power pellet
                    center_x = pos_x + CELL_SIZE // 2
                    center_y = pos_y + CELL_SIZE // 2
                    pygame.draw.circle(screen, WHITE, (center_x, center_y), 8)

class Game:
    """Main game class"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pacman Game - פקמן")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.reset_game()

    def reset_game(self):
        """Reset game to initial state"""
        self.maze = Maze()
        self.pacman = Pacman(1, 1)
        self.ghosts = [
            Ghost(9, 9, RED),
            Ghost(10, 9, PINK),
            Ghost(9, 10, CYAN),
            Ghost(10, 10, ORANGE)
        ]
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.won = False
        self.dots_eaten = 0

    def handle_events(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.pacman.next_direction = Direction.UP
                elif event.key == pygame.K_DOWN:
                    self.pacman.next_direction = Direction.DOWN
                elif event.key == pygame.K_LEFT:
                    self.pacman.next_direction = Direction.LEFT
                elif event.key == pygame.K_RIGHT:
                    self.pacman.next_direction = Direction.RIGHT
                elif event.key == pygame.K_SPACE and (self.game_over or self.won):
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
        return True

    def update(self):
        """Update game state"""
        if self.game_over or self.won:
            return

        # Move Pacman
        self.pacman.move(self.maze)

        # Check if Pacman ate a dot
        cell = self.maze.get_cell(self.pacman.x, self.pacman.y)
        if cell == 2:  # Regular dot
            self.score += 10
            self.dots_eaten += 1
            self.maze.set_cell(self.pacman.x, self.pacman.y, 0)
        elif cell == 3:  # Power pellet
            self.score += 50
            self.dots_eaten += 1
            self.maze.set_cell(self.pacman.x, self.pacman.y, 0)
            # Make ghosts frightened
            for ghost in self.ghosts:
                ghost.make_frightened()

        # Check if won
        if self.dots_eaten >= self.maze.total_dots:
            self.won = True
            return

        # Move ghosts
        for ghost in self.ghosts:
            ghost.move(self.maze, self.pacman)

        # Check collision with ghosts
        for ghost in self.ghosts:
            if ghost.x == self.pacman.x and ghost.y == self.pacman.y:
                if ghost.frightened:
                    # Pacman ate the ghost
                    self.score += 200
                    ghost.reset_position(9, 9)
                else:
                    # Ghost caught Pacman
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        # Reset positions
                        self.pacman.x, self.pacman.y = 1, 1
                        for i, g in enumerate(self.ghosts):
                            g.reset_position(9 + i % 2, 9 + i // 2)
                    break

    def draw(self):
        """Draw everything"""
        self.screen.fill(BLACK)

        # Draw maze
        self.maze.draw(self.screen)

        # Draw Pacman
        self.pacman.draw(self.screen)

        # Draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen)

        # Draw score and lives
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(score_text, (620, 10))
        self.screen.blit(lives_text, (620, 50))

        # Draw game over or won message
        if self.game_over:
            game_over_text = self.font.render("GAME OVER!", True, RED)
            restart_text = self.font.render("Press SPACE to restart", True, WHITE)
            self.screen.blit(game_over_text, (620, 250))
            self.screen.blit(restart_text, (620, 290))
        elif self.won:
            won_text = self.font.render("YOU WON!", True, YELLOW)
            restart_text = self.font.render("Press SPACE to restart", True, WHITE)
            self.screen.blit(won_text, (620, 250))
            self.screen.blit(restart_text, (620, 290))

        # Draw instructions
        inst_text = self.font.render("Arrow keys to move", True, WHITE)
        esc_text = self.font.render("ESC to quit", True, WHITE)
        self.screen.blit(inst_text, (620, 500))
        self.screen.blit(esc_text, (620, 540))

        pygame.display.flip()

    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
