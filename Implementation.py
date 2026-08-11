import cv2
import pygame
import random
import math
import array

from HandRecognitionModule import HandRecognition


# ============================================================
# CONFIG
# ============================================================

WIDTH = 900
HEIGHT = 700
FPS = 60

GROUND_HEIGHT = 80

BIRD_X = 220
BIRD_RADIUS = 18

GRAVITY = 1250
FLAP_VELOCITY = -450

PIPE_WIDTH = 90
PIPE_GAP = 190
PIPE_SPEED = 270
PIPE_DISTANCE = 330

HAND_THRESHOLD = 0.45


# ============================================================
# COLORS
# ============================================================

SKY_TOP = (90, 190, 255)
SKY_BOTTOM = (210, 240, 255)

WHITE = (255, 255, 255)
BLACK = (20, 25, 35)

PIPE_GREEN = (72, 190, 90)
PIPE_DARK = (45, 140, 65)

YELLOW = (255, 215, 70)
ORANGE = (255, 155, 50)

RED = (240, 70, 70)

GROUND = (105, 210, 95)
GROUND_DARK = (75, 165, 70)


# ============================================================
# MUSIC
# ============================================================

def make_tone(frequency, duration, volume=0.2):
    """
    Generate a simple chiptune-style tone.
    No external audio files required.
    """

    sample_rate = 44100
    samples = int(sample_rate * duration)

    buf = array.array("h")

    for i in range(samples):
        t = i / sample_rate

        # Square wave
        wave = 1 if math.sin(2 * math.pi * frequency * t) >= 0 else -1

        # Small fade in/out
        fade = min(
            1,
            i / (sample_rate * 0.01),
            (samples - i) / (sample_rate * 0.03)
        )

        value = int(32767 * volume * wave * fade)

        buf.append(value)

    return pygame.mixer.Sound(buffer=buf)


def create_music():

    # Simple upbeat melody
    notes = [
        523, 659, 784, 659,
        523, 659, 880, 784,
        659, 523, 440, 523
    ]

    sounds = []

    for note in notes:
        sounds.append(make_tone(note, 0.16, 0.12))

    return sounds


# ============================================================
# PARTICLES
# ============================================================

class Particle:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.vx = random.uniform(-80, 20)
        self.vy = random.uniform(-80, 80)

        self.life = random.uniform(0.3, 0.7)
        self.max_life = self.life

        self.size = random.randint(3, 7)

    def update(self, dt):

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.vy += 180 * dt

        self.life -= dt

    def draw(self, screen):

        if self.life <= 0:
            return

        alpha = int(255 * (self.life / self.max_life))

        surface = pygame.Surface(
            (self.size * 2, self.size * 2),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            surface,
            (255, 220, 80, alpha),
            (self.size, self.size),
            self.size
        )

        screen.blit(
            surface,
            (int(self.x), int(self.y))
        )


# ============================================================
# CLOUDS
# ============================================================

class Cloud:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(60, 280)

        self.speed = random.uniform(10, 25)

        self.size = random.randint(30, 60)

    def update(self, dt):

        self.x -= self.speed * dt

        if self.x < -150:

            self.x = WIDTH + random.randint(20, 200)

    def draw(self, screen):

        color = (255, 255, 255)

        pygame.draw.circle(
            screen,
            color,
            (int(self.x), int(self.y)),
            self.size
        )

        pygame.draw.circle(
            screen,
            color,
            (
                int(self.x + self.size * 0.8),
                int(self.y - self.size * 0.3)
            ),
            int(self.size * 0.8)
        )

        pygame.draw.circle(
            screen,
            color,
            (
                int(self.x - self.size * 0.8),
                int(self.y - self.size * 0.15)
            ),
            int(self.size * 0.7)
        )


# ============================================================
# PIPE
# ============================================================

class Pipe:

    def __init__(self, x):

        self.x = x

        self.gap_y = random.randint(
            170,
            HEIGHT - GROUND_HEIGHT - 170
        )

        self.passed = False

    def update(self, dt):

        self.x -= PIPE_SPEED * dt

    def draw(self, screen):

        gap_top = self.gap_y - PIPE_GAP // 2
        gap_bottom = self.gap_y + PIPE_GAP // 2

        # Top pipe
        pygame.draw.rect(
            screen,
            PIPE_GREEN,
            (
                int(self.x),
                0,
                PIPE_WIDTH,
                gap_top
            )
        )

        # Top pipe cap
        pygame.draw.rect(
            screen,
            PIPE_DARK,
            (
                int(self.x - 5),
                gap_top - 20,
                PIPE_WIDTH + 10,
                20
            )
        )

        # Bottom pipe
        pygame.draw.rect(
            screen,
            PIPE_GREEN,
            (
                int(self.x),
                gap_bottom,
                PIPE_WIDTH,
                HEIGHT - GROUND_HEIGHT - gap_bottom
            )
        )

        # Bottom cap
        pygame.draw.rect(
            screen,
            PIPE_DARK,
            (
                int(self.x - 5),
                gap_bottom,
                PIPE_WIDTH + 10,
                20
            )
        )

    def collides(self, bird_x, bird_y):

        bird_left = bird_x - BIRD_RADIUS
        bird_right = bird_x + BIRD_RADIUS

        bird_top = bird_y - BIRD_RADIUS
        bird_bottom = bird_y + BIRD_RADIUS

        pipe_left = self.x
        pipe_right = self.x + PIPE_WIDTH

        # Horizontal overlap
        if bird_right > pipe_left and bird_left < pipe_right:

            gap_top = self.gap_y - PIPE_GAP // 2
            gap_bottom = self.gap_y + PIPE_GAP // 2

            if bird_top < gap_top or bird_bottom > gap_bottom:
                return True

        return False


# ============================================================
# BIRD
# ============================================================

class Bird:

    def __init__(self):

        self.x = BIRD_X
        self.y = HEIGHT // 2

        self.velocity = 0

        self.rotation = 0

        self.wing_timer = 0

    def flap(self):

        self.velocity = FLAP_VELOCITY

    def update(self, dt):

        self.velocity += GRAVITY * dt

        self.y += self.velocity * dt

        self.rotation = max(
            -25,
            min(90, self.velocity * 0.07)
        )

        self.wing_timer += dt

    def draw(self, screen):

        # Wing animation
        wing_offset = math.sin(self.wing_timer * 18) * 4

        # Body
        pygame.draw.circle(
            screen,
            YELLOW,
            (int(self.x), int(self.y)),
            BIRD_RADIUS
        )

        # Wing
        pygame.draw.ellipse(
            screen,
            ORANGE,
            (
                int(self.x - 16),
                int(self.y + wing_offset),
                20,
                12
            )
        )

        # Eye
        pygame.draw.circle(
            screen,
            WHITE,
            (
                int(self.x + 7),
                int(self.y - 7)
            ),
            6
        )

        pygame.draw.circle(
            screen,
            BLACK,
            (
                int(self.x + 9),
                int(self.y - 7)
            ),
            3
        )

        # Beak
        pygame.draw.polygon(
            screen,
            ORANGE,
            [
                (self.x + 15, self.y),
                (self.x + 30, self.y + 6),
                (self.x + 15, self.y + 10)
            ]
        )


# ============================================================
# GAME
# ============================================================

class FlappyGame:

    def __init__(self):

        pygame.init()

        pygame.mixer.init(
            frequency=44100,
            size=-16,
            channels=1
        )

        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT)
        )

        pygame.display.set_caption(
            "Hand-Controlled Flappy Bird"
        )

        self.clock = pygame.time.Clock()

        self.font_big = pygame.font.Font(
            None,
            64
        )

        self.font_medium = pygame.font.Font(
            None,
            38
        )

        self.font_small = pygame.font.Font(
            None,
            26
        )

        self.bird = Bird()

        self.pipes = []

        self.clouds = [
            Cloud()
            for _ in range(6)
        ]

        self.particles = []

        self.score = 0

        self.best_score = 0

        self.state = "MENU"

        self.spawn_timer = 0

        self.music = create_music()

        self.music_index = 0

        self.music_timer = 0

        # Sounds
        self.flap_sound = make_tone(
            700,
            0.08,
            0.25
        )

        self.score_sound = make_tone(
            1000,
            0.1,
            0.2
        )

        self.gameover_sound = make_tone(
            150,
            0.35,
            0.25
        )

    # --------------------------------------------------------

    def reset(self):

        self.bird = Bird()

        self.pipes = []

        self.particles = []

        self.score = 0

        self.spawn_timer = 0

        self.add_pipe(WIDTH + 150)

        self.state = "PLAYING"

    # --------------------------------------------------------

    def add_pipe(self, x):

        self.pipes.append(
            Pipe(x)
        )

    # --------------------------------------------------------

    def flap(self):

        if self.state == "MENU":

            self.reset()

        elif self.state == "GAMEOVER":

            self.reset()

        elif self.state == "PLAYING":

            self.bird.flap()

            self.flap_sound.play()

            # Particles
            for _ in range(8):

                self.particles.append(
                    Particle(
                        self.bird.x - 15,
                        self.bird.y
                    )
                )

    # --------------------------------------------------------

    def update(self, dt):

        for cloud in self.clouds:
            cloud.update(dt)

        for particle in self.particles:
            particle.update(dt)

        self.particles = [
            p for p in self.particles
            if p.life > 0
        ]

        # Music
        self.music_timer += dt

        if self.music_timer > 0.16:

            self.music_timer = 0

            self.music[
                self.music_index
            ].play()

            self.music_index = (
                self.music_index + 1
            ) % len(self.music)

        if self.state != "PLAYING":
            return

        self.bird.update(dt)

        # Pipes
        for pipe in self.pipes:

            pipe.update(dt)

            if (
                not pipe.passed
                and pipe.x + PIPE_WIDTH < self.bird.x
            ):

                pipe.passed = True

                self.score += 1

                self.score_sound.play()

                if self.score > self.best_score:
                    self.best_score = self.score

        self.pipes = [
            pipe
            for pipe in self.pipes
            if pipe.x > -PIPE_WIDTH - 20
        ]

        # Spawn new pipe
        self.spawn_timer += dt

        if self.spawn_timer > PIPE_DISTANCE / PIPE_SPEED:

            self.spawn_timer = 0

            self.add_pipe(
                WIDTH + 50
            )

        # Collision
        if self.bird.y - BIRD_RADIUS < 0:

            self.game_over()

        if (
            self.bird.y + BIRD_RADIUS
            > HEIGHT - GROUND_HEIGHT
        ):

            self.game_over()

        for pipe in self.pipes:

            if pipe.collides(
                self.bird.x,
                self.bird.y
            ):

                self.game_over()

    # --------------------------------------------------------

    def game_over(self):

        if self.state == "GAMEOVER":
            return

        self.state = "GAMEOVER"

        self.gameover_sound.play()

        if self.score > self.best_score:
            self.best_score = self.score

    # --------------------------------------------------------

    def draw_background(self):

        # Gradient sky
        for y in range(HEIGHT):

            ratio = y / HEIGHT

            r = int(
                SKY_TOP[0] * (1 - ratio)
                + SKY_BOTTOM[0] * ratio
            )

            g = int(
                SKY_TOP[1] * (1 - ratio)
                + SKY_BOTTOM[1] * ratio
            )

            b = int(
                SKY_TOP[2] * (1 - ratio)
                + SKY_BOTTOM[2] * ratio
            )

            pygame.draw.line(
                self.screen,
                (r, g, b),
                (0, y),
                (WIDTH, y)
            )

        # Clouds
        for cloud in self.clouds:
            cloud.draw(self.screen)

    # --------------------------------------------------------

    def draw_ground(self):

        pygame.draw.rect(
            self.screen,
            GROUND,
            (
                0,
                HEIGHT - GROUND_HEIGHT,
                WIDTH,
                GROUND_HEIGHT
            )
        )

        pygame.draw.rect(
            self.screen,
            GROUND_DARK,
            (
                0,
                HEIGHT - GROUND_HEIGHT,
                WIDTH,
                12
            )
        )

    # --------------------------------------------------------

    def draw_text_center(
        self,
        text,
        font,
        y,
        color=WHITE
    ):

        surface = font.render(
            text,
            True,
            color
        )

        rect = surface.get_rect(
            center=(WIDTH // 2, y)
        )

        self.screen.blit(
            surface,
            rect
        )

    # --------------------------------------------------------

    def draw_menu(self):

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill(
            (0, 0, 0, 70)
        )

        self.screen.blit(
            overlay,
            (0, 0)
        )

        self.draw_text_center(
            "FLAPPY BIRD",
            self.font_big,
            180
        )

        self.draw_text_center(
            "HAND CONTROLLED",
            self.font_medium,
            250,
            YELLOW
        )

        self.draw_text_center(
            "Raise your index finger to FLAP",
            self.font_small,
            350
        )

        self.draw_text_center(
            "Press SPACE or raise your hand",
            self.font_small,
            390
        )

        self.draw_text_center(
            "Press Q to quit",
            self.font_small,
            440
        )

        self.draw_text_center(
            "PRESS SPACE TO START",
            self.font_medium,
            540,
            ORANGE
        )

    # --------------------------------------------------------

    def draw_gameover(self):

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill(
            (0, 0, 0, 120)
        )

        self.screen.blit(
            overlay,
            (0, 0)
        )

        self.draw_text_center(
            "GAME OVER",
            self.font_big,
            220,
            RED
        )

        self.draw_text_center(
            f"Score: {self.score}",
            self.font_medium,
            310
        )

        self.draw_text_center(
            f"Best: {self.best_score}",
            self.font_medium,
            360,
            YELLOW
        )

        self.draw_text_center(
            "SPACE / RAISE HAND TO RESTART",
            self.font_small,
            470
        )

    # --------------------------------------------------------

    def draw(self):

        self.draw_background()

        # Pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)

        # Particles
        for particle in self.particles:
            particle.draw(self.screen)

        # Bird
        self.bird.draw(self.screen)

        # Ground
        self.draw_ground()

        # Score
        if self.state == "PLAYING":

            score_surface = self.font_medium.render(
                str(self.score),
                True,
                WHITE
            )

            score_rect = score_surface.get_rect(
                center=(WIDTH // 2, 60)
            )

            self.screen.blit(
                score_surface,
                score_rect
            )

        if self.state == "MENU":
            self.draw_menu()

        elif self.state == "GAMEOVER":
            self.draw_gameover()

        pygame.display.flip()

    # --------------------------------------------------------

    def run(self, hand_recognition):

        running = True

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():

            print("ERROR: Could not open webcam.")

            pygame.quit()

            return

        # Reduce camera resolution
        cap.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            640
        )

        cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            480
        )

        hand_check_timer = 0

        hand_position = None

        while running:

            dt = self.clock.tick(FPS) / 1000.0

            # Prevent huge dt if window freezes
            dt = min(dt, 0.04)

            # --------------------------------------------
            # EVENTS
            # --------------------------------------------

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_q:

                        running = False

                    elif event.key == pygame.K_SPACE:

                        self.flap()

            # --------------------------------------------
            # HAND DETECTION
            # --------------------------------------------

            hand_check_timer += dt

            # Check webcam roughly 30 times/sec
            # while game remains at 60 FPS

            if hand_check_timer >= 1 / 30:

                hand_check_timer = 0

                ret, frame = cap.read()

                if ret:

                    frame = cv2.flip(
                        frame,
                        1
                    )

                    hand_position = (
                        hand_recognition.detect_hand(
                            frame
                        )
                    )

                    # Hand above threshold = flap
                    if (
                        hand_position is not None
                        and hand_position < HAND_THRESHOLD
                    ):

                        # Only trigger if bird isn't
                        # already rapidly moving upward
                        if self.bird.velocity > -180:

                            self.flap()

            # --------------------------------------------
            # UPDATE
            # --------------------------------------------

            self.update(dt)

            # --------------------------------------------
            # DRAW
            # --------------------------------------------

            self.draw()

        cap.release()

        pygame.quit()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    hand_recognition = HandRecognition()

    game = FlappyGame()

    game.run(
        hand_recognition
    )