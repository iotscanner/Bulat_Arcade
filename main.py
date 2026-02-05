import arcade
import json
import random

# Константы
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 650
SCREEN_TITLE = "Neon Adventure"

CHARACTER_SCALING = 0.5
TILE_SCALING = 0.5
COIN_SCALING = 0.5
PLAYER_MOVEMENT_SPEED = 5
GRAVITY = 1.1
PLAYER_JUMP_SPEED = 25

class Particle(arcade.SpriteCircle):
    def __init__(self, radius, color):
        super().__init__(radius, color)
        self.change_x = random.uniform(-2, 2)
        self.change_y = random.uniform(-2, 2)
        self.alpha = 255

    def update(self, delta_time: float = 1/60):
        self.center_x += self.change_x
        self.center_y += self.change_y
        self.alpha -= 5
        if self.alpha <= 0:
            self.remove_from_sprite_lists()

class PlayerCharacter(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.scale = CHARACTER_SCALING
        
        self.idle_texture = arcade.load_texture(":resources:images/animated_characters/female_adventurer/femaleAdventurer_idle.png")
        self.jump_texture = arcade.load_texture(":resources:images/animated_characters/female_adventurer/femaleAdventurer_jump.png")
        self.walk_textures = [
            arcade.load_texture(":resources:images/animated_characters/female_adventurer/femaleAdventurer_walk1.png"),
            arcade.load_texture(":resources:images/animated_characters/female_adventurer/femaleAdventurer_walk2.png")
        ]
        
        self.texture = self.idle_texture
        self.cur_texture = 0

    def update_animation(self, delta_time: float = 1 / 60):
        if self.change_y != 0:
            self.texture = self.jump_texture
            return
        
        if self.change_x == 0:
            self.texture = self.idle_texture
            return
            
        self.cur_texture += 1
        if self.cur_texture >= 20:
            self.cur_texture = 0
        
        frame = self.cur_texture // 10
        self.texture = self.walk_textures[frame]

class MenuView(arcade.View):
    def __init__(self):
        super().__init__()
        self.title_text = arcade.Text(
            "NEON ADVENTURE", 
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
            arcade.color.CYAN, font_size=50, anchor_x="center"
        )
        self.start_text = arcade.Text(
            "Нажмите ENTER для старта", 
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50,
            arcade.color.WHITE, font_size=20, anchor_x="center"
        )

    def on_show_view(self):
        arcade.set_background_color(arcade.csscolor.DARK_SLATE_BLUE)

    def on_draw(self):
        self.clear()
        self.window.default_camera.use()
        self.title_text.draw()
        self.start_text.draw()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER:
            game_view = GameView()
            game_view.setup()
            self.window.show_view(game_view)

class GameOverView(arcade.View):
    def __init__(self, score):
        super().__init__()
        self.score = score
        self.title_text = arcade.Text(
            "GAME OVER", 
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50,
            arcade.color.RED, font_size=50, anchor_x="center"
        )
        self.score_display = arcade.Text(
            f"Счет: {self.score}", 
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 20,
            arcade.color.WHITE, font_size=20, anchor_x="center"
        )
        self.restart_text = arcade.Text(
            "Нажмите R для рестарта", 
            SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 80,
            arcade.color.GRAY, font_size=15, anchor_x="center"
        )

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)
        self.save_score()

    def save_score(self):
        data = {"last_score": self.score}
        try:
            with open("scores.json", "w") as f:
                json.dump(data, f)
        except Exception:
            pass

    def on_draw(self):
        self.clear()
        self.window.default_camera.use()
        self.title_text.draw()
        self.score_display.draw()
        self.restart_text.draw()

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
        
        self.camera = arcade.camera.Camera2D()
        self.gui_camera = arcade.camera.Camera2D()
        
        self.score = 0
        self.level = 1
        
        self.collect_coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")
        self.game_over_sound = arcade.load_sound(":resources:sounds/gameover1.wav")
        
        self.gui_text = arcade.Text(
            "", 20, SCREEN_HEIGHT - 60, 
            arcade.color.WHITE, 14, multiline=True, width=200
        )

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_list = arcade.SpriteList(use_spatial_hash=True)
        self.particle_list = arcade.SpriteList()

        self.player_sprite = PlayerCharacter()
        self.player_sprite.center_x = 128
        self.player_sprite.center_y = 256
        self.player_list.append(self.player_sprite)

        self._load_level_data()

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite, gravity_constant=GRAVITY, walls=self.wall_list
        )
        arcade.set_background_color(arcade.csscolor.SKY_BLUE)

    def _load_level_data(self):
        self.wall_list.clear()
        self.coin_list.clear()

        for x in range(0, 3000, 64):
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)

        platforms = [[400, 200], [600, 350], [900, 200], [1200, 450], [1500, 300], [1800, 500], [2100, 250], [2500, 400]]
        
        for pos in platforms:
            for i in range(3):
                wall = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
                wall.center_x = pos[0] + (i * 64)
                wall.center_y = pos[1]
                self.wall_list.append(wall)
                
                if random.random() > 0.5:
                    coin = arcade.Sprite(":resources:images/items/coinGold.png", COIN_SCALING)
                    coin.center_x = wall.center_x
                    coin.center_y = wall.center_y + 64
                    self.coin_list.append(coin)

    def on_draw(self):
        self.clear()
        
        # Основная камера
        self.camera.use()
        self.wall_list.draw()
        self.coin_list.draw()
        self.player_list.draw()
        self.particle_list.draw()

        # GUI камера
        self.gui_camera.use()
        # Прямоугольник под текстом
        arcade.draw_rect_filled(
            arcade.rect.XYWH(120, SCREEN_HEIGHT - 40, 220, 60), 
            arcade.color.BLACK_OLIVE
        )

        self.gui_text.text = f"Счет: {self.score}\nУровень: {self.level}"
        self.gui_text.draw()

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.UP, arcade.key.W, arcade.key.SPACE):
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED
                arcade.play_sound(self.jump_sound)
        elif key in (arcade.key.LEFT, arcade.key.A):
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.A, arcade.key.RIGHT, arcade.key.D):
            self.player_sprite.change_x = 0

    def center_camera_to_player(self):
        target_x = self.player_sprite.center_x
        target_y = self.player_sprite.center_y

        if target_x < SCREEN_WIDTH / 2: target_x = SCREEN_WIDTH / 2
        if target_y < SCREEN_HEIGHT / 2: target_y = SCREEN_HEIGHT / 2
            
        self.camera.position = (target_x, target_y)

    def create_burst(self, x, y):
        for _ in range(20):
            particle = Particle(4, arcade.color.GOLDENROD)
            particle.center_x = x
            particle.center_y = y
            self.particle_list.append(particle)

    def on_update(self, delta_time):
        self.physics_engine.update()
        self.player_list.update_animation(delta_time)
        self.particle_list.update()
        
        coins_hit = arcade.check_for_collision_with_list(self.player_sprite, self.coin_list)
        for coin in coins_hit:
            coin.remove_from_sprite_lists()
            self.score += 10
            arcade.play_sound(self.collect_coin_sound)
            self.create_burst(coin.center_x, coin.center_y)

        if self.player_sprite.center_y < -200:
            arcade.play_sound(self.game_over_sound)
            view = GameOverView(self.score)
            self.window.show_view(view)

        if len(self.coin_list) == 0:
            self.level += 1
            self.setup()

        self.center_camera_to_player()

def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    window.show_view(MenuView())
    arcade.run()

if __name__ == "__main__":
    main()
