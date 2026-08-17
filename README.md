# 🐦 Hand-Controlled Flappy Bird

A fun **computer-vision-based Flappy Bird game** where you control the bird using your **hand movements instead of a keyboard**.

The webcam tracks your hand using **MediaPipe**, detects an intentional upward movement, and converts it into a **FLAP** command. The game itself is built using **Pygame**.

## ✨ Features

* 🖐️ Real-time hand tracking using MediaPipe
* ☝️ Control the bird using an upward hand movement
* 📷 Small live webcam preview with hand landmarks
* 🐦 Smooth Flappy Bird physics
* 🟩 Randomly generated pipes
* 🎯 Collision detection
* 🏆 Score and best-score tracking
* 🎵 Procedurally generated background music
* 🔊 Flap, score, and game-over sound effects
* ☁️ Animated clouds
* ✨ Particle effects
* 🎨 Custom game UI
* ⌨️ Keyboard fallback controls

---

## 🧠 How Does It Work?

The project follows a simple computer-vision pipeline:

```text
             📷 Webcam
                 │
                 ▼
        ┌─────────────────┐
        │    MediaPipe    │
        │  Hand Tracking  │
        └─────────────────┘
                 │
                 ▼
        🖐️ Hand Landmarks
                 │
                 ▼
       📍 Index Finger Position
                 │
                 ▼
       ⬆️ Upward Movement
                 │
                 ▼
          "FLAP" Command
                 │
                 ▼
        ┌─────────────────┐
        │     Pygame      │
        │   Game Engine   │
        └─────────────────┘
                 │
                 ▼
              🐦 Bird
```

### 1. Webcam

OpenCV captures frames from the webcam in real time.

### 2. Hand Tracking

MediaPipe detects the hand and identifies its landmarks.

We mainly use the **index finger tip landmark** to track vertical movement.

### 3. Gesture Detection

Instead of flapping whenever the hand is simply held at a certain height, the program compares the current and previous hand positions.

```text
Previous Y = 0.60
Current Y  = 0.50

Upward movement = 0.10
```

If the upward movement is large enough, it is interpreted as an intentional gesture:

```text
Hand moves UP
      ↓
Gesture detected
      ↓
FLAP
```

A cooldown is also used to prevent one movement from producing multiple flaps.

### 4. Game Physics

Once a flap is detected, the bird receives an upward velocity.

Gravity continuously pulls the bird downward.

```text
FLAP
 ↓
Upward velocity
 ↓
🐦 moves up
 ↓
Gravity
 ↓
🐦 falls down
```

### 5. Pygame

Pygame handles:

* Rendering
* Bird physics
* Pipes
* Collision detection
* Scoring
* Game states
* Animations
* Music
* Sound effects

---

## 🛠️ Tech Stack

| Technology    | Purpose                           |
| ------------- | --------------------------------- |
| **Python**    | Main programming language         |
| **MediaPipe** | Hand tracking                     |
| **OpenCV**    | Webcam input and image processing |
| **Pygame**    | Game engine and rendering         |
| **NumPy**     | Image/data processing             |

---

## 📁 Project Structure

```text
HAND-RECOGNITION-GAME/
│
├── Implementation.py
├── HandRecognitionModule.py
├── GameEnvironmentModule.py
├── GestureInterpreterModule.py
├── ScoringModule.py
├── requirements.txt
└── README.md
```

### Main Files

**`Implementation.py`**

The main game file. It handles:

* Game loop
* Pygame rendering
* Bird physics
* Pipes
* Collision detection
* Score
* Camera preview
* Gesture input
* Music and sound

**`HandRecognitionModule.py`**

Handles MediaPipe hand detection and extracts the index-finger position.

**`GameEnvironmentModule.py`**

Contains the game-environment logic.

**`GestureInterpreterModule.py`**

Responsible for interpreting detected hand movement as a game action.

**`ScoringModule.py`**

Handles the scoring logic.

---

## 🚀 Installation

### Prerequisites

We recommend:

* Python **3.11**
* A working webcam
* Windows/Linux/macOS

### 1. Clone the repository

```bash
git clone https://github.com/dholubholulindahouse/hand_controlled_flappy_bird.git
cd HAND-RECOGNITION-GAME
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

If you don't have a `requirements.txt`, install manually:

```bash
python -m pip install mediapipe==0.10.14 pygame opencv-contrib-python
```

---

## ▶️ Running the Game

Make sure the virtual environment is activated:

```powershell
.\venv\Scripts\Activate.ps1
```

Then:

```bash
python Implementation.py
```

Your webcam will start automatically and the game window will appear.

---

## 🎮 Controls

| Control              | Action                 |
| -------------------- | ---------------------- |
| 🖐️ Move hand upward | Flap                   |
| `SPACE`              | Start / Flap / Restart |
| `Q`                  | Quit                   |

The game also displays a small **LIVE HAND TRACKING** window in the top-right corner so you can see what MediaPipe is detecting.

---

## ⚙️ Customization

You can easily change the game difficulty in `Implementation.py`.

### Bird jump

```python
FLAP_VELOCITY = -300
```

More negative → higher jump.

For example:

```python
FLAP_VELOCITY = -350
```

gives a stronger jump.

### Pipe gap

```python
PIPE_GAP = 230
```

Larger value → easier game.

### Pipe distance

```python
PIPE_DISTANCE = 400
```

Larger value → more distance between consecutive pipe sets.

### Hand sensitivity

```python
HAND_UP_THRESHOLD = 0.08
```

Larger value → requires a larger hand movement.

For example:

```python
HAND_UP_THRESHOLD = 0.12
```

makes the gesture less sensitive.

### Gesture cooldown

```python
HAND_COOLDOWN = 0.35
```

Increasing this prevents repeated flaps from happening too quickly.

---

## 🖥️ What the Game Looks Like

The game consists of:

```text
┌─────────────────────────────────────────────┐
│ Score                  ┌─────────────────┐  │
│                        │ LIVE HAND       │  │
│        ☁️              │   TRACKING      │  │
│                 🐦     │     🖐️          │  │
│                        └─────────────────┘  │
│                                             │
│              🟩                         🟩  │
│              🟩                         🟩  │
│                                             │
│                    🐦                       │
│                                             │
│              🟩                         🟩  │
│              🟩                         🟩  │
│                                             │
│              🌱 GROUND                      │
└─────────────────────────────────────────────┘
```

---

## 🤖 Where Is the AI?

The computer-vision component is **MediaPipe's pre-trained hand-tracking model**.

We don't train a neural network from scratch for this project.

Instead:

```text
Pre-trained Model
       ↓
Detect Hand
       ↓
Extract Landmarks
       ↓
Our Gesture Logic
       ↓
Game Action
```

This makes the project a simple example of how **AI/computer vision can be integrated into an interactive application**.

---

## 🐛 Troubleshooting

### `ModuleNotFoundError: No module named 'mediapipe'`

Make sure your virtual environment is activated:

```powershell
.\venv\Scripts\Activate.ps1
```

Then:

```powershell
python -m pip install mediapipe==0.10.14
```

Check:

```powershell
python -c "import mediapipe as mp; print(mp.__version__)"
```

---

### `ModuleNotFoundError: No module named 'cv2'`

Install OpenCV:

```powershell
python -m pip install opencv-contrib-python
```

Check:

```powershell
python -c "import cv2; print(cv2.__version__)"
```

---

### Webcam isn't opening

Check that:

* Your webcam is connected.
* Another application isn't using it.
* Camera permissions are enabled.
* The correct camera index is being used.

The default is:

```python
cap = cv2.VideoCapture(0)
```

If you have multiple cameras, try:

```python
cap = cv2.VideoCapture(1)
```

---

### Hand detection is too sensitive

Increase:

```python
HAND_UP_THRESHOLD
```

For example:

```python
HAND_UP_THRESHOLD = 0.12
```

You can also increase:

```python
HAND_COOLDOWN = 0.45
```

---

### Hand detection isn't triggering

Decrease:

```python
HAND_UP_THRESHOLD
```

For example:

```python
HAND_UP_THRESHOLD = 0.05
```

Make sure the index finger/hand is clearly visible to the webcam and that there is sufficient lighting.

---

## 🔮 Future Improvements

Some possible extensions:

* 🎯 More advanced gesture recognition
* 🖐️ Different gestures for different actions
* 🏅 Persistent high-score storage
* 🎚️ Difficulty levels
* 🌙 Day/night themes
* 🔊 Volume controls
* 👥 Multiplayer mode
* 📊 Gameplay statistics
* 🧠 Custom-trained gesture classification model
* 📱 Support for other camera/input devices
* 🎨 More bird and environment skins

---

## 🎓 What We Learned

This project demonstrates how different technologies can work together:

```text
Computer Vision
      +
Gesture Recognition
      +
Game Physics
      +
Real-Time Rendering
      +
Audio
      =
Interactive AI Application
```

The main idea is simple:

> **Use computer vision to understand the real world, convert that information into an action, and use the action to control a digital environment.**

---

## ⭐ Project Highlights

* Real-time computer vision
* Pre-trained AI model integration
* Gesture-based human-computer interaction
* Real-time webcam processing
* Game development with Python
* Procedural audio generation
* Physics-based movement
* Interactive UI

---

## 📜 License

This project is intended for educational and demonstration purposes.

Feel free to modify, experiment with, and build upon it.
