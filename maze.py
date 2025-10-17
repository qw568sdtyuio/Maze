from pygame import *
from random import *
from ui import RetroUI, BG_COLOR
import os

GAME_STATE_MENU = "MENU"
GAME_STATE_PLAYING = "PLAYING"
game_state = GAME_STATE_MENU


window = display.set_mode((1400, 800))
display.set_caption("(*￣0￣)")
cell_size = 100
cols = window.get_rect().width // cell_size
rows = window.get_rect().height // cell_size


class GS(sprite.Sprite):
    def __init__(
        self, x: int, y: int, width: int, height: int, image_path: str
    ) -> sprite.Sprite:
        super().__init__()
        self.image = transform.scale(
            image.load(f"{image_path}/move_right/anim_0.png"), (width, height)
        )
        self.rect = Rect(x, y, width, height)
        self.speed = 10

    def update(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class AS(GS):
    def __init__(
        self, x: int, y: int, width: int, height: int, image_path: str
    ) -> None:
        super().__init__(x, y, width, height, image_path)

        self.animations = {
            "right": [
                f"{image_path}/move_right/{img}"
                for img in os.listdir(f"{image_path}/move_right")
            ],
            "left": [
                f"{image_path}/move_left/{img}"
                for img in os.listdir(f"{image_path}/move_left")
            ],
            "up": [
                f"{image_path}/move_up/{img}"
                for img in os.listdir(f"{image_path}/move_up")
            ],
            "down": [
                f"{image_path}/move_down/{img}"
                for img in os.listdir(f"{image_path}/move_down")
            ],
        }
        self.frame_counter = 0
        self.current_frame = 0
        self.direction = "right"
        self.ANIMATION_SPEED = 3
        self.load_image()

    def load_image(self):
        image_path = None
        try:
            animation_list = self.animations[self.direction]
            image_path = animation_list[self.current_frame]
            self.image = transform.scale(
                image.load(image_path), (self.rect.width, self.rect.height)
            )
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")

    def move(self, dx: int, dy: int, walls: sprite.Group) -> None:
        old_x, old_y = self.rect.x, self.rect.y
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed

        if sprite.spritecollideany(self, walls):
            self.rect.x = old_x

        if sprite.spritecollideany(self, walls):
            self.rect.y = old_y

    def animation(self) -> None:
        if self.frame_counter >= self.ANIMATION_SPEED:
            animation_list = self.animations.get(self.direction)
            if animation_list:
                self.current_frame = (self.current_frame + 1) % len(animation_list)
                self.load_image()
            self.frame_counter = 0


class Enemy(AS):
    def __init__(self, x, y, width, height, image_path, mz, cell_size):
        super().__init__(x, y, width, height, image_path)
        self.mz = mz
        self.cell_size = cell_size
        self.dx = 0
        self.dy = 0

    def get_grid_position(self):
        col = (self.rect.centerx) // self.cell_size
        row = (self.rect.centery) // self.cell_size
        return row, col

    def choose_new_direction(self):
        row, col = self.get_grid_position()
        if (
            row < 0
            or row >= len(self.mz.grid)
            or col < 0
            or col >= len(self.mz.grid[0])
        ):
            return
        cell = self.mz.grid[row][col]
        directions = []
        if not cell["walls"]["left"]:
            directions.append((-1, 0, "left"))
        if not cell["walls"]["right"]:
            directions.append((1, 0, "right"))
        if not cell["walls"]["bottom"]:
            directions.append((0, -1, "down"))
        if not cell["walls"]["top"]:
            directions.append((0, 1, "up"))
        if directions:
            self.dx, self.dy, self.direction = choice(directions)
        else:
            self.dx = self.dy = 0

    def will_hit_wall(self, walls):
        test_rect = self.rect.copy()
        test_rect.x += self.dx * self.speed
        test_rect.y += self.dy * self.speed
        for wall in walls:
            if test_rect.colliderect(wall.rect):
                return True
        return False

    def at_cell_boundary(self):
        x_aligned = self.rect.x % self.cell_size == 0
        y_aligned = self.rect.y % self.cell_size == 0
        if self.dx != 0:
            return x_aligned
        elif self.dy != 0:
            return y_aligned
        return True

    def update(self, screen, walls: sprite.Group):
        screen.blit(self.image, (self.rect.x, self.rect.y))
        if self.will_hit_wall(walls) or (self.dx == 0 and self.dy == 0):
            if self.at_cell_boundary():
                self.choose_new_direction()
            else:
                self.dx = self.dy = 0
        if self.dx != 0 or self.dy != 0:
            if not self.will_hit_wall(walls):
                self.move(self.dx, self.dy, walls)
                self.frame_counter += 1
                self.animation()
            else:
                self.dx = self.dy = 0
                self.frame_counter = 0
                self.current_frame = 0
                self.load_image()
        else:
            self.frame_counter = 0
            self.current_frame = 0
            self.load_image()


class BJ(AS):
    def update(self, screen, walls: sprite.Group):
        screen.blit(self.image, (self.rect.x, self.rect.y))
        keys = key.get_pressed()
        is_moving = False
        dx, dy = 0, 0
        if keys[K_a]:
            dx = -1
            is_moving = True
            self.direction = "left"
        if keys[K_d]:
            dx = +1
            is_moving = True
            self.direction = "right"
        if keys[K_s]:
            dy = +1
            is_moving = True
            self.direction = "down"
        if keys[K_w]:
            dy = -1
            is_moving = True
            self.direction = "up"

        if is_moving:
            self.move(dx, dy, walls)
            self.frame_counter += 1
            self.animation()
        else:
            if self.frame_counter != 0 or self.current_frame != 0:
                self.frame_counter = 0
                self.current_frame = 0
                self.load_image()


class Wall(sprite.Sprite):
    def __init__(self, x, y, width, height, color=(100, 100, 100)):
        super().__init__()
        self.image = Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)


class Maze:
    def __init__(self, cols, rows, cell_size):
        self.cols = cols // cell_size
        self.rows = rows // cell_size
        self.cell_size = cell_size
        self.grid = []
        for i in range(rows):
            row = []
            for j in range(cols):
                row.append(
                    {
                        "visited": False,
                        "walls": {
                            "top": True,
                            "right": True,
                            "bottom": True,
                            "left": True,
                        },
                    }
                )
            self.grid.append(row)
        self.walls = sprite.Group()
        self.generate_maze(0, 0)
        self.create_walls()

    def generate_maze(self, r, c):
        self.grid[r][c]["visited"] = True
        neighbors = []
        if r > 0 and not self.grid[r - 1][c]["visited"]:
            neighbors.append((r - 1, c, "top", "bottom"))
        if c > 0 and not self.grid[r][c - 1]["visited"]:
            neighbors.append((r, c - 1, "left", "right"))
        if c < self.cols - 1 and not self.grid[r][c + 1]["visited"]:
            neighbors.append((r, c + 1, "right", "left"))
        if r < self.rows - 1 and not self.grid[r + 1][c]["visited"]:
            neighbors.append((r + 1, c, "bottom", "top"))
        shuffle(neighbors)
        for next_r, next_c, wall_to_remove, opposite_wall in neighbors:
            if not self.grid[next_r][next_c]["visited"]:
                self.grid[r][c]["walls"][wall_to_remove] = False
                self.grid[next_r][next_c]["walls"][opposite_wall] = False
                self.generate_maze(next_r, next_c)

    def draw(self, screen):
        self.walls.draw(screen)

    def create_walls(self):
        for r in range(self.rows):
            for c in range(self.cols):
                x = c * self.cell_size
                y = r * self.cell_size
                if self.grid[r][c]["walls"]["top"]:
                    self.walls.add(Wall(x, y, self.cell_size, 5))
                if self.grid[r][c]["walls"]["right"]:
                    self.walls.add(Wall(x + self.cell_size - 5, y, 5, self.cell_size))
                if self.grid[r][c]["walls"]["bottom"]:
                    self.walls.add(Wall(x, y + self.cell_size - 5, self.cell_size, 5))
                if self.grid[r][c]["walls"]["left"]:
                    self.walls.add(Wall(x, y, 5, self.cell_size, 5))


bj = BJ(x=10, y=10, width=75, height=75, image_path="./assets/hero")

ui = RetroUI(window.get_rect().width, window.get_rect().height, title="MAZE WOLF")
Maze_2 = Maze(window.get_rect().width, window.get_rect().height, 100)
mz = True


FPS = 24
clock = time.Clock()

GAME_STATE_MENU = "MENU"
GAME_STATE_PLAYING = "PLAYING"

game_state = GAME_STATE_MENU
level = 1
status_message = None


maze = None
player = None
enemy1 = None
enemy2 = None


def setup_level():
    """Create a new maze and place the player and enemies for the current level."""
    global maze, player, enemy1, enemy2
    maze = Maze(cols, rows, cell_size)

    player = BJ(x=10, y=10, width=75, height=75, image_path="./assets/hero")

    def random_pos():
        x = randint(0, cols - 1) * cell_size + 15
        y = randint(0, rows - 1) * cell_size + 15
        return x, y

    ex1, ey1 = random_pos()
    ex2, ey2 = random_pos()

    enemy1 = Enemy(
        x=ex1,
        y=ey1,
        width=70,
        height=70,
        image_path="./assets/enemy/",
        mz=Maze_2,
        cell_size=100,
    )

    enemy2 = Enemy(
        x=ex2,
        y=ey2,
        width=70,
        height=70,
        image_path="./assets/enemy/",
        mz=Maze_2,
        cell_size=100,
    )


while mz:
    window.fill((1, 19, 45))
    if game_state == GAME_STATE_MENU:
        ui.draw_menu(window, status_message)
    elif game_state == GAME_STATE_PLAYING:
        Maze_2.draw(window)
        player.update(window, Maze_2.walls)
        enemy1.update(window, Maze_2.walls)
        enemy2.update(window, Maze_2.walls)

        if sprite.spritecollide(player, sprite.Group(enemy1, enemy2), False):
            game_state = GAME_STATE_MENU
            status_message = "Ты проиграл"

        if player.rect.x >= 1000 and player.rect.y >= 700:
            level += 1
            setup_level()

            ui.start_level_announce(1500)

    for r in event.get():
        if r.type == QUIT:
            mz = False
        elif game_state == GAME_STATE_MENU:
            action = ui.handle_menu_event(r)
            if action == "new_game":
                level = 1
                setup_level()
                status_message = None

                ui.start_level_announce(1200)
                game_state = GAME_STATE_PLAYING
            elif action == "exit":
                window.quit()
        elif game_state == GAME_STATE_PLAYING:
            if r.type == KEYDOWN and r.key == K_ESCAPE:
                game_state = GAME_STATE_MENU
                status_message = None
    display.update()
    clock.tick(FPS)

