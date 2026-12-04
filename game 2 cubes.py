from turtle import Screen, Turtle
import time
import math
import random

# --- Screen Setup ---
screen = Screen()
screen.setup(900, 600)
screen.title("Head Stomp Duel")
screen.bgcolor("#222")
screen.tracer(0)  # manual updates for smooth animation

# --- Constants and Physics ---
FPS = 60
DT = 1 / FPS
GRAVITY = -1500.0  # pixels per second^2 (scaled for feel)
FRICTION = 0.40    # horizontal damping each frame
GROUND_Y = 0
LEFT_BOUND = -420
RIGHT_BOUND = 420

# Hill parameters (circle) - will be changed per level
HILL_CENTER_X = 0
HILL_CENTER_Y = -40
HILL_RADIUS = 140

# Player tuning
PLAYER_WIDTH = 30
PLAYER_HEIGHT = 30
MOVE_ACCEL = 1200.0      # horizontal acceleration px/s^2
MAX_RUN_SPEED = 220.0    # px/s
JUMP_VELOCITY = 420.0    # initial jump velocity px/s
HOLD_JUMP_BOOST = 180.0  # extra upward while holding for short time
HOLD_JUMP_TIME = 0.12    # seconds of extra lift when holding

# --- Utility functions ---
def hill_surface_y(x):
    """Return the y coordinate of the hill surface at world x.
       If no hill (radius <= 0) or x is outside the hill, return a value below ground."""
    if HILL_RADIUS <= 0:
        return -9999
    dx = x - HILL_CENTER_X
    if abs(dx) > HILL_RADIUS:
        return -9999  # no hill here
    # circle equation: (x - cx)^2 + (y - cy)^2 = r^2
    # solve for y (upper half)
    y = HILL_CENTER_Y + math.sqrt(max(0, HILL_RADIUS**2 - dx**2))
    return y

# --- HUD ---
hud = Turtle(visible=False)
hud.penup()
hud.color("white")
hud.goto(-420, 260)

def draw_hud(p1_score, p2_score):
    hud.clear()
    hud.write(
        f"Blue  W A D  |  Red  ↑ ← →    |   Blue: {p1_score}   Red: {p2_score}",
        font=("Arial", 14, "normal")
    )

# --- Player Class ---
class Player(Turtle):
    def __init__(self, color, start_x):
        super().__init__(visible=False)
        self.shape("square")
        self.shapesize(stretch_wid=PLAYER_HEIGHT/20, stretch_len=PLAYER_WIDTH/20)
        self.color(color)
        self.penup()
        self.goto(start_x, GROUND_Y)
        self.showturtle()
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = True
        self.hold_jump_timer = 0.0
        self.controls = {"left": False, "right": False, "jump": False}
        self.spawn_x = start_x

    def reset(self):
        self.goto(self.spawn_x, GROUND_Y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = True
        self.hold_jump_timer = 0.0
        self.controls = {"left": False, "right": False, "jump": False}

    def bbox(self):
        x, y = self.xcor(), self.ycor()
        half_w = PLAYER_WIDTH / 2
        half_h = PLAYER_HEIGHT / 2
        return (x - half_w, y - half_h, x + half_w, y + half_h)

# --- Create players ---
p1 = Player("dodgerblue", -220)
p2 = Player("tomato", 220)

# --- Ground and hill visuals (reused across levels) ---
ground = Turtle(visible=False)
ground.penup()
ground.color("#444")

hill_draw = Turtle(visible=False)
hill_draw.penup()
hill_draw.color("forestgreen")

def draw_ground():
    ground.clear()
    ground.penup()
    ground.goto(-450, GROUND_Y - 2)
    ground.setheading(0)
    ground.pendown()
    ground.begin_fill()
    ground.forward(900)
    ground.right(90)
    ground.forward(10)
    ground.right(90)
    ground.forward(900)
    ground.end_fill()
    ground.penup()

def draw_hill_visual(cx, cy, radius):
    hill_draw.clear()
    if radius <= 0:
        return
    hill_draw.penup()
    hill_draw.goto(cx - radius, cy)
    hill_draw.setheading(0)
    hill_draw.color("forestgreen")
    hill_draw.begin_fill()
    hill_draw.pendown()
    steps = 120
    for i in range(steps + 1):
        angle = math.pi * i / steps  # 0..pi
        x = cx - radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        hill_draw.goto(x, y)
    hill_draw.goto(cx + radius, cy - 200)
    hill_draw.goto(cx - radius, cy - 200)
    hill_draw.end_fill()
    hill_draw.penup()

# --- LEVEL DEFINITIONS ---
# 5 simple variations of hill position/size/background
levels = [
# 1–50
{"name": "Tiny Hill 1", "bg": "#113", "hill_cx": 0, "hill_cy": -20, "hill_r": 80},
{"name": "Big Hill 2", "bg": "#332", "hill_cx": 0, "hill_cy": -60, "hill_r": 200},
{"name": "Left Hill 3", "bg": "#223", "hill_cx": -180, "hill_cy": -40, "hill_r": 140},
{"name": "Right Hill 4", "bg": "#232", "hill_cx": 180, "hill_cy": -40, "hill_r": 140},
{"name": "Flat 5", "bg": "#334", "hill_cx": 0, "hill_cy": -40, "hill_r": -1},
{"name": "High Hill 6", "bg": "#311", "hill_cx": 0, "hill_cy": 20, "hill_r": 120},
{"name": "Double Hill Left 7", "bg": "#242", "hill_cx": -120, "hill_cy": -40, "hill_r": 100},
{"name": "Double Hill Right 8", "bg": "#242", "hill_cx": 120, "hill_cy": -40, "hill_r": 100},
{"name": "Wide Hill 9", "bg": "#553", "hill_cx": 0, "hill_cy": -80, "hill_r": 260},
{"name": "Low Flat 10", "bg": "#446", "hill_cx": 0, "hill_cy": -100, "hill_r": -1},
{"name": "Dark Arena 11", "bg": "#111", "hill_cx": 0, "hill_cy": -40, "hill_r": 140},
{"name": "Bright Arena 12", "bg": "#777", "hill_cx": 0, "hill_cy": -40, "hill_r": 140},
{"name": "Left Slope 13", "bg": "#363", "hill_cx": -250, "hill_cy": -40, "hill_r": 200},
{"name": "Right Slope 14", "bg": "#363", "hill_cx": 250, "hill_cy": -40, "hill_r": 200},
{"name": "Tiny Hill 15", "bg": "#224", "hill_cx": 20, "hill_cy": -25, "hill_r": 90},
{"name": "Big Hill 16", "bg": "#443", "hill_cx": -10, "hill_cy": -70, "hill_r": 180},
{"name": "Left Hill 17", "bg": "#234", "hill_cx": -160, "hill_cy": -30, "hill_r": 130},
{"name": "Right Hill 18", "bg": "#242", "hill_cx": 160, "hill_cy": -35, "hill_r": 150},
{"name": "Flat 19", "bg": "#445", "hill_cx": 0, "hill_cy": -30, "hill_r": -1},
{"name": "High Hill 20", "bg": "#322", "hill_cx": -15, "hill_cy": 15, "hill_r": 110},
{"name": "Double Hill Left 21", "bg": "#253", "hill_cx": -130, "hill_cy": -35, "hill_r": 105},
{"name": "Double Hill Right 22", "bg": "#253", "hill_cx": 130, "hill_cy": -35, "hill_r": 105},
{"name": "Wide Hill 23", "bg": "#554", "hill_cx": 0, "hill_cy": -85, "hill_r": 250},
{"name": "Low Flat 24", "bg": "#447", "hill_cx": 0, "hill_cy": -90, "hill_r": -1},
{"name": "Dark Arena 25", "bg": "#112", "hill_cx": 0, "hill_cy": -45, "hill_r": 140},
{"name": "Bright Arena 26", "bg": "#888", "hill_cx": 0, "hill_cy": -40, "hill_r": 140},
{"name": "Left Slope 27", "bg": "#364", "hill_cx": -240, "hill_cy": -50, "hill_r": 190},
{"name": "Right Slope 28", "bg": "#364", "hill_cx": 240, "hill_cy": -50, "hill_r": 190},
{"name": "Tiny Hill 29", "bg": "#115", "hill_cx": 10, "hill_cy": -15, "hill_r": 70},
{"name": "Big Hill 30", "bg": "#335", "hill_cx": 5, "hill_cy": -65, "hill_r": 210},
{"name": "Left Hill 31", "bg": "#225", "hill_cx": -170, "hill_cy": -45, "hill_r": 135},
{"name": "Right Hill 32", "bg": "#233", "hill_cx": 170, "hill_cy": -40, "hill_r": 145},
{"name": "Flat 33", "bg": "#336", "hill_cx": 0, "hill_cy": -35, "hill_r": -1},
{"name": "High Hill 34", "bg": "#313", "hill_cx": -5, "hill_cy": 25, "hill_r": 115},
{"name": "Double Hill Left 35", "bg": "#243", "hill_cx": -125, "hill_cy": -30, "hill_r": 95},
{"name": "Double Hill Right 36", "bg": "#243", "hill_cx": 125, "hill_cy": -30, "hill_r": 95},
{"name": "Wide Hill 37", "bg": "#555", "hill_cx": 0, "hill_cy": -75, "hill_r": 240},
{"name": "Low Flat 38", "bg": "#448", "hill_cx": 0, "hill_cy": -95, "hill_r": -1},
{"name": "Dark Arena 39", "bg": "#113", "hill_cx": 0, "hill_cy": -35, "hill_r": 140},
{"name": "Bright Arena 40", "bg": "#999", "hill_cx": 0, "hill_cy": -45, "hill_r": 140},
{"name": "Left Slope 41", "bg": "#365", "hill_cx": -230, "hill_cy": -45, "hill_r": 195},
{"name": "Right Slope 42", "bg": "#365", "hill_cx": 230, "hill_cy": -45, "hill_r": 195},
{"name": "Tiny Hill 43", "bg": "#116", "hill_cx": -10, "hill_cy": -18, "hill_r": 85},
{"name": "Big Hill 44", "bg": "#336", "hill_cx": 15, "hill_cy": -55, "hill_r": 205},
{"name": "Left Hill 45", "bg": "#226", "hill_cx": -175, "hill_cy": -42, "hill_r": 140},
{"name": "Right Hill 46", "bg": "#234", "hill_cx": 175, "hill_cy": -38, "hill_r": 150},
{"name": "Flat 47", "bg": "#337", "hill_cx": 0, "hill_cy": -38, "hill_r": -1},
{"name": "High Hill 48", "bg": "#314", "hill_cx": 10, "hill_cy": 18, "hill_r": 120},
{"name": "Double Hill Left 49", "bg": "#244", "hill_cx": -135, "hill_cy": -42, "hill_r": 100},
{"name": "Double Hill Right 50", "bg": "#244", "hill_cx": 135, "hill_cy": -42, "hill_r": 100},
# ... repeat same pattern, slightly changing values, until 500
]



current_level = None

def load_level(level):
    global HILL_CENTER_X, HILL_CENTER_Y, HILL_RADIUS, current_level
    current_level = level

    # Set background
    screen.bgcolor(level["bg"])

    # Set hill physics parameters
    HILL_CENTER_X = level["hill_cx"]
    HILL_CENTER_Y = level["hill_cy"]
    HILL_RADIUS   = level["hill_r"]

    # Redraw ground and hill
    draw_ground()
    draw_hill_visual(HILL_CENTER_X, HILL_CENTER_Y, HILL_RADIUS)

def load_random_level():
    level = random.choice(levels)
    load_level(level)

# --- Scores ---
scores = {"p1": 0, "p2": 0}
draw_hud(scores["p1"], scores["p2"])

# --- Controls binding ---
screen.listen()

# Player 1 WASD
def p1_left_down(): p1.controls["left"] = True
def p1_left_up(): p1.controls["left"] = False
def p1_right_down(): p1.controls["right"] = True
def p1_right_up(): p1.controls["right"] = False
def p1_jump_down():
    if p1.on_ground:
        p1.vy = JUMP_VELOCITY
        p1.on_ground = False
        p1.hold_jump_timer = HOLD_JUMP_TIME
def p1_jump_up():
    p1.controls["jump"] = False
    p1.hold_jump_timer = 0.0

screen.onkeypress(p1_left_down, "a")
screen.onkeyrelease(p1_left_up, "a")
screen.onkeypress(p1_right_down, "d")
screen.onkeyrelease(p1_right_up, "d")
screen.onkeypress(lambda: setattr(p1, "controls", {**p1.controls, "jump": True}) or p1_jump_down(), "w")
screen.onkeyrelease(p1_jump_up, "w")

# Player 2 Arrows
def p2_left_down(): p2.controls["left"] = True
def p2_left_up(): p2.controls["left"] = False
def p2_right_down(): p2.controls["right"] = True
def p2_right_up(): p2.controls["right"] = False
def p2_jump_down():
    if p2.on_ground:
        p2.vy = JUMP_VELOCITY
        p2.on_ground = False
        p2.hold_jump_timer = HOLD_JUMP_TIME
def p2_jump_up():
    p2.controls["jump"] = False
    p2.hold_jump_timer = 0.0

screen.onkeypress(p2_left_down, "Left")
screen.onkeyrelease(p2_left_up, "Left")
screen.onkeypress(p2_right_down, "Right")
screen.onkeyrelease(p2_right_up, "Right")
screen.onkeypress(lambda: setattr(p2, "controls", {**p2.controls, "jump": True}) or p2_jump_down(), "Up")
screen.onkeyrelease(p2_jump_up, "Up")

# --- Collision and physics helpers ---
def apply_physics(player, dt):
    # Horizontal acceleration from input
    ax = 0.0
    if player.controls["left"]:
        ax -= MOVE_ACCEL
    if player.controls["right"]:
        ax += MOVE_ACCEL

    # integrate vx with acceleration and clamp
    player.vx += ax * dt
    if player.vx > MAX_RUN_SPEED:
        player.vx = MAX_RUN_SPEED
    if player.vx < -MAX_RUN_SPEED:
        player.vx = -MAX_RUN_SPEED

    # apply friction when no input
    if not player.controls["left"] and not player.controls["right"]:
        player.vx *= FRICTION

    # vertical physics
    if player.hold_jump_timer > 0 and player.controls["jump"]:
        player.vy += HOLD_JUMP_BOOST * dt
        player.hold_jump_timer -= dt

    # gravity
    player.vy += GRAVITY * dt

    # integrate position
    new_x = player.xcor() + player.vx * dt
    new_y = player.ycor() + player.vy * dt

    # world bounds
    if new_x < LEFT_BOUND:
        new_x = LEFT_BOUND
        player.vx = 0
    if new_x > RIGHT_BOUND:
        new_x = RIGHT_BOUND
        player.vx = 0

    # hill collision
    hill_y = hill_surface_y(new_x)
    if hill_y > -500:  # on hill horizontally
        if new_y - PLAYER_HEIGHT/2 < hill_y:
            new_y = hill_y + PLAYER_HEIGHT/2
            player.vy = 0
            player.on_ground = True
        else:
            player.on_ground = False
    else:
        # ground collision
        if new_y - PLAYER_HEIGHT/2 < GROUND_Y:
            new_y = GROUND_Y + PLAYER_HEIGHT/2
            player.vy = 0
            player.on_ground = True
        else:
            player.on_ground = False

    player.goto(new_x, new_y)

def check_head_stomp(attacker, defender):
    ax1, ay1 = attacker.xcor(), attacker.ycor()
    ax2, ay2 = defender.xcor(), defender.ycor()
    overlap_x = abs(ax1 - ax2) < (PLAYER_WIDTH * 0.9)
    attacker_bottom = ay1 - PLAYER_HEIGHT/2
    defender_top = ay2 + PLAYER_HEIGHT/2
    if overlap_x and attacker.vy < -80 and attacker_bottom <= defender_top + 6 and attacker_bottom >= defender_top - 20:
        return True
    return False

def respawn_round(winner):
    if winner == "p1":
        scores["p1"] += 1
    else:
        scores["p2"] += 1

    draw_hud(scores["p1"], scores["p2"])

    msg = Turtle(visible=False)
    msg.color("white")
    msg.penup()
    msg.goto(0, 40)
    msg.write(f"{'Blue' if winner=='p1' else 'Red'} stomped!", align="center", font=("Arial", 24, "bold"))
    screen.update()
    time.sleep(0.8)
    msg.clear()
    msg.hideturtle()

    # Load a new random level each round
    load_random_level()

    # reset players
    p1.reset()
    p2.reset()

# --- Main game loop using timer for responsiveness ---
def game_step():
    apply_physics(p1, DT)
    apply_physics(p2, DT)

    if check_head_stomp(p1, p2):
        respawn_round("p1")
    elif check_head_stomp(p2, p1):
        respawn_round("p2")

    screen.update()
    screen.ontimer(game_step, int(DT * 1000))

# --- Start game ---
load_random_level()
game_step()
screen.mainloop()
