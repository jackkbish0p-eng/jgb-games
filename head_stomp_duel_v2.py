from turtle import Screen, Turtle
import time
import math
import random

# ==========================================
# SCREEN SETUP
# ==========================================

screen = Screen()
screen.setup(900, 600)
screen.title("Head Stomp Duel - PRO")
screen.bgcolor("#300")
screen.tracer(0)

# ==========================================
# CONSTANTS (UNCHANGED FEEL)
# ==========================================

FPS = 60
DT = 1 / FPS

GRAVITY = -1500.0
FRICTION = 0.40

GROUND_Y = 0
LEFT_BOUND = -420
RIGHT_BOUND = 420

PLAYER_WIDTH = 30
PLAYER_HEIGHT = 30

MOVE_ACCEL = 1200.0
MAX_RUN_SPEED = 220.0
JUMP_VELOCITY = 420.0
HOLD_JUMP_BOOST = 180.0
HOLD_JUMP_TIME = 0.12

WIN_SCORE = 5

# ==========================================
# HILL VARIABLES
# ==========================================

HILL_CENTER_X = 0
HILL_CENTER_Y = -40
HILL_RADIUS = 140

# ==========================================
# PARTICLES
# ==========================================

class Particle:
    def __init__(self, x, y, color):
        self.t = Turtle(visible=False)
        self.t.penup()
        self.t.shape("circle")
        self.t.shapesize(0.3)
        self.t.color(color)
        self.t.goto(x, y)
        self.t.showturtle()

        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(150, 400)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(0.3, 0.6)

    def update(self):
        self.life -= DT
        self.vy += GRAVITY * DT * 0.3
        self.t.goto(
            self.t.xcor() + self.vx * DT,
            self.t.ycor() + self.vy * DT
        )
        if self.life <= 0:
            self.t.hideturtle()
            return False
        return True

particles = []

def spawn_explosion(x, y, color):
    for _ in range(25):
        particles.append(Particle(x, y, color))

# ==========================================
# HILL LOGIC (UNCHANGED)
# ==========================================

def hill_surface_y(x):
    if HILL_RADIUS <= 0:
        return -9999
    dx = x - HILL_CENTER_X
    if abs(dx) > HILL_RADIUS:
        return -9999
    return HILL_CENTER_Y + math.sqrt(max(0, HILL_RADIUS**2 - dx**2))

# ==========================================
# PLAYER CLASS (UNCHANGED MOVEMENT)
# ==========================================

class Player(Turtle):
    def __init__(self, color, start_x):
        super().__init__(visible=False)
        self.shape("square")
        self.shapesize(stretch_wid=PLAYER_HEIGHT/20, stretch_len=PLAYER_WIDTH/20)
        self.color(color)
        self.penup()
        self.spawn_x = start_x
        self.reset()
        self.showturtle()

    def reset(self):
        self.goto(self.spawn_x, GROUND_Y)
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.hold_jump_timer = 0.0
        self.controls = {"left": False, "right": False, "jump": False}

# ==========================================
# CREATE PLAYERS
# ==========================================

p1 = Player("dodgerblue", -220)
p2 = Player("tomato", 220)

# ==========================================
# HUD
# ==========================================

hud = Turtle(visible=False)
hud.penup()
hud.color("white")
hud.goto(0, 260)

scores = {"p1": 0, "p2": 0}

def draw_hud():
    hud.clear()
    hud.write(
        f"Blue: {scores['p1']}      Red: {scores['p2']}      First to {WIN_SCORE}",
        align="center",
        font=("Arial", 16, "bold")
    )

# ==========================================
# LEVEL SYSTEM
# ==========================================

levels = [
    {"bg": "#113", "cx": 0, "cy": -20, "r": 80},
    {"bg": "#332", "cx": 0, "cy": -60, "r": 200},
    {"bg": "#223", "cx": -180, "cy": -40, "r": 140},
    {"bg": "#232", "cx": 180, "cy": -40, "r": 140},
    {"bg": "#334", "cx": 0, "cy": -40, "r": -1},
]

ground = Turtle(visible=False)
hill_draw = Turtle(visible=False)

def draw_ground():
    ground.penup()
    ground.goto(-450, GROUND_Y - 2)
    ground.pendown()
    ground.begin_fill()
    ground.forward(900)
    ground.right(90)
    ground.forward(10)
    ground.right(90)
    ground.forward(900)
    ground.end_fill()
    ground.penup()

def draw_hill():
    hill_draw.clear()
    if HILL_RADIUS <= 0:
        return
    hill_draw.penup()
    hill_draw.goto(HILL_CENTER_X - HILL_RADIUS, HILL_CENTER_Y)
    hill_draw.pendown()
    hill_draw.begin_fill()
    steps = 120
    for i in range(steps + 1):
        angle = math.pi * i / steps
        x = HILL_CENTER_X - HILL_RADIUS * math.cos(angle)
        y = HILL_CENTER_Y + HILL_RADIUS * math.sin(angle)
        hill_draw.goto(x, y)
    hill_draw.goto(HILL_CENTER_X + HILL_RADIUS, HILL_CENTER_Y - 200)
    hill_draw.goto(HILL_CENTER_X - HILL_RADIUS, HILL_CENTER_Y - 200)
    hill_draw.end_fill()
    hill_draw.penup()

def load_random_level():
    global HILL_CENTER_X, HILL_CENTER_Y, HILL_RADIUS
    lvl = random.choice(levels)
    screen.bgcolor(lvl["bg"])
    HILL_CENTER_X = lvl["cx"]
    HILL_CENTER_Y = lvl["cy"]
    HILL_RADIUS = lvl["r"]
    draw_ground()
    draw_hill()

# ==========================================
# PHYSICS (YOUR ORIGINAL)
# ==========================================

def apply_physics(player):
    ax = 0.0
    if player.controls["left"]:
        ax -= MOVE_ACCEL
    if player.controls["right"]:
        ax += MOVE_ACCEL

    player.vx += ax * DT

    if player.vx > MAX_RUN_SPEED:
        player.vx = MAX_RUN_SPEED
    if player.vx < -MAX_RUN_SPEED:
        player.vx = -MAX_RUN_SPEED

    if not player.controls["left"] and not player.controls["right"]:
        player.vx *= FRICTION

    if player.hold_jump_timer > 0 and player.controls["jump"]:
        player.vy += HOLD_JUMP_BOOST * DT
        player.hold_jump_timer -= DT

    player.vy += GRAVITY * DT

    new_x = player.xcor() + player.vx * DT
    new_y = player.ycor() + player.vy * DT

    if new_x < LEFT_BOUND:
        new_x = LEFT_BOUND
        player.vx = 0
    if new_x > RIGHT_BOUND:
        new_x = RIGHT_BOUND
        player.vx = 0

    hill_y = hill_surface_y(new_x)

    if hill_y > -500:
        if new_y - PLAYER_HEIGHT/2 < hill_y:
            new_y = hill_y + PLAYER_HEIGHT/2
            player.vy = 0
            player.on_ground = True
        else:
            player.on_ground = False
    else:
        if new_y - PLAYER_HEIGHT/2 < GROUND_Y:
            new_y = GROUND_Y + PLAYER_HEIGHT/2
            player.vy = 0
            player.on_ground = True
        else:
            player.on_ground = False

    player.goto(new_x, new_y)

# ==========================================
# STOMP LOGIC
# ==========================================

def check_stomp(a, b):
    overlap_x = abs(a.xcor() - b.xcor()) < PLAYER_WIDTH
    attacker_bottom = a.ycor() - PLAYER_HEIGHT/2
    defender_top = b.ycor() + PLAYER_HEIGHT/2
    return overlap_x and a.vy < -80 and defender_top - 20 <= attacker_bottom <= defender_top + 6

# ==========================================
# ROUND SYSTEM
# ==========================================

def win_round(winner):
    scores[winner] += 1
    draw_hud()

    if scores[winner] >= WIN_SCORE:
        end_game(winner)
        return

    load_random_level()
    p1.reset()
    p2.reset()

def end_game(winner):
    msg = Turtle(visible=False)
    msg.color("white")
    msg.penup()
    msg.goto(0, 50)
    msg.write(f"{'Blue' if winner=='p1' else 'Red'} WINS!", align="center", font=("Arial", 30, "bold"))
    screen.update()
    time.sleep(2)
    scores["p1"] = 0
    scores["p2"] = 0
    msg.clear()
    load_random_level()
    p1.reset()
    p2.reset()
    draw_hud()

# ==========================================
# CONTROLS (WORKING)
# ==========================================

screen.listen()

screen.onkeypress(lambda: p1.controls.update({"left": True}), "a")
screen.onkeyrelease(lambda: p1.controls.update({"left": False}), "a")
screen.onkeypress(lambda: p1.controls.update({"right": True}), "d")
screen.onkeyrelease(lambda: p1.controls.update({"right": False}), "d")

def p1_jump():
    if p1.on_ground:
        p1.vy = JUMP_VELOCITY
        p1.hold_jump_timer = HOLD_JUMP_TIME
        p1.controls["jump"] = True

screen.onkeypress(p1_jump, "w")
screen.onkeyrelease(lambda: p1.controls.update({"jump": False}), "w")

# Player 2
screen.onkeypress(lambda: p2.controls.update({"left": True}), "Left")
screen.onkeyrelease(lambda: p2.controls.update({"left": False}), "Left")
screen.onkeypress(lambda: p2.controls.update({"right": True}), "Right")
screen.onkeyrelease(lambda: p2.controls.update({"right": False}), "Right")

def p2_jump():
    if p2.on_ground:
        p2.vy = JUMP_VELOCITY
        p2.hold_jump_timer = HOLD_JUMP_TIME
        p2.controls["jump"] = True

screen.onkeypress(p2_jump, "Up")
screen.onkeyrelease(lambda: p2.controls.update({"jump": False}), "Up")

# ==========================================
# MAIN LOOP
# ==========================================

def game_loop():
    apply_physics(p1)
    apply_physics(p2)

    if check_stomp(p1, p2):
        spawn_explosion(p2.xcor(), p2.ycor(), "tomato")
        win_round("p1")

    elif check_stomp(p2, p1):
        spawn_explosion(p1.xcor(), p1.ycor(), "dodgerblue")
        win_round("p2")

    for particle in particles[:]:
        if not particle.update():
            particles.remove(particle)

    screen.update()
    screen.ontimer(game_loop, int(DT * 1000))

# ==========================================
# START
# ==========================================

load_random_level()
draw_hud()
game_loop()
screen.mainloop()
