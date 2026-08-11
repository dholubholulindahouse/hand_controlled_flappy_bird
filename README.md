🐦 Hand-Controlled Flappy Bird

A polished Flappy Bird-style game controlled using hand gesturesthrough your webcam.

The project combines MediaPipe hand tracking, OpenCV webcaminput, and Pygame to create a smooth, interactive game whereraising your index finger makes the bird flap.

✨ Features

🖐️ Hand-controlled gameplay

Uses MediaPipe to track the hand through the webcam.

The index finger's vertical position is used as the controlsignal.

Raising the index finger triggers a flap.

🐦 Smooth Flappy Bird gameplay

Gravity-based bird movement.

Smooth flap physics.

Moving pipes with randomly generated gaps.

Collision detection.

Score and best-score tracking.

🎨 Polished UI

Gradient sky background.

Animated clouds.

Animated bird wings.

Pipe caps and improved visuals.

Start screen.

Game-over screen.

Score display.

Particle effects when the bird flaps.

🎵 Built-in chiptune audio

Music is generated programmatically.

Flap, scoring, and game-over sound effects.

No external audio files are required.

⌨️ Keyboard controls

Space → flap/start/restart.

Q → quit.

⚡ Performance

Game runs at approximately 60 FPS.

Webcam hand detection is processed separately at roughly 30 FPSto keep gameplay smooth.

🧠 How It Works

The overall pipeline is:

Webcam
   ↓
OpenCV
   ↓
MediaPipe Hand Tracking
   ↓
Index Finger Y Position
   ↓
Gesture Detection
   ↓
FLAP / NO ACTION
   ↓
Bird Physics
   ↓
Pygame Rendering

1. Webcam Capture

OpenCV captures frames from the webcam.

2. Hand Detection

MediaPipe detects hand landmarks in each camera frame.

The project uses landmark 8, corresponding to the index finger tip.

3. Gesture Detection

The index finger's normalized vertical position is used as the controlsignal.

Conceptually:

Index finger is high
        ↓
     FLAP
        ↓
Bird velocity becomes negative
        ↓
Bird moves upward

If the hand is not above the threshold, the bird continues followingnormal gravity.

4. Game Physics

The bird has:

Position

Velocity

Gravity

Flap velocity

The bird continuously falls because of gravity. A flap applies an upwardvelocity.

5. Pipes

Pipes move from right to left.

Each pipe has a randomly positioned gap that the bird must pass through.

6. Collision Detection

The game checks for collisions with:

The top of the screen

The ground

The upper pipe

The lower pipe

A collision triggers the game-over state.

📁 Project Structure

HAND-RECOGNITION-GAME/
│
├── Implementation.py
├── HandRecognitionModule.py
├── GameEnvironmentModule.py
├── GestureInterpreterModule.py
├── ScoringModule.py
├── requirements.txt
├── README.md
│
└── venv/

Implementation.py

Main game application.

Responsible for:

Pygame initialization

Game loop

Input handling

Webcam integration

Game rendering

Music and sound

Game states

Particles

Clouds

Bird

Pipes

HandRecognitionModule.py

Handles MediaPipe hand tracking.

It:

Receives webcam frames.

Converts them to RGB.

Runs MediaPipe Hands.

Extracts the index finger position.

Draws hand landmarks.

GameEnvironmentModule.py

Contains the original game-environment logic, including:

Bird position

Gravity

Velocity

Pipe spawning

Pipe movement

Basic collision detection

GestureInterpreterModule.py

Maps the detected hand position to a game action:

FLAP
NO ACTION

ScoringModule.py

Tracks and returns the game score.

🛠️ Requirements

Recommended environment:

Python 3.11

Windows

Webcam

Main libraries:

mediapipe==0.10.14
pygame
opencv-python / opencv-contrib-python
numpy

MediaPipe 0.10.14 is used because this project relies on themp.solutions.hands API.

🚀 Installation

1. Clone/download the project

Open the project directory in VS Code.

2. Create a virtual environment

py -3.11 -m venv venv

3. Activate it

.\venv\Scripts\Activate.ps1

You should see:

(venv)

at the beginning of your terminal.

4. Install dependencies

python -m pip install mediapipe==0.10.14 pygame opencv-contrib-python

If required, install NumPy:

python -m pip install numpy

5. Verify MediaPipe

python -c "import mediapipe as mp; print(mp.__version__); print(mp.solutions.hands)"

Expected output should contain:

0.10.14

▶️ Running the Game

Make sure the terminal is inside the project folder:

HAND-RECOGNITION-GAME

Then run:

python Implementation.py

The webcam will start and the game window will appear.

🎮 Controls

Input                   Action

☝️ Raise index finger   FlapSPACE                 Start / Flap / RestartQ                     Quit

Starting the game

You can press:

SPACE

or raise your hand.

Restarting

After Game Over:

SPACE

or raise your hand to restart.

🎵 Audio

The game does not require MP3 or WAV files.

Instead, simple tones are generated programmatically using Python'sarray module and played using Pygame's mixer.

The game includes:

Background chiptune melody

Flap sound

Score sound

Game-over sound

This keeps the project self-contained.

🎨 Game States

The game has three main states:

MENU
  ↓
PLAYING
  ↓
GAMEOVER
  ↓
PLAYING

MENU

Displays:

Game title

Instructions

Start prompt

PLAYING

Displays:

Bird

Pipes

Score

Clouds

Ground

Particles

GAMEOVER

Displays:

Final score

Best score

Restart instruction

⚙️ Important Configuration

Several gameplay parameters can be adjusted at the top ofImplementation.py.

For example:

WIDTH = 900
HEIGHT = 700
FPS = 60

GRAVITY = 1250
FLAP_VELOCITY = -450

PIPE_WIDTH = 90
PIPE_GAP = 190
PIPE_SPEED = 270

HAND_THRESHOLD = 0.45

Making the game easier

Increase:

PIPE_GAP

or decrease:

PIPE_SPEED

Making the game harder

Decrease:

PIPE_GAP

or increase:

PIPE_SPEED

Changing hand sensitivity

Adjust:

HAND_THRESHOLD

A smaller value means the finger needs to be higher before triggering aflap.

🐛 Troubleshooting

ModuleNotFoundError: No module named 'mediapipe'

Make sure the virtual environment is activated:

.\venv\Scripts\Activate.ps1

Then verify:

python -c "import mediapipe as mp; print(mp.__version__)"

Also make sure VS Code is using:

venv\Scripts\python.exe

as its Python interpreter.

ModuleNotFoundError: No module named 'cv2'

Verify OpenCV:

python -c "import cv2; print(cv2.__version__)"

If necessary:

python -m pip install opencv-contrib-python

Webcam does not open

Check that:

Your webcam is connected.

No other application is using it.

Camera permissions are enabled for VS Code/Python.

cv2.VideoCapture(0) is using the correct camera index.

If you have multiple cameras, try:

cv2.VideoCapture(1)

instead of:

cv2.VideoCapture(0)

MediaPipe works but the game does not start

Make sure you run the file from the directory containingImplementation.py:

cd HAND-RECOGNITION-GAME
python Implementation.py

🔮 Possible Future Improvements

Some ideas for extending the project:

📈 Detect actual upward hand movement instead of simply checkingwhether the finger is above a threshold.

🖐️ Add multiple gestures for different actions.

🏅 Add a persistent high-score system.

🎨 Add multiple themes/skins.

🌙 Add day/night mode.

🔊 Add volume controls.

🎚️ Add difficulty levels.

📷 Add a small optional webcam preview.

🧠 Add gesture calibration at the start of the game.

👥 Add multiplayer or two-hand controls.

📊 Add gameplay statistics.

🏆 Add achievements.

📌 Project Summary

Hand-Controlled Flappy Bird is a computer-vision-based game thatdemonstrates how a webcam and hand-tracking model can be used as ahuman-computer interface.

Instead of using a traditional keyboard controller, the player interactswith the game using hand movement detected by MediaPipe.

The project combines:

Computer Vision
       +
Gesture Recognition
       +
Game Physics
       +
Real-Time Rendering
       +
Procedural Audio
       =
Interactive AI Game

👩‍💻 Tech Stack

Python

MediaPipe

OpenCV

Pygame

NumPy

Made as a fun demonstration of computer vision + interactive gamedevelopment.
