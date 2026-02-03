import arcade
import json
import os
import random

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 650
SCREEN_TITLE = "Neon Adventure"

CHARACTER_SCALING = 1
TILE_SCALING = 0.5
COIN_SCALING = 0.5
PLAYER_MOVEMENT_SPEED = 5
GRAVITY = 1.1
PLAYER_JUMP_SPEED = 20

LEFT_VIEWPORT_MARGIN = 250
RIGHT_VIEWPORT_MARGIN = 250
BOTTOM_VIEWPORT_MARGIN = 100
TOP_VIEWPORT_MARGIN = 100

class Particle(arcade.SpriteCircle):
    def __init__(self, radius, color):
        super().__init__(radius, color)
        self.change_x = random.uniform(-2, 2)
        self.change_y = random.uniform(-2, 2)
        self.alpha = 255

    def update(self):
        self.center_x += self.change_x
        self.center_y += self.change_y
        self.alpha -= 5
        if self.alpha <= 0:
            self.remove_from_sprite_lists()

class PlayerCharacter(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.scale = CHARACTER_SCALING
        self.textures = []
        
        texture = arcade.make_soft_circle_texture(50, arcade.color.CYAN)
        self.textures.append(texture)
        self.texture = self.textures[0]

    def update_animation(self, delta_time: float = 1 / 60):
        pass

class MenuView(arcade.View):
    def on_show_view(self):
        arcade.set_background_color(arcade.csscolor.DARK_SLATE_BLUE)
        arcade.set_viewport(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT)

    def on_draw(self):
        self.clear()
        arcade.draw_text("NEON ADVENTURE", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
                         arcade.color.CYAN, font_size=50, anchor_x="center", font_name="Kenney Future")
        arcade.draw_text("Нажмите ENTER для начала", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50,
                         arcade.color.WHITE, font_size=20, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER:
            game_view = GameView()
            game_view.setup()
            self.window.show_view(game_view)

class GameOverView(arcade.View):
    def __init__(self, score):
        super().__init__()
        self.score = score

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)
        self.save_score()

    def save_score(self):
        data = {"last_score": self.score}
        with open("scores.json", "w") as f:
            json.dump(data, f)

    def on_draw(self):
        self.clear()
        arcade.draw_text("ИГРА ОКОНЧЕНА", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
                         arcade.color.RED, font_size=50, anchor_x="center")
        arcade.draw_text(f"Ваш счет: {self.score}", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 20,
                         arcade.color.WHITE, font_size=20, anchor_x="center")
        arcade.draw_text("Нажмите R для рестарта", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 80,
                         arcade.color.GRAY, font_size=15, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if key == arcade.key.R:
            game_view = GameView()
            game_view.setup()
            self.window.show_view(game_view)

class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.player_list = None
        self.wall_list = None
        self.coin_list = None
        self.particle_list = None
        
        self.player_sprite = None
        self.physics_engine = None
        
        self.camera = None
        self.gui_camera = None
        
        self.score = 0
        self.level = 1
        
        self.collect_coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")

    def setup(self):
        self.camera = arcade.Camera(self.window.width, self.window.height)
        self.gui_camera = arcade.Camera(self.window.width, self.window.height)
        
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_list = arcade.SpriteList(use_spatial_hash=True)
        self.particle_list = arcade.SpriteList()

        self.player_sprite = PlayerCharacter()
        self.player_sprite.center_x = 128
        self.player_sprite.center_y = 128
        self.player_list.append(self.player_sprite)

        self._generate_level()

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite, gravity_constant=GRAVITY, walls=self.wall_list
        )

    def _generate_level(self):
        for x in range(0, 2000, 64):
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)

        coordinate_list = [[512, 96], [256, 256], [768, 320], [1000, 150], [1200, 400]]
        for coordinate in coordinate_list:
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
            wall.position = coordinate
            self.wall_list.append(wall)

        for i in range(10):
            coin = arcade.Sprite(":resources:images/items/coinGold.png", COIN_SCALING)
            coin.center_x = random.randint(300, 1800)
            coin.center_y = random.randint(100, 500)
            self.coin_list.append(coin)

    def on_draw(self):
        self.clear()
        self.camera.use()
        self.wall_list.draw()
        self.coin_list.draw()
        self.player_list.draw()
        self.particle_list.draw()

        self.gui_camera.use()
        score_text = f"Счет: {self.score} | Уровень: {self.level}"
        arcade.draw_text(score_text, 10, 10, arcade.csscolor.WHITE, 18)

    def on_key_press(self, key, modifiers):
        if key == arcade.key.UP or key == arcade.key.W or key == arcade.key.SPACE:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED
                arcade.play_sound(self.jump_sound)
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.A, arcade.key.RIGHT, arcade.key.D):
            self.player_sprite.change_x = 0

    def center_camera_to_player(self):
        screen_center_x = self.player_sprite.center_x - (self.camera.viewport_width / 2)
        screen_center_y = self.player_sprite.center_y - (self.camera.viewport_height / 2)

        if screen_center_x < 0:
            screen_center_x = 0
        if screen_center_y < 0:
            screen_center_y = 0
            
        player_centered = screen_center_x, screen_center_y
        self.camera.move_to(player_centered)

    def create_particles(self, x, y):
        for _ in range(15):
            particle = Particle(3, arcade.color.GOLD)
            particle.center_x = x
            particle.center_y = y
            self.particle_list.append(particle)

    def update(self, delta_time):
        self.physics_engine.update()
        self.particle_list.update()
        
        coin_hit_list = arcade.check_for_collision_with_list(self.player_sprite, self.coin_list)
        for coin in coin_hit_list:
            coin.remove_from_sprite_lists()
            self.score += 1
            arcade.play_sound(self.collect_coin_sound)
            self.create_particles(coin.center_x, coin.center_y)

        if self.player_sprite.center_y < -100:
            view = GameOverView(self.score)
            self.window.show_view(view)

        if len(self.coin_list) == 0:
            self.level += 1
            self.setup()

        self.center_camera_to_player()

def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    start_view = MenuView()
    window.show_view(start_view)
    arcade.run()

if __name__ == "__main__":
    main()
