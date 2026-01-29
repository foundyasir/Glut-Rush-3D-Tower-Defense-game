import math
import time
import random
import json
import os
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# ===============================================================
# --------------------- GLOBAL VARIABLES ------------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.

# Window dimensions
WINDOW_WIDTH = 720
WINDOW_HEIGHT = 960
HALF_WINDOW_WIDTH = WINDOW_WIDTH / 2
HALF_WINDOW_HEIGHT = WINDOW_HEIGHT / 2
WINDOW_ASPECT_RATIO = WINDOW_WIDTH / WINDOW_HEIGHT

# UI dimensions (for coordinate conversions)
UI_WIDTH = 1000
UI_HEIGHT = 800

# View Distance
VIEW_DISTANCE_NEAR_CLIP = 0.1
VIEW_DISTANCE_FAR_CLIP = 2500

# UI
GAME_UI = None

# Camera
GAME_CAMERA = None

# World
GAME_WORLD = None

# Game State Machine
GAME_STATE_MACHINE = None

# Input Handler
GAME_INPUT = None

# Upgrade / Slot Manager
GAME_UPGRADES = None

# Save System
GAME_SAVE_SYSTEM = None

# Game Variables
GAME_COIN_SCORE = 500
GAME_WAVE_NUMBER = 1

# HEALTH AND MANA UPDATES wiith WAVES
HEALTH_UPGRADE_FACTOR = 0.15
MANA_UPGRADE_FACTOR = 0.15


# Player stats (current + max). After each successful wave clear, max stats increase.
GAME_PLAYER_MAX_HEALTH = 100
GAME_PLAYER_MAX_MANA = 100
GAME_PLAYER_HEALTH = GAME_PLAYER_MAX_HEALTH
GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA


# First wave enemy count
FIRST_WAVE_ENEMY_NUMBER = 7

# 24141074: End GLOBAL VARIABLES section.

# ===============================================================
# ---------------------- UPGRADE CONSTANTS -----------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.

# Slot colors
SLOT_LOCKED_COLOR = (1.0, 0.0, 0.0)    # red
SLOT_UNLOCKED_COLOR = (0.0, 1.0, 0.0)  # green

# Costs (tune as you like)
COST_UNLOCK_FRONT_TOWER_SLOT = 100
COST_UNLOCK_CASTLE_TOWER_SLOT = 150
COST_UNLOCK_HERO_SLOT = 200
COST_UNLOCK_SHOOTER_SLOT = 50

# 24141074: End UPGRADE CONSTANTS section.

# ===============================================================
# ---------------------- CAMERA CONSTANTS ------------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.
# These were previously magic numbers inside `Camera`. The tuned defaults
# aim to comfortably frame the lane + side grass in this project.
CAMERA_DEFAULT_ORBIT_RADIUS = 800          # Distance of the camera orbit in the XY plane
CAMERA_DEFAULT_ORBIT_ANGLE_DEG = 270         # Initial orbit angle around the origin
CAMERA_DEFAULT_HEIGHT = 1200                 # Camera Z height
CAMERA_DEFAULT_FOV_Y_DEG = 140               # Vertical field-of-view (degrees)

CAMERA_ROTATE_STEP_DEG = 5                  # Degrees to rotate per key press
CAMERA_HEIGHT_STEP = 25                     # Units to move the camera up/down per key press
CAMERA_MIN_HEIGHT = 300                     # Lower bound for camera height
CAMERA_MAX_HEIGHT = 1200                    # Upper bound for camera height
CAMERA_MENU_ROTATE_SPEED_DEG_PER_SEC = 100.0  # Menu/instructions camera animation speed (time-based)

# 24141074: End CAMERA CONSTANTS section.

# ===============================================================
# --------------------------- Classes ---------------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.
class Camera:
    """Third-person orbit camera."""

    def __init__(
        self,
        radius=CAMERA_DEFAULT_ORBIT_RADIUS,
        angle_deg=CAMERA_DEFAULT_ORBIT_ANGLE_DEG,
        height=CAMERA_DEFAULT_HEIGHT,
        fov_y=CAMERA_DEFAULT_FOV_Y_DEG,
    ):
        self.radius = radius
        self.angle_deg = angle_deg
        self.height = height
        self.fov_y = fov_y

    def calculate_position(self):
        angle_rad = math.radians(self.angle_deg)
        x = math.cos(angle_rad) * self.radius
        y = math.sin(angle_rad) * self.radius
        z = self.height
        return x, y, z

    def rotate_left(self):
        self.angle_deg = (self.angle_deg - CAMERA_ROTATE_STEP_DEG) % 360

    def rotate_right(self):
        self.angle_deg = (self.angle_deg + CAMERA_ROTATE_STEP_DEG) % 360

    def move_up(self):
        self.height = clamp(self.height + CAMERA_HEIGHT_STEP, CAMERA_MIN_HEIGHT, CAMERA_MAX_HEIGHT)

    def move_down(self):
        self.height = clamp(self.height - CAMERA_HEIGHT_STEP, CAMERA_MIN_HEIGHT, CAMERA_MAX_HEIGHT)

    def get_fov_y(self):
        return self.fov_y
    
    def camera_animation_in_menu_and_instructions(self, dt, speed_deg_per_sec=CAMERA_MENU_ROTATE_SPEED_DEG_PER_SEC):
        """Rotate the camera around the origin for menu/instructions screens (time-based)."""
        # Clamp dt to avoid huge jumps if the window is paused/minimized.
        dt = clamp(dt, 0.0, 0.1)
        self.angle_deg = (self.angle_deg + (speed_deg_per_sec * dt)) % 360


class UI:
    def __init__(self):
        self.game_menu_visible = True
        self.game_menu_selected_index = 0

        # Main Menu Positions
        self.game_menu_strings_and_positions = {
            "Glut Rush": (455, 600),
            "<<----------------------->>": (310, 570), # Adjusted for better centering
            "Start Game": (450, 500),
            "Load Game": (450, 450),
            "Instructions": (440, 400),
            "Exit": (480, 350)
        }

        # Instructions Screen Positions (Broken into lines)
        self.instructions_strings_and_positions = {
            "--- INSTRUCTIONS ---": (350, 600),
            "Defend your castle from incoming enemies!": (280, 530),
            "Use arrow keys to move the camera.": (310, 490),
            "Kill enemies with shooters, heroes, and towers!!": (250, 450),
            "Gain coins to buy powerful upgrades!": (300, 410),
            "Press '0', '9', '8' to save the game. While in the pause menu.": (180, 370),
            "'0' For Profile 1, '9' For Profile 2, '8' For Profile 3": (240, 330),
            "Good luck!": (450, 270),
            "Click to return to menu": (360, 200)
        }

        # In-Game UI Buttons and Positions
        self.paused_ingame_ui_strings_and_positions = {
            # Centered for UI_WIDTH = 1000 (approx, based on string lengths)
            "Start Wave": (455, 650),
            "Unlock Front Tower Slot": (390, 600),
            "Unlock Castle Tower Slot": (380, 550),
            "Unlock Hero Slot": (430, 500),
            "Upgrade Shooter": (428, 450),
            "Back to Menu": (450, 400)
        }

        # Load Game UI Strings and Positions
        self.load_game_ui_strings_and_positions = {
            "Load Profile 1": (450, 600),
            "Load Profile 2": (450, 550),
            "Load Profile 3": (450, 500),
            "Back to Menu": (450, 450)
        }

    def draw_menu(self):
        for string, position in self.game_menu_strings_and_positions.items():
            draw_text(position[0], position[1], string)

    def draw_instructions(self):
        for string, position in self.instructions_strings_and_positions.items():
            draw_text(position[0], position[1], string)
    
    def draw_static_ingame_ui(self):
        # Placeholder for in-game UI elements (e.g., score, wave number)
        coins_text = f"Coins: {GAME_COIN_SCORE}"
        wave_text = f"Wave: {GAME_WAVE_NUMBER}"
        hp_text = f"Health: {GAME_PLAYER_HEALTH}"
        mana_text = f"Mana: {GAME_PLAYER_MANA}"

        # Draw Score and Wave Number at top-left corner
        draw_text(20, UI_HEIGHT - 40, coins_text)
        draw_text(20, UI_HEIGHT - 80, wave_text)

        # Draw Health and Mana at top-right corner
        draw_text(UI_WIDTH - 200, UI_HEIGHT - 40, hp_text)
        draw_text(UI_WIDTH - 200, UI_HEIGHT - 80, mana_text)
    
    def draw_paused_ingame_ui(self):
        for string, position in self.paused_ingame_ui_strings_and_positions.items():
            draw_text(position[0], position[1], string)
    
    def draw_load_game_ui(self):
        for string, position in self.load_game_ui_strings_and_positions.items():
            draw_text(position[0], position[1], string)

    def draw_ui(self):
        if self.game_menu_visible:
            self.draw_menu()
        elif self.game_menu_selected_index == 2:
            self.draw_instructions()
        elif GAME_STATE_MACHINE.get_state() == "LOAD_GAME":
            self.draw_load_game_ui()
        else:
            self.draw_static_ingame_ui()
            if GAME_STATE_MACHINE.get_state() == "PAUSED":
                self.draw_paused_ingame_ui()

            # 23101185: BEGIN GAME OVER / VICTORY OVERLAY
            if GAME_STATE_MACHINE.get_state() == "GAME_OVER":
                self.draw_game_over_overlay()
            # 23101185: END GAME OVER / VICTORY OVERLAY


    # 23101185: BEGIN GAME OVER / VICTORY OVERLAY
    def _draw_rect_2d(self, x1, y1, x2, y2, color_rgba):
        """Draw a filled 2D rectangle in UI coordinate space (0..UI_WIDTH, 0..UI_HEIGHT)."""
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, UI_WIDTH, 0, UI_HEIGHT)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        r, g, b, a = color_rgba
        glColor4f(r, g, b, a)
        glBegin(GL_QUADS)
        glVertex2f(x1, y1)
        glVertex2f(x2, y1)
        glVertex2f(x2, y2)
        glVertex2f(x1, y2)
        glEnd()

        glDisable(GL_BLEND)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def draw_game_over_overlay(self):
        # Defeat if HP <= 0, victory if wave number exceeded 3
        if GAME_PLAYER_HEALTH <= 0:
            self._draw_rect_2d(100, 300, 900, 500, (0.8, 0.1, 0.1, 0.8))
            draw_text(400, 420, "!!! DEFEAT !!!")
            draw_text(430, 370, "GAME OVER")
        elif GAME_WAVE_NUMBER > 3:
            self._draw_rect_2d(100, 300, 900, 500, (0.1, 0.8, 0.1, 0.8))
            draw_text(400, 420, "!!! VICTORY !!!")
            draw_text(435, 370, "YOU WIN!")
    # 23101185: END GAME OVER / VICTORY OVERLAY


    def handle_start_game(self):
        self.game_menu_visible = False
        self.game_menu_selected_index = 0

    def handle_load_game(self):
        self.game_menu_visible = False
        self.game_menu_selected_index = 1

    def handle_instructions(self):
        self.game_menu_visible = False
        self.game_menu_selected_index = 2

    def handle_exit(self):
        glutLeaveMainLoop()

    def handle_front_unlock_tower_slot(self):
        if GAME_UPGRADES and GAME_UPGRADES.unlock_front_tower_slot():
            print("Front tower slot unlocked")
        else:
            print("Front tower slot unlock failed (maxed or not enough coins)")
    
    def handle_castle_unlock_tower_slot(self):
        if GAME_UPGRADES and GAME_UPGRADES.unlock_castle_tower_slot():
            print("Castle tower slot unlocked")
        else:
            print("Castle tower slot unlock failed (maxed or not enough coins)")

    def handle_unlock_hero_slot(self):
        if GAME_UPGRADES and GAME_UPGRADES.unlock_hero_slot():
            print("Hero slot unlocked")
        else:
            print("Hero slot unlock failed (maxed or not enough coins)")

    def handle_upgrade_shooter(self):
        # Current UI label is "Upgrade Shooter"; for now it unlocks shooter slots.
        if GAME_UPGRADES and GAME_UPGRADES.unlock_shooter_slot():
            print("Shooter slot unlocked")
        else:
            print("Shooter slot unlock failed (maxed or not enough coins)")


class GameStateMachine:
    def __init__(self):
        self.possible_states = ["MENU", "INSTRUCTIONS", "PLAYING", "PAUSED", "LOAD_GAME", "GAME_OVER"]
        self.state = "MENU"  # Initial state

    def change_state(self, new_state):
        self.state = new_state
    
    def get_state(self):
        return self.state


class UpgradeManager:
    """Handles unlock/upgrade slots and coin deduction."""

    def __init__(
        self,
        max_front_towers=4,
        max_castle_towers=2,
        max_heroes=3,
        max_shooters=5,
    ):
        self.max_front_towers = max_front_towers
        self.max_castle_towers = max_castle_towers
        self.max_heroes = max_heroes
        self.max_shooters = max_shooters

        self.front_towers_unlocked = 0
        self.castle_towers_unlocked = 0
        self.heroes_unlocked = 0
        self.shooters_unlocked = 0

    def _try_spend(self, cost):
        global GAME_COIN_SCORE
        if GAME_COIN_SCORE < cost:
            return False
        GAME_COIN_SCORE -= cost
        return True

    def unlock_front_tower_slot(self):
        if self.front_towers_unlocked >= self.max_front_towers:
            return False
        if not self._try_spend(COST_UNLOCK_FRONT_TOWER_SLOT):
            return False
        self.front_towers_unlocked += 1
        return True

    def unlock_castle_tower_slot(self):
        if self.castle_towers_unlocked >= self.max_castle_towers:
            return False
        if not self._try_spend(COST_UNLOCK_CASTLE_TOWER_SLOT):
            return False
        self.castle_towers_unlocked += 1
        return True

    def unlock_hero_slot(self):
        if self.heroes_unlocked >= self.max_heroes:
            return False
        if not self._try_spend(COST_UNLOCK_HERO_SLOT):
            return False
        self.heroes_unlocked += 1
        return True

    def unlock_shooter_slot(self):
        if self.shooters_unlocked >= self.max_shooters:
            return False
        if not self._try_spend(COST_UNLOCK_SHOOTER_SLOT):
            return False
        self.shooters_unlocked += 1
        return True


class SaveSystem:
    def __init__(self, filename="save file.json"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.path = os.path.join(base_dir, filename)
        self._ensure_file()

    def _default_profile(self):
        return {
            "coins": int(GAME_COIN_SCORE),
            "wave_number": int(GAME_WAVE_NUMBER),
            "player_max_health": int(GAME_PLAYER_MAX_HEALTH),
            "player_max_mana": int(GAME_PLAYER_MAX_MANA),
            "player_health": int(GAME_PLAYER_MAX_HEALTH),
            "player_mana": int(GAME_PLAYER_MAX_MANA),
            "front_towers_unlocked": 0,
            "castle_towers_unlocked": 0,
            "heroes_unlocked": 0,
            "shooters_unlocked": 0,
        }

    def _default_save_data(self):
        p = self._default_profile()
        return {
            "profile1": dict(p),
            "profile2": dict(p),
            "profile3": dict(p),
        }

    def _read_all(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("Save file root must be a dict")
            return data
        except Exception:
            data = self._default_save_data()
            self._write_all(data)
            return data

    def _write_all(self, data):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _ensure_file(self):
        if not os.path.exists(self.path):
            self._write_all(self._default_save_data())
            return

        # If file exists but is invalid, reset it.
        self._read_all()

    def _profile_key(self, profile_index: int):
        if profile_index == 1:
            return "profile1"
        if profile_index == 2:
            return "profile2"
        if profile_index == 3:
            return "profile3"
        raise ValueError("profile_index must be 1, 2, or 3")

    def save_profile(self, profile_index: int):
        global GAME_COIN_SCORE, GAME_WAVE_NUMBER
        global GAME_PLAYER_MAX_HEALTH, GAME_PLAYER_MAX_MANA
        global GAME_PLAYER_HEALTH, GAME_PLAYER_MANA

        data = self._read_all()
        key = self._profile_key(profile_index)

        front_unlocked = int(getattr(GAME_UPGRADES, "front_towers_unlocked", 0)) if GAME_UPGRADES else 0
        castle_unlocked = int(getattr(GAME_UPGRADES, "castle_towers_unlocked", 0)) if GAME_UPGRADES else 0
        heroes_unlocked = int(getattr(GAME_UPGRADES, "heroes_unlocked", 0)) if GAME_UPGRADES else 0
        shooters_unlocked = int(getattr(GAME_UPGRADES, "shooters_unlocked", 0)) if GAME_UPGRADES else 0

        data[key] = {
            "coins": int(GAME_COIN_SCORE),
            "wave_number": int(GAME_WAVE_NUMBER),
            "player_max_health": int(GAME_PLAYER_MAX_HEALTH),
            "player_max_mana": int(GAME_PLAYER_MAX_MANA),
            "player_health": int(GAME_PLAYER_HEALTH),
            "player_mana": int(GAME_PLAYER_MANA),
            "front_towers_unlocked": front_unlocked,
            "castle_towers_unlocked": castle_unlocked,
            "heroes_unlocked": heroes_unlocked,
            "shooters_unlocked": shooters_unlocked,
        }

        self._write_all(data)
        return True

    def load_profile(self, profile_index: int):
        global GAME_COIN_SCORE, GAME_WAVE_NUMBER
        global GAME_PLAYER_MAX_HEALTH, GAME_PLAYER_MAX_MANA
        global GAME_PLAYER_HEALTH, GAME_PLAYER_MANA

        data = self._read_all()
        key = self._profile_key(profile_index)
        profile = data.get(key)
        if not isinstance(profile, dict):
            profile = self._default_profile()
            data[key] = profile
            self._write_all(data)

        GAME_COIN_SCORE = int(profile.get("coins", GAME_COIN_SCORE))
        GAME_WAVE_NUMBER = int(profile.get("wave_number", GAME_WAVE_NUMBER))

        GAME_PLAYER_MAX_HEALTH = int(profile.get("player_max_health", GAME_PLAYER_MAX_HEALTH))
        GAME_PLAYER_MAX_MANA = int(profile.get("player_max_mana", GAME_PLAYER_MAX_MANA))
        GAME_PLAYER_HEALTH = int(profile.get("player_health", GAME_PLAYER_MAX_HEALTH))
        GAME_PLAYER_MANA = int(profile.get("player_mana", GAME_PLAYER_MAX_MANA))

        # Clamp current stats
        GAME_PLAYER_HEALTH = int(clamp(GAME_PLAYER_HEALTH, 0, max(1, GAME_PLAYER_MAX_HEALTH)))
        GAME_PLAYER_MANA = int(clamp(GAME_PLAYER_MANA, 0, max(1, GAME_PLAYER_MAX_MANA)))

        if GAME_UPGRADES:
            GAME_UPGRADES.front_towers_unlocked = int(clamp(profile.get("front_towers_unlocked", 0), 0, GAME_UPGRADES.max_front_towers))
            GAME_UPGRADES.castle_towers_unlocked = int(clamp(profile.get("castle_towers_unlocked", 0), 0, GAME_UPGRADES.max_castle_towers))
            GAME_UPGRADES.heroes_unlocked = int(clamp(profile.get("heroes_unlocked", 0), 0, GAME_UPGRADES.max_heroes))
            GAME_UPGRADES.shooters_unlocked = int(clamp(profile.get("shooters_unlocked", 0), 0, GAME_UPGRADES.max_shooters))

        # Ensure we're not mid-wave after loading.
        if GAME_WORLD and hasattr(GAME_WORLD, "enemies_manager"):
            GAME_WORLD.enemies_manager.stop_wave(clear_entities=True)

        # Let defense systems re-sync with new unlock values.
        if GAME_WORLD and hasattr(GAME_WORLD, "defense_manager") and GAME_WORLD.defense_manager:
            GAME_WORLD.defense_manager.sync_with_unlocks()

        return True



class GameInput:
    def __init__(self):
        pass

    def handle_mouse_click(self, x, y):
        state = GAME_STATE_MACHINE.get_state()

        if state == "MENU":
            # Rough bounding boxes for menu strings rendered in screen space
            bounding_boxes = {
                "Start Game": (400, 480, 580, 520),  # (x_min, y_min, x_max, y_max)
                "Load Game": (400, 430, 570, 470),
                "Instructions": (390, 380, 570, 420),
                "Exit": (450, 330, 530, 370),
            }

            for item, box in bounding_boxes.items():
                x_min, y_min, x_max, y_max = box
                if x_min <= x <= x_max and y_min <= y <= y_max:
                    if item == "Start Game":
                        GAME_UI.handle_start_game()
                        GAME_STATE_MACHINE.change_state("PAUSED")
                        GAME_CAMERA.angle_deg = CAMERA_DEFAULT_ORBIT_ANGLE_DEG
                    elif item == "Load Game":
                        GAME_UI.handle_load_game()
                        GAME_STATE_MACHINE.change_state("LOAD_GAME")
                    elif item == "Instructions":
                        GAME_UI.handle_instructions()
                        GAME_STATE_MACHINE.change_state("INSTRUCTIONS")
                    elif item == "Exit":
                        GAME_UI.handle_exit()
                    break

        elif state == "INSTRUCTIONS":
            # Clicking anywhere returns to main menu
            GAME_UI.game_menu_visible = True
            GAME_UI.game_menu_selected_index = 0
            GAME_STATE_MACHINE.change_state("MENU")
        
        elif state == "PAUSED":
            # Rough bounding boxes for in-game paused UI buttons
            bounding_boxes = {
                "Start Wave": (400, 630, 580, 670),
                "Unlock Front Tower Slot": (340, 580, 640, 620),
                "Unlock Castle Tower Slot": (330, 530, 650, 570),
                "Unlock Hero Slot": (380, 480, 600, 520),
                "Upgrade Shooter": (378, 430, 600, 470),
                "Back to Menu": (450, 380, 600, 420),
            }

            for item, box in bounding_boxes.items():
                x_min, y_min, x_max, y_max = box
                if x_min <= x <= x_max and y_min <= y <= y_max:
                    if item == "Start Wave":
                        GAME_STATE_MACHINE.change_state("PLAYING")
                        if GAME_WORLD:
                            GAME_WORLD.start_wave()
                    elif item == "Unlock Front Tower Slot":
                        GAME_UI.handle_front_unlock_tower_slot()
                        print("Unlock Front Tower Slot clicked")
                    elif item == "Unlock Castle Tower Slot":
                        GAME_UI.handle_castle_unlock_tower_slot()
                        print("Unlock Castle Tower Slot clicked")
                    elif item == "Unlock Hero Slot":
                        GAME_UI.handle_unlock_hero_slot()
                        print("Unlock Hero Slot clicked")
                    elif item == "Upgrade Shooter":
                        GAME_UI.handle_upgrade_shooter()
                        print("Upgrade Shooter clicked")
                    elif item == "Back to Menu":
                        print("Back to Menu clicked")
                        GAME_UI.game_menu_visible = True
                        GAME_UI.game_menu_selected_index = 0
                        GAME_STATE_MACHINE.change_state("MENU")
                    break
        elif state == "LOAD_GAME":
            # Rough bounding boxes for load game UI strings rendered in screen space
            bounding_boxes = {
                "Load Profile 1": (450, 580, 600, 620),
                "Load Profile 2": (450, 530, 600, 570),
                "Load Profile 3": (450, 480, 600, 520),
                "Back to Menu": (450, 430, 600, 470),
            }

            for item, box in bounding_boxes.items():
                x_min, y_min, x_max, y_max = box
                if x_min <= x <= x_max and y_min <= y <= y_max:
                    if item == "Load Profile 1":
                        print("Load Profile 1 clicked")
                        if GAME_SAVE_SYSTEM:
                            GAME_SAVE_SYSTEM.load_profile(1)
                        GAME_UI.game_menu_visible = False
                        GAME_UI.game_menu_selected_index = 0
                        GAME_STATE_MACHINE.change_state("PAUSED")
                        GAME_CAMERA.angle_deg = CAMERA_DEFAULT_ORBIT_ANGLE_DEG
                    elif item == "Load Profile 2":
                        print("Load Profile 2 clicked")
                        if GAME_SAVE_SYSTEM:
                            GAME_SAVE_SYSTEM.load_profile(2)
                        GAME_UI.game_menu_visible = False
                        GAME_UI.game_menu_selected_index = 0
                        GAME_STATE_MACHINE.change_state("PAUSED")
                        GAME_CAMERA.angle_deg = CAMERA_DEFAULT_ORBIT_ANGLE_DEG
                    elif item == "Load Profile 3":
                        print("Load Profile 3 clicked")
                        if GAME_SAVE_SYSTEM:
                            GAME_SAVE_SYSTEM.load_profile(3)
                        GAME_UI.game_menu_visible = False
                        GAME_UI.game_menu_selected_index = 0
                        GAME_STATE_MACHINE.change_state("PAUSED")
                        GAME_CAMERA.angle_deg = CAMERA_DEFAULT_ORBIT_ANGLE_DEG
                    elif item == "Back to Menu":
                        GAME_UI.game_menu_visible = True
                        GAME_UI.game_menu_selected_index = 0
                        GAME_STATE_MACHINE.change_state("MENU")
                    break


class Drawable:
    def draw(self):
        raise NotImplementedError


class Rect2DDrawable(Drawable):
    def __init__(self, bottom_left, top_right, color, z_pos=0):
        self.bottom_left = bottom_left
        self.top_right = top_right
        self.color = color
        self.z_pos = z_pos

    def draw(self):
        set_color(self.color)
        draw_a_rectangle(self.bottom_left, self.top_right, self.z_pos)


class Lane(Rect2DDrawable):
    def __init__(self, length, width, color, z_pos=0):
        self.length = length
        self.width = width
        self.x_min = -self.width / 2
        self.x_max = self.width / 2
        self.y_min = -self.length / 2
        self.y_max = self.length / 2
        super().__init__((self.x_min, self.y_min), (self.x_max, self.y_max), color, z_pos)


class Grass(Drawable):
    def __init__(self, lane: Lane, side_width, color, z_pos=0):
        self.lane = lane
        self.side_width = side_width
        self.color = color
        self.z_pos = z_pos

        self.left_strip = Rect2DDrawable(
            (self.lane.x_min - self.side_width, self.lane.y_min),
            (self.lane.x_min, self.lane.y_max),
            self.color,
            self.z_pos,
        )
        self.right_strip = Rect2DDrawable(
            (self.lane.x_max, self.lane.y_min),
            (self.lane.x_max + self.side_width, self.lane.y_max),
            self.color,
            self.z_pos,
        )

    @property
    def left_center_x(self):
        return self.lane.x_min - (self.side_width / 2)

    @property
    def right_center_x(self):
        return self.lane.x_max + (self.side_width / 2)

    def draw(self):
        self.left_strip.draw()
        self.right_strip.draw()


class Castle2Floor(Drawable):
    def __init__(
        self,
        lane: Lane,
        first_floor_color,
        second_floor_color,
        depth,
        x_pos,
        y_pos_offset_from_lane_bottom,
        floor1_height,
        floor2_depth,
        floor2_height,
    ):
        self.lane = lane

        self.first_floor_color = first_floor_color
        self.second_floor_color = second_floor_color

        self.width = self.lane.width
        self.depth = depth
        self.x_pos = x_pos
        self.y_pos = self.lane.y_min + y_pos_offset_from_lane_bottom

        self.floor1_height = floor1_height
        self.floor1_z = self.floor1_height / 2

        self.floor2_width = self.lane.width
        self.floor2_depth = floor2_depth
        self.floor2_height = floor2_height
        self.floor2_z = self.floor1_height + (self.floor2_height / 2)
        self.floor2_y_pos = self.y_pos - (self.depth / 2) + (self.floor2_depth / 2)

        # Small cubes (crenellations) to make the castle look more detailed
        self.floor1_crenel_size = 60
        self.floor1_crenel_height = 70
        self.floor1_crenel_gap = 40
        self.floor1_crenel_inset = 20

        self.floor2_crenel_size = 40
        self.floor2_crenel_height = 50
        self.floor2_crenel_gap = 30
        self.floor2_crenel_inset = 15

    def _edge_centers_1d(self, min_v, max_v, inset, size, gap):
        start = min_v + inset + (size / 2)
        end = max_v - inset - (size / 2)
        step = size + gap
        centers = []
        v = start
        while v <= end + 1e-6:
            centers.append(v)
            v += step
        return centers

    def _draw_crenellations(self, x_min, x_max, y_min, y_max, top_z, size, height, gap, inset, color):
        # Draw small cubes only on the side edges (left/right battlements)
        set_color(color)
        ys = self._edge_centers_1d(y_min, y_max, inset, size, gap)

        z_center = top_z + (height / 2)

        right_x = x_max - inset - (size / 2)
        left_x = x_min + inset + (size / 2)

        # Left + right edges only.
        # If the edge is too short (e.g., Floor 2 depth), `ys` may only have 1-2 points;
        # in that case we still draw them (they're already inset from the front/back).
        y_positions = ys[1:-1] if len(ys) > 2 else ys
        for y in y_positions:
            for x in (left_x, right_x):
                glPushMatrix()
                glTranslatef(x, y, z_center)
                glScalef(size, size, height)
                glutSolidCube(1)
                glPopMatrix()

    @property
    def x_min(self):
        return self.x_pos - (self.width / 2)

    @property
    def x_max(self):
        return self.x_pos + (self.width / 2)

    @property
    def y_min(self):
        return self.y_pos - (self.depth / 2)

    @property
    def y_max(self):
        return self.y_pos + (self.depth / 2)

    @property
    def top_z(self):
        return self.floor1_height

    @property
    def floor2_x_min(self):
        return self.x_pos - (self.floor2_width / 2)

    @property
    def floor2_x_max(self):
        return self.x_pos + (self.floor2_width / 2)

    @property
    def floor2_y_min(self):
        return self.floor2_y_pos - (self.floor2_depth / 2)

    @property
    def floor2_y_max(self):
        return self.floor2_y_pos + (self.floor2_depth / 2)

    @property
    def floor2_top_z(self):
        return self.floor1_height + self.floor2_height

    def draw(self):
        # --- Draw Floor 1 ---
        set_color(self.first_floor_color)
        glPushMatrix()
        glTranslatef(self.x_pos, self.y_pos, self.floor1_z)
        glScalef(self.width, self.depth, self.floor1_height)
        glutSolidCube(1)
        glPopMatrix()

        # Crenellations on Floor 1 top
        self._draw_crenellations(
            x_min=self.x_min,
            x_max=self.x_max,
            y_min=self.y_min,
            y_max=self.y_max,
            top_z=self.top_z,
            size=self.floor1_crenel_size,
            height=self.floor1_crenel_height,
            gap=self.floor1_crenel_gap,
            inset=self.floor1_crenel_inset,
            color=self.second_floor_color,
        )

        # --- Draw Floor 2 ---
        set_color(self.second_floor_color)
        glPushMatrix()
        glTranslatef(self.x_pos, self.floor2_y_pos, self.floor2_z)
        glScalef(self.floor2_width, self.floor2_depth, self.floor2_height)
        glutSolidCube(1)
        glPopMatrix()

        # Crenellations on Floor 2 top
        self._draw_crenellations(
            x_min=self.floor2_x_min,
            x_max=self.floor2_x_max,
            y_min=self.floor2_y_min,
            y_max=self.floor2_y_max,
            top_z=self.floor2_top_z,
            size=self.floor2_crenel_size,
            height=self.floor2_crenel_height,
            gap=self.floor2_crenel_gap,
            inset=self.floor2_crenel_inset,
            color=self.first_floor_color,
        )


class AreaGroup(Drawable):
    def __init__(self, areas=None):
        self.areas = list(areas or [])

    def draw(self):
        for area in self.areas:
            area.draw()


class FrontTowerAreas(AreaGroup):
    def __init__(
        self,
        lane: Lane,
        grass: Grass,
        color,
        tower_size,
        z_pos,
        first_row_offset_from_lane_bottom,
        second_row_gap,
    ):
        self.lane = lane
        self.grass = grass

        tower_y1_bottom = self.lane.y_min + first_row_offset_from_lane_bottom
        tower_y1_top = tower_y1_bottom + tower_size
        tower_y2_bottom = tower_y1_top + second_row_gap
        tower_y2_top = tower_y2_bottom + tower_size

        l_x_min = self.grass.left_center_x - (tower_size / 2)
        l_x_max = self.grass.left_center_x + (tower_size / 2)
        r_x_min = self.grass.right_center_x - (tower_size / 2)
        r_x_max = self.grass.right_center_x + (tower_size / 2)

        self.slots = [
            Rect2DDrawable((l_x_min, tower_y1_bottom), (l_x_max, tower_y1_top), color, z_pos),
            Rect2DDrawable((l_x_min, tower_y2_bottom), (l_x_max, tower_y2_top), color, z_pos),
            Rect2DDrawable((r_x_min, tower_y1_bottom), (r_x_max, tower_y1_top), color, z_pos),
            Rect2DDrawable((r_x_min, tower_y2_bottom), (r_x_max, tower_y2_top), color, z_pos),
        ]

        def slot_center_xy(slot: Rect2DDrawable):
            x_center = (slot.bottom_left[0] + slot.top_right[0]) / 2
            y_center = (slot.bottom_left[1] + slot.top_right[1]) / 2
            return x_center, y_center

        # Left-to-right unlock order; for equal X, go bottom-to-top.
        self.slots_left_to_right = sorted(self.slots, key=slot_center_xy)

        super().__init__(self.slots)

    def _apply_unlock_colors(self):
        unlocked = GAME_UPGRADES.front_towers_unlocked if GAME_UPGRADES else 0
        for i, slot in enumerate(self.slots_left_to_right):
            slot.color = SLOT_UNLOCKED_COLOR if i < unlocked else SLOT_LOCKED_COLOR

    def draw(self):
        self._apply_unlock_colors()
        super().draw()


class CastleTopAreas(AreaGroup):
    def __init__(
        self,
        castle: Castle2Floor,
        hero_color,
        tower_color,
        hero_size,
        hero_gap,
        tower_size,
        padding,
        y_shift,
        z_epsilon,
    ):
        self.castle = castle

        z_pos = self.castle.top_z + z_epsilon

        # Place areas towards the front half of Floor 1 (not under Floor 2)
        top_area_y_center = self.castle.y_pos + (self.castle.depth / 4) + y_shift

        hero_total_width = (3 * hero_size) + (2 * hero_gap)
        hero_start_x = self.castle.x_pos - (hero_total_width / 2)
        hero_y_min = top_area_y_center - (hero_size / 2)
        hero_y_max = top_area_y_center + (hero_size / 2)

        # Clamp Y so the rectangles always stay on the top surface
        hero_y_min = max(self.castle.y_min + padding, hero_y_min)
        hero_y_max = min(self.castle.y_max - padding, hero_y_max)

        heroes = [
            Rect2DDrawable((hero_start_x, hero_y_min), (hero_start_x + hero_size, hero_y_max), hero_color, z_pos),
            Rect2DDrawable(
                (hero_start_x + (hero_size + hero_gap), hero_y_min),
                (hero_start_x + (2 * hero_size) + hero_gap, hero_y_max),
                hero_color,
                z_pos,
            ),
            Rect2DDrawable(
                (hero_start_x + (2 * (hero_size + hero_gap)), hero_y_min),
                (hero_start_x + (3 * hero_size) + (2 * hero_gap), hero_y_max),
                hero_color,
                z_pos,
            ),
        ]

        tower_y_min = top_area_y_center - (tower_size / 2)
        tower_y_max = top_area_y_center + (tower_size / 2)
        tower_y_min = max(self.castle.y_min + padding, tower_y_min)
        tower_y_max = min(self.castle.y_max - padding, tower_y_max)

        left_tower_x_min = self.castle.x_min + padding
        left_tower_x_max = left_tower_x_min + tower_size
        right_tower_x_max = self.castle.x_max - padding
        right_tower_x_min = right_tower_x_max - tower_size

        towers = [
            Rect2DDrawable((left_tower_x_min, tower_y_min), (left_tower_x_max, tower_y_max), tower_color, z_pos),
            Rect2DDrawable((right_tower_x_min, tower_y_min), (right_tower_x_max, tower_y_max), tower_color, z_pos),
        ]

        # -----------------------------------------------------------
        # Auto-shooter areas (5) on Floor 2 top surface
        # Evenly spaced and centered, same rectangle logic.
        # -----------------------------------------------------------
        shooter_count = 5
        floor2_z_pos = self.castle.floor2_top_z + z_epsilon

        floor2_padding = 10
        floor2_available_width = (self.castle.floor2_x_max - self.castle.floor2_x_min) - (2 * floor2_padding)

        shooter_size = min(70, self.castle.floor2_depth - (2 * floor2_padding))
        shooter_size = max(10, shooter_size)
        shooter_gap = 100

        total_needed = (shooter_count * shooter_size) + ((shooter_count - 1) * shooter_gap)
        if total_needed > floor2_available_width:
            shooter_gap = (floor2_available_width - (shooter_count * shooter_size)) / (shooter_count - 1)
            shooter_gap = max(0, shooter_gap)
            total_needed = (shooter_count * shooter_size) + ((shooter_count - 1) * shooter_gap)

        if (shooter_count * shooter_size) > floor2_available_width:
            shooter_size = floor2_available_width / shooter_count
            shooter_size = max(10, shooter_size)
            shooter_gap = 0
            total_needed = shooter_count * shooter_size

        shooter_start_x = (self.castle.floor2_x_min + floor2_padding) + ((floor2_available_width - total_needed) / 2)
        shooter_y_center = self.castle.floor2_y_pos
        shooter_y_min = shooter_y_center - (shooter_size / 2)
        shooter_y_max = shooter_y_center + (shooter_size / 2)
        shooter_y_min = max(self.castle.floor2_y_min + floor2_padding, shooter_y_min)
        shooter_y_max = min(self.castle.floor2_y_max - floor2_padding, shooter_y_max)

        shooters = []
        for i in range(shooter_count):
            x_min = shooter_start_x + i * (shooter_size + shooter_gap)
            x_max = x_min + shooter_size
            shooters.append(Rect2DDrawable((x_min, shooter_y_min), (x_max, shooter_y_max), tower_color, floor2_z_pos))

        # Keep references for unlock coloring
        self.hero_slots_left_to_right = heroes  # already left-to-right

        def tower_x_center(slot: Rect2DDrawable):
            return (slot.bottom_left[0] + slot.top_right[0]) / 2

        self.castle_tower_slots_left_to_right = sorted(
            towers,
            key=tower_x_center,
        )
        self.shooter_slots_left_to_right = shooters  # already left-to-right

        super().__init__([*heroes, *towers, *shooters])

    def _apply_unlock_colors(self):
        if not GAME_UPGRADES:
            return

        for i, slot in enumerate(self.hero_slots_left_to_right):
            slot.color = SLOT_UNLOCKED_COLOR if i < GAME_UPGRADES.heroes_unlocked else SLOT_LOCKED_COLOR

        for i, slot in enumerate(self.castle_tower_slots_left_to_right):
            slot.color = (
                SLOT_UNLOCKED_COLOR if i < GAME_UPGRADES.castle_towers_unlocked else SLOT_LOCKED_COLOR
            )

        for i, slot in enumerate(self.shooter_slots_left_to_right):
            slot.color = SLOT_UNLOCKED_COLOR if i < GAME_UPGRADES.shooters_unlocked else SLOT_LOCKED_COLOR

    def draw(self):
        self._apply_unlock_colors()
        super().draw()


class World:
    def __init__(self):
        # Core world pieces
        self.lane = Lane(length=1800, width=1000, color=(0.8, 0.7, 0.5), z_pos=0)
        self.grass = Grass(lane=self.lane, side_width=600, color=(0.0, 0.6, 0.0), z_pos=0)
        self.castle = Castle2Floor(
            lane=self.lane,
            first_floor_color=(0.5, 0.5, 0.5),
            second_floor_color=(0.6, 0.6, 0.6),
            depth=400,
            x_pos=0,
            y_pos_offset_from_lane_bottom=-200,
            floor1_height=200,
            floor2_depth=100,
            floor2_height=150,
        )

        # Areas
        self.front_tower_areas = FrontTowerAreas(
            lane=self.lane,
            grass=self.grass,
            color=(1.0, 0.0, 0.0),
            tower_size=150,
            z_pos=0.1,
            first_row_offset_from_lane_bottom=50,
            second_row_gap=100,
        )
        self.castle_top_areas = CastleTopAreas(
            castle=self.castle,
            hero_color=(1.0, 0.0, 0.0),
            tower_color=(1.0, 0.0, 0.0),
            hero_size=110,
            hero_gap=50,
            tower_size=150,
            padding=100,
            y_shift=-50,
            z_epsilon=0.2,
        )

        # Enemies
        self.enemies_manager = EnemiesManager(lane=self.lane, castle=self.castle)

        # 23101122: BEGIN DEFENSE SYSTEMS SETUP
        self.defense_manager = DefenseManager(self)
        # 23101122: END DEFENSE SYSTEMS SETUP
    
    def draw_lane(self):
        self.lane.draw()
    
    def draw_grass(self):
        self.grass.draw()
    
    def draw_castle(self):
        self.castle.draw()

        if GAME_STATE_MACHINE.get_state() in ("PLAYING", "PAUSED"):
            # Only draw the castle HP bar during gameplay (PLAYING or PAUSED)
            # Castle HP bar (world-space)
            max_hp = max(1, GAME_PLAYER_MAX_HEALTH)
            ratio = GAME_PLAYER_HEALTH / max_hp
            draw_health_bar_world(
                x_center=self.castle.x_pos,
                y_bottom=self.castle.y_pos - 120,
                z_pos=self.castle.floor2_top_z + 220,
                width=380,
                height=28,
                ratio=ratio,
                bg_color=(0.7, 0.1, 0.1),
                fg_color=(0.1, 0.8, 0.1),
                z_epsilon=0.5,
            )
    
    def draw_tower_areas(self):
        if not (GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() in ("PLAYING", "PAUSED")):
            return
        self.front_tower_areas.draw()

    def draw_castle_top_areas(self):
        if not (GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() in ("PLAYING", "PAUSED")):
            return
        self.castle_top_areas.draw()

    def start_wave(self):
        self.enemies_manager.start_wave(GAME_WAVE_NUMBER)

    def update(self, dt):
        global GAME_WAVE_NUMBER, GAME_PLAYER_HEALTH, GAME_PLAYER_MANA
        global GAME_PLAYER_MAX_HEALTH, GAME_PLAYER_MAX_MANA

        # Track whether we just finished a wave.
        was_wave_active = self.enemies_manager.wave_active

        self.enemies_manager.update(dt)

        # If the player dies during PLAYING, pause and do NOT increment wave.
        if GAME_PLAYER_HEALTH <= 0:
            # Pause, clear the wave, and refill so the same wave can be retried.
            GAME_PLAYER_HEALTH = GAME_PLAYER_MAX_HEALTH
            GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA
            self.enemies_manager.stop_wave(clear_entities=True)

            # 23101122: BEGIN DEFENSE SYSTEMS CLEANUP
            if hasattr(self, 'defense_manager') and self.defense_manager:
                self.defense_manager.clear_transients()
            # 23101122: END DEFENSE SYSTEMS CLEANUP
            if GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() == "PLAYING":
                GAME_STATE_MACHINE.change_state("PAUSED")
            return

        # If all enemies/projectiles are gone, the wave ended successfully.
        if was_wave_active and not self.enemies_manager.wave_active:
            GAME_WAVE_NUMBER += 1

            # Level-up style scaling: increase max stats every successful wave clear.
            # Increment is multiplicative: delta = max * wave * factor
            GAME_PLAYER_MAX_HEALTH = int(round(GAME_PLAYER_MAX_HEALTH + (GAME_PLAYER_MAX_HEALTH * GAME_WAVE_NUMBER * HEALTH_UPGRADE_FACTOR)))
            GAME_PLAYER_MAX_MANA = int(round(GAME_PLAYER_MAX_MANA + (GAME_PLAYER_MAX_MANA * GAME_WAVE_NUMBER * MANA_UPGRADE_FACTOR)))

            # Restore current stats to new max.
            GAME_PLAYER_HEALTH = GAME_PLAYER_MAX_HEALTH
            GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA
            if GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() == "PLAYING":
                GAME_STATE_MACHINE.change_state("PAUSED")

        # 23101122: BEGIN DEFENSE SYSTEMS UPDATE
        if hasattr(self, 'defense_manager') and self.defense_manager:
            self.defense_manager.sync_with_unlocks()
            self.defense_manager.update(dt)
        # 23101122: END DEFENSE SYSTEMS UPDATE

    def draw_enemies(self):
        self.enemies_manager.draw()

    # 23101122: BEGIN DEFENSE SYSTEMS DRAW
    def draw_defense_systems(self):
        # Only render defenses during gameplay states.
        if not (GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() in ("PLAYING", "PAUSED")):
            return
        # Keep towers in-sync with unlocked slots even while PAUSED.
        if hasattr(self, 'defense_manager') and self.defense_manager:
            self.defense_manager.sync_with_unlocks()
            self.defense_manager.draw()
    # 23101122: END DEFENSE SYSTEMS DRAW

        
class Projectile:
    def __init__(self, position, velocity_y, damage, radius, color):
        self.position = list(position)  # [x, y, z]
        self.velocity_y = velocity_y
        self.damage = damage
        self.radius = radius
        self.color = color
        self.is_dead = False

    def update(self, dt, castle: Castle2Floor):
        if self.is_dead:
            return

        self.position[1] += self.velocity_y * dt

        # Simple collision: if it reaches the castle front edge, it hits.
        if self.position[1] <= castle.y_max:
            self.on_hit_castle()

    def on_hit_castle(self):
        global GAME_PLAYER_HEALTH
        GAME_PLAYER_HEALTH -= self.damage
        self.is_dead = True

    def draw(self):
        if self.is_dead:
            return
        glPushMatrix()
        set_color(self.color)
        glTranslatef(self.position[0], self.position[1], self.position[2])
        draw_glu_sphere(self.radius, slices=12, stacks=12)
        glPopMatrix()


class Enemy:
    def __init__(self, position, speed_units_per_sec, health, radius):
        self.position = list(position)  # [x, y, z]
        self.speed_units_per_sec = speed_units_per_sec
        self.health = health
        self.max_health = health
        self.radius = radius
        self.is_dead = False

    def health_ratio(self):
        if self.max_health <= 0:
            return 0.0
        return self.health / self.max_health

    def update(self, dt, lane: Lane, castle: Castle2Floor, projectiles_out: list[Projectile]):
        if self.is_dead:
            return

        # Move straight down the lane towards the castle
        self.position[1] -= self.speed_units_per_sec * dt

        # Reached castle (simple check)
        if self.position[1] <= castle.y_max:
            self.on_reach_castle()

    def on_reach_castle(self):
        # Default: just disappear on reaching the castle
        self.is_dead = True

    def take_damage(self, damage):
        # Placeholder for future towers/heroes/shooters
        self.health -= damage
        if self.health <= 0:
            self.is_dead = True

    def draw(self):
        if self.is_dead:
            return
        glPushMatrix()
        glTranslatef(self.position[0], self.position[1], self.position[2])
        self.draw_model()
        glPopMatrix()

        # World-space HP bar (drawn on XY plane above the enemy)
        draw_health_bar_world(
            x_center=self.position[0],
            y_bottom=self.position[1] - 20,
            z_pos=self.position[2] + 170,
            width=120,
            height=18,
            ratio=self.health_ratio(),
            bg_color=(0.7, 0.1, 0.1),
            fg_color=(0.1, 0.8, 0.1),
            z_epsilon=0.5,
        )

    def draw_model(self):
        # To be overridden by subclasses
        set_color((1.0, 1.0, 1.0))
        draw_glu_sphere(self.radius, slices=10, stacks=10)


# 23101122: BEGIN DEFENSE SYSTEMS
# ===============================================================
# ---------------------- DEFENSE SYSTEMS ------------------------
# ===============================================================
"""
This block implements the "Defense Systems" feature from the proposal:

  - Auto-Shooters: Mounted on top of the castle (floor-2) and auto-fire at nearest enemy.
  - Placeable Towers (Front lanes): Up to 4 tower slots on the grass sides.
        * Cannon Tower: projectile + splash (burst) damage.
        * Tesla Tower: chain lightning (instant hit) with a short visual effect.
  - Support Towers (Castle floor-1): Up to 2 slots that regenerate Health or Mana during waves.
"""


# Economy reward for kills by defenses
COIN_REWARD_PER_KILL = 25

# Auto-shooter tuning
AUTO_SHOOTER_RANGE = 2300.0
AUTO_SHOOTER_DAMAGE = 8
AUTO_SHOOTER_FIRE_COOLDOWN = 0.45  # seconds
AUTO_SHOOTER_PROJECTILE_SPEED = 1200.0

# Cannon tuning
CANNON_RANGE = 1600.0
CANNON_DAMAGE = 22
CANNON_FIRE_COOLDOWN = 1.55
CANNON_PROJECTILE_SPEED = 900.0
CANNON_SPLASH_RADIUS = 140.0

# Tesla tuning
TESLA_RANGE = 1500.0
TESLA_DAMAGE = 10
TESLA_FIRE_COOLDOWN = 0.65
TESLA_CHAIN_COUNT = 4
TESLA_CHAIN_RANGE = 260.0
TESLA_EFFECT_TTL = 0.12

# Support tower tuning
SUPPORT_HP_REGEN_PER_SEC = 3.0
SUPPORT_MANA_REGEN_PER_SEC = 5.0


def _rect_center_xy(slot):
    """Center of a Rect2DDrawable slot (XY plane)."""
    x_center = (slot.bottom_left[0] + slot.top_right[0]) / 2
    y_center = (slot.bottom_left[1] + slot.top_right[1]) / 2
    return x_center, y_center


def _dist_sq(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    dz = a[2] - b[2]
    return (dx * dx) + (dy * dy) + (dz * dz)


def _nearest_enemy_in_range(origin_xyz, enemies, max_range):
    if not enemies:
        return None
    r2 = max_range * max_range
    best = None
    best_d2 = r2
    for e in enemies:
        if getattr(e, "is_dead", False):
            continue
        d2 = _dist_sq(origin_xyz, e.position)
        if d2 < best_d2:
            best = e
            best_d2 = d2
    return best


def _normalize(vx, vy, vz):
    mag = math.sqrt(vx * vx + vy * vy + vz * vz)
    if mag <= 1e-8:
        return 0.0, 0.0, 0.0
    return vx / mag, vy / mag, vz / mag


def _deal_damage_and_reward(enemy, damage):
    """Deal damage. If this call kills the enemy, reward coins once."""
    global GAME_COIN_SCORE

    if enemy is None or getattr(enemy, "is_dead", False):
        return False

    prev_hp = getattr(enemy, "health", 0)
    enemy.take_damage(damage)
    killed = (prev_hp > 0) and getattr(enemy, "is_dead", False)

    if killed and not getattr(enemy, "_coin_rewarded", False):
        enemy._coin_rewarded = True
        GAME_COIN_SCORE += COIN_REWARD_PER_KILL
    return killed


class DefenseProjectile:
    """Player projectile (supports optional splash damage)."""

    def __init__(self, position, velocity, damage, radius, color, splash_radius=0.0):
        self.position = [float(position[0]), float(position[1]), float(position[2])]
        self.velocity = [float(velocity[0]), float(velocity[1]), float(velocity[2])]
        self.damage = int(damage)
        self.radius = float(radius)
        self.color = color
        self.splash_radius = float(splash_radius)
        self.is_dead = False

    def update(self, dt, enemies, lane: Lane):
        if self.is_dead:
            return

        # Move
        self.position[0] += self.velocity[0] * dt
        self.position[1] += self.velocity[1] * dt
        self.position[2] += self.velocity[2] * dt

        # Despawn if far outside play space
        if (
            abs(self.position[0]) > 2500
            or self.position[1] < lane.y_min - 1200
            or self.position[1] > lane.y_max + 1200
            or self.position[2] < -200
            or self.position[2] > 2500
        ):
            self.is_dead = True
            return

        # Collision with enemies (sphere-sphere)
        hit_enemy = None
        for e in enemies:
            if getattr(e, "is_dead", False):
                continue
            dx = self.position[0] - e.position[0]
            dy = self.position[1] - e.position[1]
            dz = self.position[2] - e.position[2]
            rr = (self.radius + e.radius)
            d2 = (dx * dx) + (dy * dy) + (dz * dz)
            if d2 <= (rr * rr):
                hit_enemy = e
                break

        if hit_enemy is None:
            return

        # Apply damage
        if self.splash_radius > 0.0:
            splash2 = self.splash_radius * self.splash_radius
            cx, cy, cz = hit_enemy.position
            for e in enemies:
                if getattr(e, "is_dead", False):
                    continue
                dx = e.position[0] - cx
                dy = e.position[1] - cy
                dz = e.position[2] - cz
                if (dx * dx) + (dy * dy) + (dz * dz) <= splash2:
                    _deal_damage_and_reward(e, self.damage)
        else:
            _deal_damage_and_reward(hit_enemy, self.damage)

        self.is_dead = True

    def draw(self):
        if self.is_dead:
            return
        glPushMatrix()
        set_color(self.color)
        glTranslatef(self.position[0], self.position[1], self.position[2])
        draw_glu_sphere(self.radius, slices=10, stacks=10)
        glPopMatrix()


class LightningEffect:
    """Short-lived lightning visual built from small cubes."""

    def __init__(self, points, ttl):
        self.points = points  # [(x,y,z), ...]
        self.ttl = float(ttl)
        self.is_dead = False

    def update(self, dt):
        if self.is_dead:
            return
        self.ttl -= dt
        if self.ttl <= 0:
            self.is_dead = True

    def draw(self):
        if self.is_dead or len(self.points) < 2:
            return

        # Draw "dotted lightning" with small cubes along each segment.
        set_color((0.6, 0.85, 1.0))
        cube_size = 10
        step = 35.0

        for i in range(len(self.points) - 1):
            x1, y1, z1 = self.points[i]
            x2, y2, z2 = self.points[i + 1]
            dx = x2 - x1
            dy = y2 - y1
            dz = z2 - z1

            seg_len = math.sqrt((dx * dx) + (dy * dy) + (dz * dz))
            if seg_len <= 1e-6:
                continue

            n = max(1, int(seg_len / step))
            for j in range(n + 1):
                t = j / float(n)
                px = x1 + (dx * t)
                py = y1 + (dy * t)
                pz = z1 + (dz * t)

                glPushMatrix()
                glTranslatef(px, py, pz)
                glScalef(cube_size, cube_size, cube_size)
                glutSolidCube(1)
                glPopMatrix()


class BaseDefense:
    def update(self, dt, enemies_manager, defense_manager):
        raise NotImplementedError

    def draw(self):
        raise NotImplementedError


class AutoShooter(BaseDefense):
    """Mounted on castle top (floor-2). Fires at nearest enemy."""

    def __init__(self, position_xyz):
        self.position = [float(position_xyz[0]), float(position_xyz[1]), float(position_xyz[2])]
        self.cooldown = random.uniform(0.0, AUTO_SHOOTER_FIRE_COOLDOWN)

    def update(self, dt, enemies_manager, defense_manager):
        self.cooldown -= dt
        if self.cooldown > 0:
            return

        target = _nearest_enemy_in_range(self.position, enemies_manager.enemies, AUTO_SHOOTER_RANGE)
        if target is None:
            return

        dx = target.position[0] - self.position[0]
        dy = target.position[1] - self.position[1]
        dz = target.position[2] - self.position[2]
        nx, ny, nz = _normalize(dx, dy, dz)

        speed = AUTO_SHOOTER_PROJECTILE_SPEED
        defense_manager.projectiles.append(
            DefenseProjectile(
                position=(self.position[0], self.position[1], self.position[2]),
                velocity=(nx * speed, ny * speed, nz * speed),
                damage=AUTO_SHOOTER_DAMAGE,
                radius=10,
                color=(0.95, 0.95, 0.2),
            )
        )
        self.cooldown = AUTO_SHOOTER_FIRE_COOLDOWN

    def draw(self):
        glPushMatrix()
        set_color((0.9, 0.9, 0.2))
        glTranslatef(self.position[0], self.position[1], self.position[2])
        glScalef(35, 35, 35)
        glutSolidCube(1)
        glPopMatrix()


class CannonTower(BaseDefense):
    """Projectile tower with splash (burst) damage."""

    def __init__(self, position_xyz):
        self.position = [float(position_xyz[0]), float(position_xyz[1]), float(position_xyz[2])]
        self.cooldown = random.uniform(0.0, CANNON_FIRE_COOLDOWN)

    def update(self, dt, enemies_manager, defense_manager):
        self.cooldown -= dt
        if self.cooldown > 0:
            return

        target = _nearest_enemy_in_range(self.position, enemies_manager.enemies, CANNON_RANGE)
        if target is None:
            return

        dx = target.position[0] - self.position[0]
        dy = target.position[1] - self.position[1]
        dz = target.position[2] - self.position[2]
        nx, ny, nz = _normalize(dx, dy, dz)

        # Slight random spread for a "burst" feel.
        spread = 0.05
        nx += random.uniform(-spread, spread)
        ny += random.uniform(-spread, spread)
        nz += random.uniform(-spread, spread)
        nx, ny, nz = _normalize(nx, ny, nz)

        speed = CANNON_PROJECTILE_SPEED
        defense_manager.projectiles.append(
            DefenseProjectile(
                position=(self.position[0], self.position[1], self.position[2] + 20),
                velocity=(nx * speed, ny * speed, nz * speed),
                damage=CANNON_DAMAGE,
                radius=14,
                color=(0.9, 0.6, 0.2),
                splash_radius=CANNON_SPLASH_RADIUS,
            )
        )
        self.cooldown = CANNON_FIRE_COOLDOWN

    def draw(self):
        x, y, z = self.position

        # Base
        glPushMatrix()
        set_color((0.7, 0.7, 0.7))
        glTranslatef(x, y, z)
        glScalef(55, 55, 50)
        glutSolidCube(1)
        glPopMatrix()

        # Barrel
        glPushMatrix()
        set_color((0.35, 0.35, 0.35))
        glTranslatef(x, y + 18, z + 15)
        glScalef(20, 60, 20)
        glutSolidCube(1)
        glPopMatrix()


class TeslaTower(BaseDefense):
    """Instant-hit chain lightning tower."""

    def __init__(self, position_xyz):
        self.position = [float(position_xyz[0]), float(position_xyz[1]), float(position_xyz[2])]
        self.cooldown = random.uniform(0.0, TESLA_FIRE_COOLDOWN)

    def update(self, dt, enemies_manager, defense_manager):
        self.cooldown -= dt
        if self.cooldown > 0:
            return

        enemies = enemies_manager.enemies
        first = _nearest_enemy_in_range(self.position, enemies, TESLA_RANGE)
        if first is None:
            return

        chain = [first]

        # Build chain by hopping to nearby enemies.
        while len(chain) < TESLA_CHAIN_COUNT:
            last = chain[-1]
            best = None
            best_d2 = TESLA_CHAIN_RANGE * TESLA_CHAIN_RANGE
            for e in enemies:
                if getattr(e, "is_dead", False) or e in chain:
                    continue
                d2 = _dist_sq(last.position, e.position)
                if d2 < best_d2:
                    best = e
                    best_d2 = d2
            if best is None:
                break
            chain.append(best)

        # Deal damage + create effect points
        points = [(self.position[0], self.position[1], self.position[2])]

        for e in chain:
            _deal_damage_and_reward(e, TESLA_DAMAGE)

            # Add slight jitter so the lightning doesn't look perfectly straight.
            jx = random.uniform(-10, 10)
            jy = random.uniform(-10, 10)
            jz = random.uniform(-6, 6)
            points.append((e.position[0] + jx, e.position[1] + jy, e.position[2] + 60 + jz))

        defense_manager.effects.append(LightningEffect(points, TESLA_EFFECT_TTL))
        self.cooldown = TESLA_FIRE_COOLDOWN

    def draw(self):
        x, y, z = self.position

        # Base
        glPushMatrix()
        set_color((0.45, 0.7, 1.0))
        glTranslatef(x, y, z)
        glScalef(50, 50, 45)
        glutSolidCube(1)
        glPopMatrix()

        # Coil
        glPushMatrix()
        set_color((0.9, 0.9, 1.0))
        glTranslatef(x, y, z + 40)
        glScalef(25, 25, 40)
        glutSolidCube(1)
        glPopMatrix()


class SupportTower(BaseDefense):
    """Regenerates either Health or Mana during waves."""

    def __init__(self, position_xyz, kind):
        self.position = [float(position_xyz[0]), float(position_xyz[1]), float(position_xyz[2])]
        self.kind = kind  # "HP" or "MANA"
        self._regen_buffer = 0.0

    def update(self, dt, enemies_manager, defense_manager):
        global GAME_PLAYER_HEALTH, GAME_PLAYER_MANA

        # Only regen while wave is active.
        if not enemies_manager.wave_active:
            self._regen_buffer = 0.0
            return

        if self.kind == "HP":
            self._regen_buffer += SUPPORT_HP_REGEN_PER_SEC * dt
            inc = int(self._regen_buffer)
            if inc > 0:
                self._regen_buffer -= inc
                GAME_PLAYER_HEALTH = int(clamp(GAME_PLAYER_HEALTH + inc, 0, GAME_PLAYER_MAX_HEALTH))
        else:
            self._regen_buffer += SUPPORT_MANA_REGEN_PER_SEC * dt
            inc = int(self._regen_buffer)
            if inc > 0:
                self._regen_buffer -= inc
                GAME_PLAYER_MANA = int(clamp(GAME_PLAYER_MANA + inc, 0, GAME_PLAYER_MAX_MANA))

    def draw(self):
        x, y, z = self.position
        if self.kind == "HP":
            color = (0.2, 0.85, 0.25)
        else:
            color = (0.25, 0.55, 1.0)

        # "Crystal" made from stacked cubes.
        glPushMatrix()
        set_color(color)
        glTranslatef(x, y, z)
        glScalef(40, 40, 55)
        glutSolidCube(1)
        glPopMatrix()

        glPushMatrix()
        set_color((1.0, 1.0, 1.0))
        glTranslatef(x, y, z + 40)
        glScalef(20, 20, 35)
        glutSolidCube(1)
        glPopMatrix()


class DefenseManager:
    """Owns towers/shooters + their projectiles/effects."""

    def __init__(self, world):
        self.world = world

        # Placed defenses.
        self.auto_shooters = []
        self.front_towers = []
        self.support_towers = []

        # Transients.
        self.projectiles = []
        self.effects = []

        # Track last unlock counts so we can respawn objects when slots change.
        self._last_front_unlocked = -1
        self._last_castle_unlocked = -1
        self._last_shooters_unlocked = -1

    def clear_transients(self):
        self.projectiles.clear()
        self.effects.clear()

    def sync_with_unlocks(self):
        """Spawn towers/shooters based on currently unlocked slot counts."""
        if GAME_UPGRADES is None:
            return

        # If the wave is not active, keep the scene clean (no flying bullets/FX).
        if not self.world.enemies_manager.wave_active:
            self.clear_transients()

        # ----- Auto-shooters (floor-2 top) -----
        shooters_unlocked = GAME_UPGRADES.shooters_unlocked
        if shooters_unlocked != self._last_shooters_unlocked:
            self._last_shooters_unlocked = shooters_unlocked
            self.auto_shooters = []

            slots = self.world.castle_top_areas.shooter_slots_left_to_right
            for i in range(min(shooters_unlocked, len(slots))):
                sx, sy = _rect_center_xy(slots[i])
                sz = self.world.castle.floor2_top_z + 45
                self.auto_shooters.append(AutoShooter((sx, sy, sz)))

        # ----- Front towers (grass sides) -----
        front_unlocked = GAME_UPGRADES.front_towers_unlocked
        if front_unlocked != self._last_front_unlocked:
            self._last_front_unlocked = front_unlocked
            self.front_towers = []

            slots = self.world.front_tower_areas.slots_left_to_right
            for i in range(min(front_unlocked, len(slots))):
                tx, ty = _rect_center_xy(slots[i])
                tz = 45

                # Alternate Cannon/Tesla so both exist without needing a placement UI.
                if i % 2 == 0:
                    self.front_towers.append(CannonTower((tx, ty, tz)))
                else:
                    self.front_towers.append(TeslaTower((tx, ty, tz)))

        # ----- Support towers (castle floor-1 top) -----
        castle_unlocked = GAME_UPGRADES.castle_towers_unlocked
        if castle_unlocked != self._last_castle_unlocked:
            self._last_castle_unlocked = castle_unlocked
            self.support_towers = []

            slots = self.world.castle_top_areas.castle_tower_slots_left_to_right
            for i in range(min(castle_unlocked, len(slots))):
                tx, ty = _rect_center_xy(slots[i])
                tz = self.world.castle.top_z + 35
                kind = "HP" if i == 0 else "MANA"
                self.support_towers.append(SupportTower((tx, ty, tz), kind=kind))

    def update(self, dt):
        em = self.world.enemies_manager

        # If wave is not active, nothing to simulate (and keep it clean).
        if not em.wave_active:
            self.clear_transients()
            return

        # Support regen towers
        for t in self.support_towers:
            t.update(dt, em, self)

        # Attackers
        for s in self.auto_shooters:
            s.update(dt, em, self)
        for t in self.front_towers:
            t.update(dt, em, self)

        # Projectiles
        for p in self.projectiles:
            p.update(dt, em.enemies, self.world.lane)
        self.projectiles = [p for p in self.projectiles if not p.is_dead]

        # Effects
        for fx in self.effects:
            fx.update(dt)
        self.effects = [fx for fx in self.effects if not fx.is_dead]

    def draw(self):
        # Placed towers/shooters
        for t in self.front_towers:
            t.draw()
        for s in self.auto_shooters:
            s.draw()
        for t in self.support_towers:
            t.draw()

        # Transients
        for p in self.projectiles:
            p.draw()
        for fx in self.effects:
            fx.draw()


# 23101122: END DEFENSE SYSTEMS


class TomatoWizardEnemy(Enemy):
    def __init__(self, position):
        super().__init__(
            position=position,
            speed_units_per_sec=220.0,
            health=100,
            radius=35,
        )

        self.fireball_damage = 5
        self.direct_damage_to_castle = 10

        self.body_color = (1.0, 0.1, 0.1)
        self.head_color = (0.0, 0.0, 0.0)
        self.body_radius = 70
        self.head_radius = 36
        self.has_shot_fireball = False
        self.is_boss = False

    def update(self, dt, lane: Lane, castle: Castle2Floor, projectiles_out: list[Projectile]):
        if self.is_dead:
            return

        super().update(dt, lane, castle, projectiles_out)

        # Shoot exactly once after covering ~50% of the lane distance
        if self.is_dead:
            return

        if not self.has_shot_fireball:
            lane_mid_y = (lane.y_min + lane.y_max) / 2
            if self.position[1] <= lane_mid_y:
                self.has_shot_fireball = True
                self.shoot_fireball(projectiles_out)

    def shoot_fireball(self, projectiles_out: list[Projectile]):
        # Fireball travels toward the castle (downwards in -Y direction)
        fireball = Projectile(
            position=(self.position[0], self.position[1] - (self.radius + 10), self.position[2] + 35),
            velocity_y=-420.0,
            damage=self.fireball_damage,
            radius=20,
            color=(1.0, 0.4, 0.0),
        )
        projectiles_out.append(fireball)

    def on_reach_castle(self):
        global GAME_PLAYER_HEALTH
        GAME_PLAYER_HEALTH -= self.direct_damage_to_castle
        self.is_dead = True

    def draw_model(self):
        # Body
        set_color(self.body_color)
        draw_glu_sphere(self.body_radius, slices=14, stacks=14)

        # Head
        glPushMatrix()
        set_color(self.head_color)
        glTranslatef(0, 0, self.body_radius + self.head_radius - 5)
        draw_glu_sphere(self.head_radius, slices=12, stacks=12)
        glPopMatrix()

    def boss_spawner(self):
        # Wave 2's last Tomato Wizard spawns as a boss with bigger size and more health and more damage
        if self.is_boss:
            return

        self.is_boss = True

        # Bigger model + collision
        self.radius = int(self.radius * 2)
        self.body_radius = int(self.body_radius * 2)
        self.head_radius = int(self.head_radius * 2)

        # More HP
        self.max_health = int(self.max_health * 2.5)
        self.health = self.max_health

        # More damage
        self.fireball_damage = int(self.fireball_damage * 3)
        self.direct_damage_to_castle = int(self.direct_damage_to_castle * 4)

        # Slightly slower so it's not impossible
        self.speed_units_per_sec = self.speed_units_per_sec * 0.85

        # Visual: darker red boss body
        self.body_color = (0.6, 0.0, 0.0)
        self.head_color = (0.05, 0.05, 0.05)


# 23101185: BEGIN HERO SYSTEM
_CYLINDER_QUADRIC = None


def _get_cylinder_quadric():
    global _CYLINDER_QUADRIC
    if _CYLINDER_QUADRIC is None:
        _CYLINDER_QUADRIC = gluNewQuadric()
    return _CYLINDER_QUADRIC


def draw_cylinder(radius, height, slices=12, stacks=1):
    quad = _get_cylinder_quadric()
    gluCylinder(quad, radius, radius, height, slices, stacks)


class HeroProjectile(Drawable):
    def __init__(self, position, target, damage, speed=300, p_type="standard", world_ref=None):
        self.start_pos = list(position)
        self.position = list(position)
        self.target = target
        self.damage = damage
        self.speed = speed
        self.p_type = p_type
        self.world_ref = world_ref

        self.radius = 5
        self.is_dead = False
        self.time_alive = 0.0

        self.total_duration = 0.0
        self.arc_height = 0.0

        if self.p_type == "bomb":
            self.color = (1.0, 0.5, 0.0)
            self.radius = 12
            self.arc_height = 200.0
            if target:
                dist = math.sqrt(
                    (target.position[0] - position[0]) ** 2
                    + (target.position[1] - position[1]) ** 2
                )
                self.total_duration = dist / max(1.0, self.speed)
        elif self.p_type == "spear":
            self.color = (0.2, 1.0, 0.2)
            self.radius = 3
            self.speed = 600
        else:
            self.color = (1.0, 1.0, 0.0)

    def update(self, dt):
        if self.is_dead:
            return

        self.time_alive += dt

        # If target died and this isn't a bomb, vanish.
        if self.target and getattr(self.target, "is_dead", False) and self.p_type != "bomb":
            self.is_dead = True
            return

        if not self.target:
            self.is_dead = True
            return

        tx, ty, tz = self.target.position

        if self.p_type == "bomb" and self.total_duration > 0:
            t = min(1.0, self.time_alive / self.total_duration)
            self.position[0] = self.start_pos[0] + (tx - self.start_pos[0]) * t
            self.position[1] = self.start_pos[1] + (ty - self.start_pos[1]) * t
            base_z = self.start_pos[2] + (tz - self.start_pos[2]) * t
            arc_z = self.arc_height * 4 * t * (1 - t)
            self.position[2] = base_z + arc_z
            if t >= 1.0:
                self.on_hit()
            return

        dx = tx - self.position[0]
        dy = ty - self.position[1]
        dz = tz - self.position[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist < 10:
            self.on_hit()
            return

        move_dist = self.speed * dt
        if move_dist >= dist:
            self.on_hit()
            return

        self.position[0] += (dx / dist) * move_dist
        self.position[1] += (dy / dist) * move_dist
        self.position[2] += (dz / dist) * move_dist

    def on_hit(self):
        if self.is_dead:
            return

        self.is_dead = True

        if self.target and not getattr(self.target, "is_dead", False):
            self.target.take_damage(self.damage)
            reward_range = getattr(self.target, "coin_reward_range", (10, 20))
            reward = random.randint(reward_range[0], reward_range[1])
            global GAME_COIN_SCORE
            GAME_COIN_SCORE += reward

        if self.p_type == "bomb" and self.world_ref:
            aoe_radius = 150
            for enemy in self.world_ref.enemies_manager.enemies:
                if enemy.is_dead:
                    continue
                d = math.sqrt(
                    (enemy.position[0] - self.position[0]) ** 2
                    + (enemy.position[1] - self.position[1]) ** 2
                )
                if d <= aoe_radius:
                    enemy.take_damage(self.damage)

    def draw(self):
        if self.is_dead:
            return

        glPushMatrix()
        glTranslatef(self.position[0], self.position[1], self.position[2])
        set_color(self.color)

        # No new GLUT primitives: use GLU sphere + scaling.
        if self.p_type == "spear":
            glScalef(1.0, 1.0, 6.0)
        draw_glu_sphere(self.radius, slices=10, stacks=10)

        glPopMatrix()


class Hero:
    def __init__(self, slot_index, x_pos, y_pos, z_pos):
        self.slot_index = slot_index
        self.position = [x_pos, y_pos, z_pos]

        self.mana_per_shot = 8

        self.cooldown_timer = 0.0
        self.cooldown_duration = 2.0

        self.head_radius = 15
        self.body_size = (30, 20, 40)
        self.limb_radius = 6
        self.limb_length = 25
        self.color = (1.0, 1.0, 1.0)

        self.auto_attack_range = 2000
        self.auto_attack_damage = 50
        self.auto_attack_cooldown = 1.0
        self.auto_attack_timer = 0.0

        self.buff_active = False
        self.buff_timer = 0.0
        self.buff_duration = 5.0
        self.buff_multiplier_speed = 3.0
        self.buff_multiplier_damage = 4.0
        self.buff_bar_color = (1.0, 1.0, 0.0)

        self.ability_cost = 40

    def is_visible(self):
        if not GAME_UPGRADES:
            return False
        return self.slot_index < GAME_UPGRADES.heroes_unlocked

    def update(self, dt, world_ref):
        if not self.is_visible():
            return

        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt

        if self.buff_timer > 0:
            self.buff_timer -= dt
            if self.buff_timer <= 0:
                self.buff_active = False

        if self.auto_attack_timer > 0:
            self.auto_attack_timer -= dt
            return

        target = self.find_target(world_ref.enemies_manager.enemies)
        if not target:
            return

        self.shoot_at(target, world_ref)

        cd = self.auto_attack_cooldown
        unlocks = GAME_UPGRADES.heroes_unlocked if GAME_UPGRADES else 0
        if unlocks > 3:
            extra_levels = unlocks - 3
            cd = cd / (1 + (extra_levels * 0.2))
        if self.buff_active:
            cd = cd / self.buff_multiplier_speed
        self.auto_attack_timer = cd

    def find_target(self, enemies):
        best_target = None
        min_dist = self.auto_attack_range
        for enemy in enemies:
            if enemy.is_dead:
                continue
            dist = math.sqrt(
                (enemy.position[0] - self.position[0]) ** 2
                + (enemy.position[1] - self.position[1]) ** 2
            )
            if dist <= min_dist:
                min_dist = dist
                best_target = enemy
        return best_target

    def get_projectile_type(self):
        return "standard"

    def shoot_at(self, target, world_ref):
        global GAME_PLAYER_MANA

        # Shared mana pool fill-up per shot (matches demo behavior)
        if GAME_PLAYER_MANA < GAME_PLAYER_MAX_MANA:
            GAME_PLAYER_MANA += self.mana_per_shot
            if GAME_PLAYER_MANA > GAME_PLAYER_MAX_MANA:
                GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA

        spawn_pos = (self.position[0], self.position[1], self.position[2] + 40)
        dmg = self.auto_attack_damage
        if self.buff_active:
            dmg *= self.buff_multiplier_damage
        p_type = self.get_projectile_type()
        proj = HeroProjectile(spawn_pos, target, dmg, p_type=p_type, world_ref=world_ref)
        world_ref.extra_entities.append(proj)

    def cast_ability(self, world_ref):
        if not self.is_visible():
            return

        if not world_ref.enemies_manager.wave_active:
            print(f"{self.__class__.__name__} ability blocked: No wave active.")
            return

        if self.buff_active:
            print(f"{self.__class__.__name__} ability blocked: Already active.")
            return

        global GAME_PLAYER_MANA
        if GAME_PLAYER_MANA >= self.ability_cost and self.cooldown_timer <= 0:
            GAME_PLAYER_MANA -= self.ability_cost
            self.cooldown_timer = self.cooldown_duration
            self.perform_ability(world_ref)
        else:
            print("Not enough mana or on cooldown!")

    def perform_ability(self, world_ref):
        self.buff_active = True
        self.buff_timer = self.buff_duration

    def draw(self):
        if not self.is_visible():
            return

        glPushMatrix()
        glTranslatef(self.position[0], self.position[1], self.position[2])

        if self.buff_active:
            pulse = (math.sin(time.time() * 20) + 1) / 2
            set_color((1.0, pulse, pulse))
            glScalef(1.5, 1.5, 1.5)
        else:
            set_color(self.color)

        # Body
        glPushMatrix()
        glScalef(self.body_size[0], self.body_size[1], self.body_size[2])
        glutSolidCube(1)
        glPopMatrix()

        # Head
        glPushMatrix()
        glTranslatef(0, 0, self.body_size[2] / 2 + self.head_radius)
        draw_glu_sphere(self.head_radius, slices=10, stacks=10)
        glPopMatrix()

        # Arms (cylinders)
        glPushMatrix()
        glTranslatef(-self.body_size[0] / 2 - self.limb_radius, 0, 10)
        glRotatef(90, 0, 1, 0)
        draw_cylinder(self.limb_radius, self.limb_length)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(self.body_size[0] / 2, 0, 10)
        glRotatef(90, 0, 1, 0)
        draw_cylinder(self.limb_radius, self.limb_length)
        glPopMatrix()

        # Legs
        glPushMatrix()
        glTranslatef(-8, 0, -self.body_size[2] / 2)
        glRotatef(180, 1, 0, 0)
        draw_cylinder(self.limb_radius, self.limb_length)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(8, 0, -self.body_size[2] / 2)
        glRotatef(180, 1, 0, 0)
        draw_cylinder(self.limb_radius, self.limb_length)
        glPopMatrix()

        glPopMatrix()

        # Mana/buff bar (world-space)
        if self.buff_active:
            bar_ratio = max(0.0, self.buff_timer / max(0.001, self.buff_duration))
            bar_color = self.buff_bar_color
        else:
            bar_ratio = GAME_PLAYER_MANA / max(1, GAME_PLAYER_MAX_MANA)
            bar_color = (0.1, 0.1, 1.0)

        draw_health_bar_world(
            self.position[0],
            self.position[1],
            self.position[2] + 60,
            60,
            8,
            bar_ratio,
            (0.1, 0.1, 0.1),
            bar_color,
        )


class Hero1(Hero):
    def __init__(self, slot, x, y, z):
        super().__init__(slot, x, y, z)
        self.color = (0.2, 0.2, 0.8)
        self.ability_cost = 40
        self.buff_bar_color = (1.0, 1.0, 0.0)

    def get_projectile_type(self):
        return "standard"


class Hero2(Hero):
    def __init__(self, slot, x, y, z):
        super().__init__(slot, x, y, z)
        self.color = (0.8, 0.2, 0.2)
        self.ability_cost = 50
        self.buff_bar_color = (1.0, 0.5, 0.0)

    def get_projectile_type(self):
        return "bomb"


class Hero3(Hero):
    def __init__(self, slot, x, y, z):
        super().__init__(slot, x, y, z)
        self.color = (0.2, 0.8, 0.2)
        self.ability_cost = 60
        self.buff_bar_color = (1.0, 0.8, 0.0)

    def get_projectile_type(self):
        return "spear"
# 23101185: END HERO SYSTEM


# 23101185: BEGIN EXTENDED ENEMY SYSTEM
class GorillaGolemEnemy(Enemy):
    def __init__(self, position):
        super().__init__(position=position, speed_units_per_sec=120.0, health=200, radius=50)
        self.max_health = 200

        self.coin_reward_range = (20, 40)

        self.has_regenerated = False
        self.is_regenerating = False
        self.regen_timer = 0.0
        self.regen_duration = 1.0
        self.trigger_y = 0.0

        self.is_attacking_castle = False
        self.castle_attack_timer = 0.0
        self.castle_attack_interval = 2.0
        self.castle_attack_damage = 10

    def update(self, dt, lane, castle, projectiles_out):
        if self.is_dead:
            return

        if self.is_attacking_castle:
            self.castle_attack_timer -= dt
            if self.castle_attack_timer <= 0:
                self.castle_attack_timer = self.castle_attack_interval
                global GAME_PLAYER_HEALTH
                GAME_PLAYER_HEALTH -= self.castle_attack_damage
                print(f"{self.__class__.__name__} bashed wall! HP: {GAME_PLAYER_HEALTH}")
            return

        if self.is_regenerating:
            self.regen_timer -= dt
            if self.regen_timer <= 0:
                self.is_regenerating = False
                self.health = min(self.max_health, self.health + int(self.max_health * 0.25))
            else:
                return

        if not self.has_regenerated and not self.is_regenerating and self.position[1] <= self.trigger_y:
            self.is_regenerating = True
            self.has_regenerated = True
            self.regen_timer = self.regen_duration
            return

        if self.position[1] <= castle.y_max:
            self.on_reach_castle()
            return

        self.position[1] -= self.speed_units_per_sec * dt

    def on_reach_castle(self):
        self.is_attacking_castle = True
        self.castle_attack_timer = 0.0

    def draw_model(self):
        set_color((0.5, 0.5, 0.5))

        glPushMatrix()
        glScalef(1.5, 1.0, 0.8)
        draw_glu_sphere(self.radius, slices=12, stacks=12)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(0, 0, self.radius * 0.8)
        draw_glu_sphere(self.radius * 0.6, slices=12, stacks=12)
        glPopMatrix()

        set_color((0.4, 0.4, 0.4))
        glPushMatrix()
        glTranslatef(-self.radius * 1.2, 0, 0)
        draw_glu_sphere(self.radius * 0.5, slices=12, stacks=12)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(self.radius * 1.2, 0, 0)
        draw_glu_sphere(self.radius * 0.5, slices=12, stacks=12)
        glPopMatrix()

        if self.is_regenerating:
            set_color((0.0, 1.0, 0.0))
            glPushMatrix()
            glTranslatef(0, 0, self.radius + 20)
            glutSolidCube(10)
            glPopMatrix()


class ExtendedTomatoWizardEnemy(TomatoWizardEnemy):
    def __init__(self, position):
        super().__init__(position)
        self.is_attacking_castle = False
        self.castle_attack_timer = 0.0
        self.castle_attack_interval = 2.0
        self.castle_attack_damage = 10

    def update(self, dt, lane, castle, projectiles_out):
        if self.is_dead:
            return

        if self.is_attacking_castle:
            self.castle_attack_timer -= dt
            if self.castle_attack_timer <= 0:
                self.castle_attack_timer = self.castle_attack_interval
                global GAME_PLAYER_HEALTH
                GAME_PLAYER_HEALTH -= self.castle_attack_damage
                print(f"Tomato Wizard bashed wall! HP: {GAME_PLAYER_HEALTH}")
            return

        if not self.has_shot_fireball:
            if self.position[1] <= (lane.y_min + lane.y_max) / 2:
                self.has_shot_fireball = True
                self.shoot_fireball(projectiles_out)

        if self.position[1] <= castle.y_max:
            self.on_reach_castle()
            return

        self.position[1] -= self.speed_units_per_sec * dt

    def on_reach_castle(self):
        if self.is_boss:
            self.castle_attack_damage = 40
        self.is_attacking_castle = True
        self.castle_attack_timer = 0.0


class BossEnemy(GorillaGolemEnemy):
    def __init__(self, position):
        super().__init__(position)
        self.max_health = 1000
        self.health = self.max_health
        self.radius = 70
        self.speed_units_per_sec = 80.0

        self.coin_reward_range = (30, 60)

        self.shoot_timer = 0.0
        self.shoot_interval = 2.0

    def update(self, dt, lane, castle, projectiles_out):
        if self.is_dead:
            return

        self.shoot_timer -= dt
        if self.shoot_timer <= 0 and not self.is_attacking_castle:
            self.shoot_timer = self.shoot_interval
            proj = Projectile(
                position=(self.position[0], self.position[1] - 50, self.position[2]),
                velocity_y=-300,
                damage=20,
                radius=15,
                color=(1.0, 0.0, 0.0),
            )
            projectiles_out.append(proj)

        super().update(dt, lane, castle, projectiles_out)

    def on_reach_castle(self):
        super().on_reach_castle()
        self.castle_attack_damage = 30

    def draw_model(self):
        super().draw_model()
        # No new GLUT primitives: crown as cubes.
        glPushMatrix()
        glTranslatef(0, 0, self.radius + 20)
        set_color((1.0, 1.0, 0.0))
        glScalef(4, 4, 4)
        glutSolidCube(5)
        glPopMatrix()
# 23101185: END EXTENDED ENEMY SYSTEM



class EnemiesManager:
    def __init__(self, lane: Lane, castle: Castle2Floor):
        self.lane = lane
        self.castle = castle

        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []

        self.wave_active = False
        self.enemies_to_spawn = 0
        self.enemies_spawned = 0
        self.spawn_interval_sec = 0.9
        self._spawn_timer = 0.0

    def _pick_spawn_x(self, enemy_radius, spawn_y):
        # Keep enemy fully inside lane bounds (plus a tiny visual margin)
        margin = enemy_radius + 5
        x_min = self.lane.x_min + margin
        x_max = self.lane.x_max - margin

        # If lane is too narrow for the enemy, just fall back to center.
        if x_min >= x_max:
            return 0.0

        # Try a few random samples; reject ones too close to other enemies
        # that are still near the spawn line.
        min_spacing = (enemy_radius * 2) + 10
        candidates = [
            e for e in self.enemies
            if not e.is_dead and abs(e.position[1] - spawn_y) < min_spacing
        ]

        for _ in range(15):
            x = random.uniform(x_min, x_max)
            ok = True
            for e in candidates:
                if abs(e.position[0] - x) < min_spacing:
                    ok = False
                    break
            if ok:
                return x

        # Fall back: accept a random position even if it's close.
        return random.uniform(x_min, x_max)

    def start_wave(self, wave_number):
        self.enemies.clear()
        self.projectiles.clear()

        self.wave_active = True
        self.wave_number = wave_number
        self.enemies_to_spawn = FIRST_WAVE_ENEMY_NUMBER * wave_number
        self.enemies_spawned = 0
        self._spawn_timer = 0.0

    def stop_wave(self, clear_entities=True):
        """Stops the current wave. Optionally clears enemies/projectiles."""
        self.wave_active = False
        self.enemies_to_spawn = 0
        self.enemies_spawned = 0
        self._spawn_timer = 0.0
        if clear_entities:
            self.enemies.clear()
            self.projectiles.clear()

    def _spawn_one(self):
        # Spawn near the top of the lane at a random X (inside lane bounds)
        spawn_y = self.lane.y_max - 60
        spawn_z = 35

        # Use TomatoWizard's radius to compute safe spawn bounds.
        temp_radius = 35
        spawn_x = self._pick_spawn_x(temp_radius, spawn_y)

        enemy = TomatoWizardEnemy(position=(spawn_x, spawn_y, spawn_z))

        # Wave 2: last enemy becomes the boss.
        if getattr(self, "wave_number", 1) == 2 and self.enemies_spawned == (self.enemies_to_spawn - 1):
            enemy.boss_spawner()

        self.enemies.append(enemy)
        self.enemies_spawned += 1

    def update(self, dt):
        if not self.wave_active:
            return

        # Spawn enemies over time
        self._spawn_timer += dt
        while self.enemies_spawned < self.enemies_to_spawn and self._spawn_timer >= self.spawn_interval_sec:
            self._spawn_timer -= self.spawn_interval_sec
            self._spawn_one()

        # Update enemies (movement + fireball spawning)
        for enemy in self.enemies:
            enemy.update(dt, self.lane, self.castle, self.projectiles)

        # Update projectiles
        for proj in self.projectiles:
            proj.update(dt, self.castle)

        # Cleanup dead objects
        self.enemies = [e for e in self.enemies if not e.is_dead]
        self.projectiles = [p for p in self.projectiles if not p.is_dead]

        # End wave when all spawned and all cleared
        if self.enemies_spawned >= self.enemies_to_spawn and not self.enemies and not self.projectiles:
            self.wave_active = False

    def draw(self):
        for enemy in self.enemies:
            enemy.draw()
        for proj in self.projectiles:
            proj.draw()


# 23101185: BEGIN EXTENDED SYSTEMS
class ExtendedEnemiesManager(EnemiesManager):
    def _spawn_one(self):
        spawn_y = self.lane.y_max - 60
        spawn_z = 35

        temp_radius = 35
        spawn_x = self._pick_spawn_x(temp_radius, spawn_y)

        current_wave = getattr(self, "wave_number", 1)
        speed_mult = 1.5 if current_wave > 2 else 1.0
        is_last_enemy = self.enemies_spawned == (self.enemies_to_spawn - 1)

        enemy = None
        if current_wave == 1:
            enemy = ExtendedTomatoWizardEnemy((spawn_x, spawn_y, spawn_z)) if random.random() < 0.6 else GorillaGolemEnemy((spawn_x, spawn_y, 45))
        elif current_wave == 2:
            if is_last_enemy:
                enemy = ExtendedTomatoWizardEnemy((spawn_x, spawn_y, spawn_z))
                enemy.boss_spawner()
            else:
                enemy = ExtendedTomatoWizardEnemy((spawn_x, spawn_y, spawn_z)) if random.random() < 0.5 else GorillaGolemEnemy((spawn_x, spawn_y, 45))
        elif current_wave == 3:
            if is_last_enemy:
                enemy = BossEnemy((spawn_x, spawn_y, 60))
            else:
                enemy = ExtendedTomatoWizardEnemy((spawn_x, spawn_y, spawn_z)) if random.random() < 0.4 else GorillaGolemEnemy((spawn_x, spawn_y, 45))
        else:
            enemy = ExtendedTomatoWizardEnemy((spawn_x, spawn_y, spawn_z)) if random.random() < 0.5 else GorillaGolemEnemy((spawn_x, spawn_y, 45))

        enemy.speed_units_per_sec *= speed_mult
        self.enemies.append(enemy)
        self.enemies_spawned += 1


class ExtendedWorld(World):
    def __init__(self):
        super().__init__()
        self.enemies_manager = ExtendedEnemiesManager(self.lane, self.castle)

        self.heroes = []
        self.extra_entities = []

        hero_slots_pos = []
        for slot in self.castle_top_areas.hero_slots_left_to_right:
            hero_slots_pos.append(
                (
                    (slot.bottom_left[0] + slot.top_right[0]) / 2,
                    (slot.bottom_left[1] + slot.top_right[1]) / 2,
                    slot.z_pos,
                )
            )

        if len(hero_slots_pos) >= 3:
            self.heroes = [
                Hero1(0, *hero_slots_pos[0]),
                Hero2(1, *hero_slots_pos[1]),
                Hero3(2, *hero_slots_pos[2]),
            ]

    def update(self, dt):
        global GAME_WAVE_NUMBER, GAME_PLAYER_HEALTH, GAME_PLAYER_MANA
        global GAME_PLAYER_MAX_HEALTH, GAME_PLAYER_MAX_MANA

        em = self.enemies_manager

        # 24141074: BEGIN RETRY SAME WAVE ON DEATH
        if GAME_PLAYER_HEALTH <= 0:
            # Pause, clear the wave, and refill so the same wave can be retried.
            GAME_PLAYER_HEALTH = GAME_PLAYER_MAX_HEALTH
            GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA

            em.stop_wave(clear_entities=True)
            self.extra_entities = []
            for hero in self.heroes:
                hero.buff_active = False
                hero.buff_timer = 0.0

            # 23101122: BEGIN DEFENSE SYSTEMS CLEANUP
            if hasattr(self, 'defense_manager') and self.defense_manager:
                self.defense_manager.clear_transients()
            # 23101122: END DEFENSE SYSTEMS CLEANUP

            if GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() == "PLAYING":
                GAME_STATE_MACHINE.change_state("PAUSED")
            return
        # 24141074: END RETRY SAME WAVE ON DEATH

        # Immediate wave cleanup: vanish projectiles if all enemies are dead
        if em.wave_active and em.enemies_spawned >= em.enemies_to_spawn and not em.enemies:
            em.projectiles = []
            self.extra_entities = []

        was_wave_active = em.wave_active
        em.update(dt)

        # 23101122: BEGIN DEFENSE SYSTEMS UPDATE
        if hasattr(self, 'defense_manager') and self.defense_manager:
            self.defense_manager.sync_with_unlocks()
            self.defense_manager.update(dt)
        # 23101122: END DEFENSE SYSTEMS UPDATE

        for hero in self.heroes:
            hero.update(dt, self)

        for entity in self.extra_entities:
            entity.update(dt)
        self.extra_entities = [e for e in self.extra_entities if not getattr(e, "is_dead", False)]

        if was_wave_active and not em.wave_active:
            for hero in self.heroes:
                hero.buff_active = False
                hero.buff_timer = 0.0
            self.extra_entities = []

            GAME_WAVE_NUMBER += 1
            GAME_PLAYER_MAX_HEALTH = int(
                round(
                    GAME_PLAYER_MAX_HEALTH
                    + (GAME_PLAYER_MAX_HEALTH * GAME_WAVE_NUMBER * HEALTH_UPGRADE_FACTOR)
                )
            )
            GAME_PLAYER_MAX_MANA = int(
                round(
                    GAME_PLAYER_MAX_MANA
                    + (GAME_PLAYER_MAX_MANA * GAME_WAVE_NUMBER * MANA_UPGRADE_FACTOR)
                )
            )
            GAME_PLAYER_HEALTH = GAME_PLAYER_MAX_HEALTH
            GAME_PLAYER_MANA = GAME_PLAYER_MAX_MANA

            if GAME_WAVE_NUMBER > 3:
                if GAME_STATE_MACHINE:
                    GAME_STATE_MACHINE.change_state("GAME_OVER")
            else:
                if GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() == "PLAYING":
                    GAME_STATE_MACHINE.change_state("PAUSED")

    def draw_castle_top_areas(self):
        if not (GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() in ("PLAYING", "PAUSED")):
            return
        super().draw_castle_top_areas()
        for hero in self.heroes:
            hero.draw()

    def draw_enemies(self):
        super().draw_enemies()
        for entity in self.extra_entities:
            entity.draw()

    def trigger_hero_ability(self, index):
        if 0 <= index < len(self.heroes):
            self.heroes[index].cast_ability(self)
# 23101185: END EXTENDED SYSTEMS

# 24141074: End Classes section.

# ===============================================================
# ------------------------- MATH HELPERS ------------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.

def clamp(value, lo, hi):
    return max(lo, min(hi, value))


# 24141074: End MATH HELPERS section.


# ================================================================
# ------------------------ Helper Functions ----------------------
# ================================================================
# 24141074: Completed all currently existing parts in this section.

# ===== Coordinate Conversion Functions =====
def convert_window_to_opengl_coords(x_win, y_win):
    """Convert window coordinates to OpenGL coordinates."""
    x_opengl = x_win * (UI_WIDTH / WINDOW_WIDTH)
    y_opengl = (WINDOW_HEIGHT - y_win) * (UI_HEIGHT / WINDOW_HEIGHT)
    return x_opengl, y_opengl

# Color Utility Functions
def set_color(color):
    """Sets the current drawing color."""
    glColor3f(color[0], color[1], color[2])


_SPHERE_QUADRIC = None


def draw_glu_sphere(radius, slices=12, stacks=12):
    """Draw a sphere using GLU (uses a cached quadric object)."""
    global _SPHERE_QUADRIC
    if _SPHERE_QUADRIC is None:
        _SPHERE_QUADRIC = gluNewQuadric()
    gluSphere(_SPHERE_QUADRIC, radius, slices, stacks)

# Draw Utility Functions
def draw_a_rectangle(bottom_left, top_right, z_pos=0):
    """Draw a rectangle given bottom-left and top-right coordinates in the XY plane at a fixed Z position."""
    glBegin(GL_QUADS)
    glVertex3f(bottom_left[0], bottom_left[1], z_pos)  # Bottom-left
    glVertex3f(top_right[0], bottom_left[1], z_pos)    # Bottom-right
    glVertex3f(top_right[0], top_right[1], z_pos)      # Top-right
    glVertex3f(bottom_left[0], top_right[1], z_pos)    # Top-left
    glEnd()


def draw_health_bar_world(x_center, y_bottom, z_pos, width, height, ratio, bg_color, fg_color, z_epsilon=0.2):
    """Draw a simple world-space HP bar on the XY plane using draw_a_rectangle only."""
    ratio = clamp(ratio, 0.0, 1.0)

    x0 = x_center - (width / 2)
    x1 = x_center + (width / 2)
    y0 = y_bottom
    y1 = y_bottom + height

    # Background
    set_color(bg_color)
    draw_a_rectangle((x0, y0), (x1, y1), z_pos=z_pos)

    # Foreground (filled part)
    filled_w = width * ratio
    if filled_w > 0:
        set_color(fg_color)
        draw_a_rectangle((x0, y0), (x0 + filled_w, y1), z_pos=z_pos + z_epsilon)


# 24141074: End Helper Functions section.


# ===============================================================
# ------------------------ MAIN FUNCTIONS -----------------------
# ===============================================================
# 24141074: Completed all currently existing parts in this section.
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, UI_WIDTH, 0, UI_HEIGHT)  # left, right, bottom, top

    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def keyboardListener(key, x, y):
    """
    Handles keyboard inputs
    """
    # 23101185: BEGIN HERO ABILITY HOTKEYS
    if key == b'1':
        if GAME_WORLD and hasattr(GAME_WORLD, "trigger_hero_ability"):
            GAME_WORLD.trigger_hero_ability(0)
        return
    if key == b'2':
        if GAME_WORLD and hasattr(GAME_WORLD, "trigger_hero_ability"):
            GAME_WORLD.trigger_hero_ability(1)
        return
    if key == b'3':
        if GAME_WORLD and hasattr(GAME_WORLD, "trigger_hero_ability"):
            GAME_WORLD.trigger_hero_ability(2)
        return
    # 23101185: END HERO ABILITY HOTKEYS

    # 24141074: BEGIN SAVE HOTKEYS (0/9/8) in PAUSED
    if GAME_STATE_MACHINE and GAME_STATE_MACHINE.get_state() == "PAUSED":
        if key in (b'0', b'9', b'8'):
            if not GAME_SAVE_SYSTEM:
                return
            profile = 1 if key == b'0' else (2 if key == b'9' else 3)
            ok = GAME_SAVE_SYSTEM.save_profile(profile)
            if ok:
                print(f"Saved to Profile {profile}")
            return
    # 24141074: END SAVE HOTKEYS (0/9/8) in PAUSED


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys)
    """
    if key == GLUT_KEY_LEFT and GAME_STATE_MACHINE.get_state() != "MENU" and GAME_STATE_MACHINE.get_state() != "INSTRUCTIONS":
        GAME_CAMERA.rotate_left()
    elif key == GLUT_KEY_RIGHT and GAME_STATE_MACHINE.get_state() != "MENU" and GAME_STATE_MACHINE.get_state() != "INSTRUCTIONS":
        GAME_CAMERA.rotate_right()
    elif key == GLUT_KEY_UP and GAME_STATE_MACHINE.get_state() != "MENU" and GAME_STATE_MACHINE.get_state() != "INSTRUCTIONS":
        GAME_CAMERA.move_up()
    elif key == GLUT_KEY_DOWN and GAME_STATE_MACHINE.get_state() != "MENU" and GAME_STATE_MACHINE.get_state() != "INSTRUCTIONS":
        GAME_CAMERA.move_down()


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs 
    """
    x, y = convert_window_to_opengl_coords(x, y)

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        print(f"Left mouse button clicked at ({x}, {y})")
        # Check if click is inside top left box
        GAME_INPUT.handle_mouse_click(x, y)



def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    # Extract camera parameters from GAME_CAMERA
    #camera_pos = GAME_CAMERA.position
    #fovY = GAME_CAMERA.fovY


    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(GAME_CAMERA.get_fov_y(), WINDOW_ASPECT_RATIO, VIEW_DISTANCE_NEAR_CLIP, VIEW_DISTANCE_FAR_CLIP) 
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    # Extract camera position and look-at target
    x, y, z = GAME_CAMERA.calculate_position()
    # Position the camera and set its orientation
    gluLookAt(x, y, z,  # Camera position
              0, 0, 0,  # Look-at target
              0, 0, 1)  # Up vector (z-axis)


def idle():
    """
    Idle function that runs continuously:
    - Triggers screen redraw for real-time updates.
    """
    global _LAST_FRAME_TIME

    now = time.perf_counter()
    if '_LAST_FRAME_TIME' not in globals() or _LAST_FRAME_TIME is None:
        _LAST_FRAME_TIME = now
        glutPostRedisplay()
        return

    dt = now - _LAST_FRAME_TIME
    _LAST_FRAME_TIME = now

    # Time-based camera rotation for menu/instructions/load screens.
    if GAME_CAMERA and GAME_UI and GAME_STATE_MACHINE:
        if GAME_UI.game_menu_visible or GAME_UI.game_menu_selected_index == 2 or GAME_STATE_MACHINE.get_state() == "LOAD_GAME":
            GAME_CAMERA.camera_animation_in_menu_and_instructions(dt)

    # Update simulation only while playing
    if GAME_STATE_MACHINE.get_state() == "PLAYING" and GAME_WORLD:
        # Clamp dt to avoid huge jumps (e.g., window drag)
        dt = min(dt, 0.05)
        GAME_WORLD.update(dt)

    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)  # Set viewport size

    setupCamera()  # Configure camera perspective

    # Draw Sections Here
    GAME_WORLD.draw_lane()
    GAME_WORLD.draw_grass()
    GAME_WORLD.draw_castle()
    GAME_WORLD.draw_enemies()
    GAME_WORLD.draw_castle_top_areas()
    GAME_WORLD.draw_tower_areas()

    # 23101122: BEGIN DEFENSE SYSTEMS DRAW CALL
    if hasattr(GAME_WORLD, 'draw_defense_systems'):
        GAME_WORLD.draw_defense_systems()
    # 23101122: END DEFENSE SYSTEMS DRAW CALL

    # Draw UI Sections Here
    GAME_UI.draw_ui()


    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()

                
# Main function to set up OpenGL window and loop
def initialize():
    global GAME_CAMERA, GAME_UI, GAME_WORLD, GAME_STATE_MACHINE, GAME_INPUT, GAME_UPGRADES, GAME_SAVE_SYSTEM
    # Initialize
    GAME_CAMERA = Camera()
    # 23101185: BEGIN USE EXTENDED WORLD
    GAME_WORLD = ExtendedWorld()
    # 23101185: END USE EXTENDED WORLD
    GAME_UI = UI()
    GAME_STATE_MACHINE = GameStateMachine()
    GAME_INPUT = GameInput()
    GAME_UPGRADES = UpgradeManager(
        max_front_towers=4,
        max_castle_towers=2,
        max_heroes=3,
        max_shooters=5,
    )
    GAME_SAVE_SYSTEM = SaveSystem("save file.json")


def main():
    # Initialize
    initialize()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    glutCreateWindow(b"Glut Rush")  # Create the window

    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop

if __name__ == "__main__":
    main()

# 24141074: End MAIN FUNCTIONS section.
