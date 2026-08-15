import cv2
import pygame
import random
import math
import array

from HandRecognitionModule import HandRecognition


# ============================================================
# CONFIGURATION
# ============================================================

WIDTH = 900
HEIGHT = 700
FPS = 60

GROUND_HEIGHT = 80

BIRD_X = 220
BIRD_RADIUS = 18

# Bird physics
GRAVITY = 1250
FLAP_VELOCITY = -300

# Pipes
PIPE_WIDTH = 90
PIPE_GAP = 230
PIPE_SPEED = 270
PIPE_DISTANCE = 400

# Hand control
HAND_THRESHOLD = 0.60

# Camera preview
CAMERA_WIDTH = 220
CAMERA_HEIGHT = 165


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
# SOUND GENERATION
# ============================================================

def make_tone(
    frequency,
    duration,
    volume=0.12,
    wave_type="sine"
):
    """
    Generate a procedural sound.

    wave_type:
        sine
        triangle
        square
    """

    sample_rate = 44100
    samples = int(sample_rate * duration)

    buf = array.array("h")

    for i in range(samples):

        t = i / sample_rate

        # ----------------------------------------------------
        # Waveform
        # ----------------------------------------------------

        if wave_type == "sine":

            wave = math.sin(
                2 * math.pi * frequency * t
            )

        elif wave_type == "triangle":

            wave = (
                2
                * abs(
                    2 * (
                        (frequency * t) % 1
                    ) - 1
                )
                - 1
            )

        elif wave_type == "square":

            wave = (
                1
                if math.sin(
                    2 * math.pi * frequency * t
                ) >= 0
                else -1
            )

        else:

            wave = math.sin(
                2 * math.pi * frequency * t
            )

        # ----------------------------------------------------
        # Fade in / fade out
        # ----------------------------------------------------

        fade_in = min(
            1,
            i / (sample_rate * 0.015)
        )

        fade_out = min(
            1,
            (samples - i) / (sample_rate * 0.04)
        )

        fade = fade_in * fade_out

        value = int(
            32767
            * volume
            * wave
            * fade
        )

        buf.append(value)

    return pygame.mixer.Sound(
        buffer=buf
    )


def create_music():
    """
    Sweet, cheerful procedural melody.
    """

    melody = [

        # Phrase 1
        (523, 0.16),      # C5
        (659, 0.16),      # E5
        (784, 0.20),      # G5
        (659, 0.16),      # E5

        # Phrase 2
        (587, 0.16),      # D5
        (698, 0.16),      # F5
        (880, 0.20),      # A5
        (698, 0.16),      # F5

        # Phrase 3
        (523, 0.16),      # C5
        (659, 0.16),      # E5
        (784, 0.16),      # G5
        (1047, 0.25),     # C6

        # Phrase 4
        (880, 0.16),      # A5
        (784, 0.16),      # G5
        (659, 0.16),      # E5
        (523, 0.30),      # C5
    ]

    sounds = []

    for frequency, duration in melody:

        sounds.append(
            make_tone(
                frequency,
                duration,
                volume=0.10,
                wave_type="triangle"
            )
        )

    return sounds


# ============================================================
# PARTICLE
# ============================================================

class Particle:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.vx = random.uniform(
            -80,
            20
        )

        self.vy = random.uniform(
            -80,
            80
        )

        self.life = random.uniform(
            0.3,
            0.7
        )

        self.max_life = self.life

        self.size = random.randint(
            3,
            7
        )

    def update(self, dt):

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.vy += 180 * dt

        self.life -= dt

    def draw(self, screen):

        if self.life <= 0:
            return

        alpha = int(
            255
            * (
                self.life
                / self.max_life
            )
        )

        surface = pygame.Surface(
            (
                self.size * 2,
                self.size * 2
            ),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            surface,
            (
                255,
                220,
                80,
                alpha
            ),
            (
                self.size,
                self.size
            ),
            self.size
        )

        screen.blit(
            surface,
            (
                int(self.x),
                int(self.y)
            )
        )


# ============================================================
# CLOUD
# ============================================================

class Cloud:

    def __init__(self):

        self.x = random.randint(
            0,
            WIDTH
        )

        self.y = random.randint(
            60,
            280
        )

        self.speed = random.uniform(
            10,
            25
        )

        self.size = random.randint(
            30,
            60
        )

    def update(self, dt):

        self.x -= self.speed * dt

        if self.x < -150:

            self.x = (
                WIDTH
                + random.randint(
                    20,
                    200
                )
            )

    def draw(self, screen):

        color = (
            255,
            255,
            255
        )

        pygame.draw.circle(
            screen,
            color,
            (
                int(self.x),
                int(self.y)
            ),
            self.size
        )

        pygame.draw.circle(
            screen,
            color,
            (
                int(
                    self.x
                    + self.size * 0.8
                ),
                int(
                    self.y
                    - self.size * 0.3
                )
            ),
            int(
                self.size * 0.8
            )
        )

        pygame.draw.circle(
            screen,
            color,
            (
                int(
                    self.x
                    - self.size * 0.8
                ),
                int(
                    self.y
                    - self.size * 0.15
                )
            ),
            int(
                self.size * 0.7
            )
        )


# ============================================================
# PIPE
# ============================================================

class Pipe:

    def __init__(self, x):

        self.x = x

        self.gap_y = random.randint(
            170,
            HEIGHT
            - GROUND_HEIGHT
            - 170
        )

        self.passed = False

    def update(self, dt):

        self.x -= PIPE_SPEED * dt

    def draw(self, screen):

        gap_top = (
            self.gap_y
            - PIPE_GAP // 2
        )

        gap_bottom = (
            self.gap_y
            + PIPE_GAP // 2
        )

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

        # Top cap
        pygame.draw.rect(
            screen,
            PIPE_DARK,
            (
                int(self.x - 5),
                int(gap_top - 20),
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
                int(gap_bottom),
                PIPE_WIDTH,
                HEIGHT
                - GROUND_HEIGHT
                - gap_bottom
            )
        )

        # Bottom cap
        pygame.draw.rect(
            screen,
            PIPE_DARK,
            (
                int(self.x - 5),
                int(gap_bottom),
                PIPE_WIDTH + 10,
                20
            )
        )

    def collides(self, bird_x, bird_y):

        bird_left = (
            bird_x
            - BIRD_RADIUS
        )

        bird_right = (
            bird_x
            + BIRD_RADIUS
        )

        bird_top = (
            bird_y
            - BIRD_RADIUS
        )

        bird_bottom = (
            bird_y
            + BIRD_RADIUS
        )

        pipe_left = self.x

        pipe_right = (
            self.x
            + PIPE_WIDTH
        )

        if (
            bird_right > pipe_left
            and bird_left < pipe_right
        ):

            gap_top = (
                self.gap_y
                - PIPE_GAP // 2
            )

            gap_bottom = (
                self.gap_y
                + PIPE_GAP // 2
            )

            if (
                bird_top < gap_top
                or bird_bottom > gap_bottom
            ):

                return True

        return False


# ============================================================
# BIRD
# ============================================================

class Bird:

    def __init__(self):

        self.x = BIRD_X

        self.y = (
            HEIGHT // 2
        )

        self.velocity = 0

        self.rotation = 0

        self.wing_timer = 0

    def flap(self):

        self.velocity = FLAP_VELOCITY

    def update(self, dt):

        self.velocity += (
            GRAVITY * dt
        )

        self.y += (
            self.velocity * dt
        )

        self.rotation = max(
            -25,
            min(
                90,
                self.velocity * 0.07
            )
        )

        self.wing_timer += dt

    def draw(self, screen):

        wing_offset = (
            math.sin(
                self.wing_timer * 18
            )
            * 4
        )

        # Body
        pygame.draw.circle(
            screen,
            YELLOW,
            (
                int(self.x),
                int(self.y)
            ),
            BIRD_RADIUS
        )

        # Wing
        pygame.draw.ellipse(
            screen,
            ORANGE,
            (
                int(self.x - 16),
                int(
                    self.y
                    + wing_offset
                ),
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
                (
                    self.x + 15,
                    self.y
                ),
                (
                    self.x + 30,
                    self.y + 6
                ),
                (
                    self.x + 15,
                    self.y + 10
                )
            ]
        )


# ============================================================
# GAME
# ============================================================

class FlappyGame:

    def __init__(self):

        pygame.init()

        # ----------------------------------------------------
        # Audio
        # ----------------------------------------------------

        pygame.mixer.init(
            frequency=44100,
            size=-16,
            channels=1
        )

        # ----------------------------------------------------
        # Window
        # ----------------------------------------------------

        self.screen = pygame.display.set_mode(
            (
                WIDTH,
                HEIGHT
            )
        )

        pygame.display.set_caption(
            "Hand-Controlled Flappy Bird"
        )

        self.clock = pygame.time.Clock()

        # ----------------------------------------------------
        # Fonts
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # Game objects
        # ----------------------------------------------------

        self.bird = Bird()

        self.pipes = []

        self.clouds = [
            Cloud()
            for _ in range(6)
        ]

        self.particles = []

        # ----------------------------------------------------
        # Camera preview
        # ----------------------------------------------------

        self.camera_preview = None

        # ----------------------------------------------------
        # Score
        # ----------------------------------------------------

        self.score = 0

        self.best_score = 0

        # ----------------------------------------------------
        # Game state
        # ----------------------------------------------------

        self.state = "MENU"

        self.spawn_timer = 0

        # ----------------------------------------------------
        # Music
        # ----------------------------------------------------

        self.music = create_music()

        self.music_index = 0

        self.music_timer = 0

        # ----------------------------------------------------
        # Sound effects
        # ----------------------------------------------------

        self.flap_sound = make_tone(
            880,
            0.07,
            0.16,
            "sine"
        )

        self.score_sound = make_tone(
            1047,
            0.12,
            0.15,
            "sine"
        )

        self.gameover_sound = make_tone(
            220,
            0.30,
            0.15,
            "triangle"
        )

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):

        self.bird = Bird()

        self.pipes = []

        self.particles = []

        self.score = 0

        self.spawn_timer = 0

        self.add_pipe(
            WIDTH + 150
        )

        self.state = "PLAYING"

    # ========================================================
    # ADD PIPE
    # ========================================================

    def add_pipe(self, x):

        self.pipes.append(
            Pipe(x)
        )

    # ========================================================
    # FLAP
    # ========================================================

    def flap(self):

        if self.state == "MENU":

            self.reset()

            return

        if self.state == "GAMEOVER":

            self.reset()

            return

        if self.state == "PLAYING":

            self.bird.flap()

            self.flap_sound.play()

            # Create flap particles
            for _ in range(8):

                self.particles.append(
                    Particle(
                        self.bird.x - 15,
                        self.bird.y
                    )
                )

    # ========================================================
    # UPDATE
    # ========================================================

    def update(self, dt):

        # ----------------------------------------------------
        # Clouds
        # ----------------------------------------------------

        for cloud in self.clouds:

            cloud.update(dt)

        # ----------------------------------------------------
        # Particles
        # ----------------------------------------------------

        for particle in self.particles:

            particle.update(dt)

        self.particles = [
            particle
            for particle in self.particles
            if particle.life > 0
        ]

        # ----------------------------------------------------
        # Music
        # ----------------------------------------------------

        self.music_timer += dt

        if self.music_timer > 0.18:

            self.music_timer = 0

            self.music[
                self.music_index
            ].play()

            self.music_index = (
                self.music_index + 1
            ) % len(self.music)

        # ----------------------------------------------------
        # No physics outside PLAYING
        # ----------------------------------------------------

        if self.state != "PLAYING":

            return

        # ----------------------------------------------------
        # Bird
        # ----------------------------------------------------

        self.bird.update(dt)

        # ----------------------------------------------------
        # Pipes
        # ----------------------------------------------------

        for pipe in self.pipes:

            pipe.update(dt)

            # Score
            if (
                not pipe.passed
                and pipe.x + PIPE_WIDTH
                < self.bird.x
            ):

                pipe.passed = True

                self.score += 1

                self.score_sound.play()

                if self.score > self.best_score:

                    self.best_score = (
                        self.score
                    )

        # Remove old pipes

        self.pipes = [
            pipe
            for pipe in self.pipes
            if pipe.x
            > -PIPE_WIDTH - 20
        ]

        # ----------------------------------------------------
        # Spawn pipes
        # ----------------------------------------------------

        self.spawn_timer += dt

        if (
            self.spawn_timer
            > PIPE_DISTANCE / PIPE_SPEED
        ):

            self.spawn_timer = 0

            self.add_pipe(
                WIDTH + 50
            )

        # ----------------------------------------------------
        # Top collision
        # ----------------------------------------------------

        if (
            self.bird.y
            - BIRD_RADIUS
            < 0
        ):

            self.game_over()

        # ----------------------------------------------------
        # Ground collision
        # ----------------------------------------------------

        if (
            self.bird.y
            + BIRD_RADIUS
            > HEIGHT - GROUND_HEIGHT
        ):

            self.game_over()

        # ----------------------------------------------------
        # Pipe collision
        # ----------------------------------------------------

        for pipe in self.pipes:

            if pipe.collides(
                self.bird.x,
                self.bird.y
            ):

                self.game_over()

    # ========================================================
    # GAME OVER
    # ========================================================

    def game_over(self):

        if self.state == "GAMEOVER":

            return

        self.state = "GAMEOVER"

        self.gameover_sound.play()

        if self.score > self.best_score:

            self.best_score = (
                self.score
            )

    # ========================================================
    # BACKGROUND
    # ========================================================

    def draw_background(self):

        # ----------------------------------------------------
        # Sky gradient
        # ----------------------------------------------------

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
                (
                    r,
                    g,
                    b
                ),
                (
                    0,
                    y
                ),
                (
                    WIDTH,
                    y
                )
            )

        # Clouds

        for cloud in self.clouds:

            cloud.draw(
                self.screen
            )

    # ========================================================
    # GROUND
    # ========================================================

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

    # ========================================================
    # CENTER TEXT
    # ========================================================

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
            center=(
                WIDTH // 2,
                y
            )
        )

        self.screen.blit(
            surface,
            rect
        )

    # ========================================================
    # CAMERA PREVIEW
    # ========================================================

    def draw_camera_preview(self):

        if self.camera_preview is None:

            return

        preview_x = (
            WIDTH
            - CAMERA_WIDTH
            - 20
        )

        preview_y = 20

        # ----------------------------------------------------
        # Panel
        # ----------------------------------------------------

        panel_rect = pygame.Rect(
            preview_x - 6,
            preview_y - 6,
            CAMERA_WIDTH + 12,
            CAMERA_HEIGHT + 38
        )

        pygame.draw.rect(
            self.screen,
            (
                20,
                25,
                35
            ),
            panel_rect,
            border_radius=10
        )

        # ----------------------------------------------------
        # Camera image
        # ----------------------------------------------------

        self.screen.blit(
            self.camera_preview,
            (
                preview_x,
                preview_y
            )
        )

        # ----------------------------------------------------
        # Border
        # ----------------------------------------------------

        pygame.draw.rect(
            self.screen,
            WHITE,
            (
                preview_x,
                preview_y,
                CAMERA_WIDTH,
                CAMERA_HEIGHT
            ),
            2,
            border_radius=5
        )

        # ----------------------------------------------------
        # Label
        # ----------------------------------------------------

        label = self.font_small.render(
            "LIVE HAND TRACKING",
            True,
            WHITE
        )

        label_rect = label.get_rect(
            center=(
                preview_x
                + CAMERA_WIDTH // 2,
                preview_y
                + CAMERA_HEIGHT
                + 17
            )
        )

        self.screen.blit(
            label,
            label_rect
        )

    # ========================================================
    # MENU
    # ========================================================

    def draw_menu(self):

        overlay = pygame.Surface(
            (
                WIDTH,
                HEIGHT
            ),
            pygame.SRCALPHA
        )

        overlay.fill(
            (
                0,
                0,
                0,
                70
            )
        )

        self.screen.blit(
            overlay,
            (
                0,
                0
            )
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

    # ========================================================
    # GAME OVER
    # ========================================================

    def draw_gameover(self):

        overlay = pygame.Surface(
            (
                WIDTH,
                HEIGHT
            ),
            pygame.SRCALPHA
        )

        overlay.fill(
            (
                0,
                0,
                0,
                120
            )
        )

        self.screen.blit(
            overlay,
            (
                0,
                0
            )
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

    # ========================================================
    # DRAW EVERYTHING
    # ========================================================

    def draw(self):

        # Background
        self.draw_background()

        # Pipes
        for pipe in self.pipes:

            pipe.draw(
                self.screen
            )

        # Particles
        for particle in self.particles:

            particle.draw(
                self.screen
            )

        # Bird
        self.bird.draw(
            self.screen
        )

        # Ground
        self.draw_ground()

        # ----------------------------------------------------
        # Score
        # ----------------------------------------------------

        if self.state == "PLAYING":

            score_surface = (
                self.font_medium.render(
                    str(self.score),
                    True,
                    WHITE
                )
            )

            score_rect = (
                score_surface.get_rect(
                    center=(
                        WIDTH // 2,
                        60
                    )
                )
            )

            self.screen.blit(
                score_surface,
                score_rect
            )

        # ----------------------------------------------------
        # Camera preview
        # ----------------------------------------------------

        self.draw_camera_preview()

        # ----------------------------------------------------
        # Menu
        # ----------------------------------------------------

        if self.state == "MENU":

            self.draw_menu()

        # ----------------------------------------------------
        # Game over
        # ----------------------------------------------------

        elif self.state == "GAMEOVER":

            self.draw_gameover()

        pygame.display.flip()

    # ========================================================
    # MAIN LOOP
    # ========================================================

    def run(
        self,
        hand_recognition
    ):

        running = True

        # ----------------------------------------------------
        # Open webcam
        # ----------------------------------------------------

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():

            print(
                "ERROR: Could not open webcam."
            )

            pygame.quit()

            return

        # ----------------------------------------------------
        # Camera resolution
        # ----------------------------------------------------

        cap.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            640
        )

        cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            480
        )

        # ----------------------------------------------------
        # Hand detection timer
        # ----------------------------------------------------

        hand_check_timer = 0

        while running:

            # =================================================
            # DELTA TIME
            # =================================================

            dt = (
                self.clock.tick(FPS)
                / 1000.0
            )

            # Prevent huge physics jumps

            dt = min(
                dt,
                0.04
            )

            # =================================================
            # EVENTS
            # =================================================

            for event in pygame.event.get():

                if event.type == pygame.QUIT:

                    running = False

                elif event.type == pygame.KEYDOWN:

                    # Quit

                    if event.key == pygame.K_q:

                        running = False

                    # Start / flap / restart

                    elif event.key == pygame.K_SPACE:

                        self.flap()

            # =================================================
            # HAND DETECTION
            # =================================================

            hand_check_timer += dt

            # Run MediaPipe around 30 FPS
            # while the game renders at 60 FPS

            if hand_check_timer >= 1 / 30:

                hand_check_timer = 0

                ret, frame = cap.read()

                if ret:

                    # ------------------------------------------------
                    # Mirror webcam
                    # ------------------------------------------------

                    frame = cv2.flip(
                        frame,
                        1
                    )

                    # ------------------------------------------------
                    # MediaPipe hand detection
                    #
                    # This also draws the hand landmarks
                    # onto the frame.
                    # ------------------------------------------------

                    hand_position = (
                        hand_recognition.detect_hand(
                            frame
                        )
                    )

                    # ------------------------------------------------
                    # Create camera preview
                    # ------------------------------------------------

                    preview = cv2.resize(
                        frame,
                        (
                            CAMERA_WIDTH,
                            CAMERA_HEIGHT
                        )
                    )

                    # OpenCV: BGR
                    # Pygame: RGB

                    preview = cv2.cvtColor(
                        preview,
                        cv2.COLOR_BGR2RGB
                    )

                    # Convert NumPy image
                    # into Pygame surface

                    self.camera_preview = (
                        pygame.surfarray.make_surface(
                            preview.swapaxes(
                                0,
                                1
                            )
                        )
                    )

                    # ------------------------------------------------
                    # Hand control
                    # ------------------------------------------------

                    if hand_position is not None:

                        print(
                            f"Hand detected - "
                            f"Y: {hand_position:.2f}"
                        )

                        if (
                            hand_position
                            < HAND_THRESHOLD
                        ):

                            print(
                                ">>> FLAP!"
                            )

                            self.flap()

            # =================================================
            # UPDATE
            # =================================================

            self.update(dt)

            # =================================================
            # DRAW
            # =================================================

            self.draw()

        # =====================================================
        # CLEANUP
        # =====================================================

        cap.release()

        pygame.quit()


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print(
        "Starting Hand-Controlled Flappy Bird..."
    )

    print(
        f"Hand threshold: {HAND_THRESHOLD}"
    )

    print(
        "Raise your index finger to flap."
    )

    print(
        "Press SPACE to flap."
    )

    print(
        "Press Q to quit."
    )

    # Initialize MediaPipe hand recognition

    hand_recognition = (
        HandRecognition()
    )

    # Initialize game

    game = FlappyGame()

    # Start game

    game.run(
        hand_recognition
    )
