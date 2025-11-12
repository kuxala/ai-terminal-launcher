# 👻 Ghost Mode Terminal

**Gesture-Activated, AI-Secured Terminal Launcher**

Ghost Mode Terminal is an AI-powered, gesture-controlled interface that turns your webcam into a silent gatekeeper. Instead of relying on passwords or clicks, it unlocks hidden system functions using hand signs and face movement recognition. Think Minority Report meets hacker OS.

## ✨ Features

- **Gesture Recognition**: Control your system with hand gestures
  - ✋ Wave Right Hand → Launch terminal
  - 🔄 Draw Circle Motion → Trigger VPN connection
  - ✌️ Two Fingers Up → Open secure notes
  - 🖖 Secret gesture → Reveal hidden encrypted directories

- **AI Security**: Face verification before any action
  - Only activates if your face is verified
  - Logs unauthorized gesture attempts
  - Optional panic gesture triggers decoy shell or locks system

- **Privacy-First**: All processing happens locally on your machine

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam
- Linux/macOS/Windows

### Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd stupid-apps
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Register your face:
```bash
python src/register_face.py
```

This will capture your face for verification. Follow the on-screen instructions.

## 🎮 Usage

### Quick Start

```bash
python src/main.py
```

The application will:
1. Verify your face using the webcam
2. Start monitoring for gestures
3. Execute actions based on recognized gestures

### Available Gestures

| Gesture | Action | Description |
|---------|--------|-------------|
| Open Palm (Right Hand) | Launch Terminal | Opens a new terminal window |
| Peace Sign (✌️) | Open Notes | Launches your secure notes app |
| Closed Fist | VPN Toggle | Connects/disconnects VPN |
| Thumbs Up | Screenshot | Takes a screenshot |
| Panic Gesture (🤘) | Emergency Lock | Locks screen immediately |

### Custom Configuration

Edit `config/gestures.json` to customize gesture mappings:

```json
{
  "gestures": {
    "open_palm": {
      "action": "launch_terminal",
      "command": "gnome-terminal",
      "enabled": true
    },
    "peace_sign": {
      "action": "open_notes",
      "command": "gedit ~/secure_notes.txt",
      "enabled": true
    }
  }
}
```

## 🔒 Security Features

- **Face Verification**: Only authorized faces can trigger gestures
- **Attempt Logging**: All unauthorized attempts are logged to `logs/security.log`
- **Panic Mode**: Special gesture to trigger emergency lockdown
- **Session Timeout**: Auto-locks after configurable inactivity period

## 🛠️ Tech Stack

- **Computer Vision**: OpenCV, MediaPipe Hands
- **Face Recognition**: DeepFace
- **Automation**: pyautogui, keyboard
- **Python 3.8+**

## 📋 Configuration

### Face Registration

Register multiple authorized faces:
```bash
python src/register_face.py --name "user1"
python src/register_face.py --name "user2"
```

### Gesture Sensitivity

Edit `config/config.json`:
```json
{
  "gesture_confidence_threshold": 0.7,
  "face_verification_threshold": 0.6,
  "verification_interval_seconds": 30
}
```

## 🐛 Troubleshooting

### Camera Not Found
- Ensure your webcam is connected and not being used by another application
- Try specifying a different camera index in config

### Face Not Recognized
- Ensure good lighting
- Re-register your face with `python src/register_face.py --reset`

### Gestures Not Detected
- Check hand is clearly visible to camera
- Adjust `gesture_confidence_threshold` in config
- Ensure proper distance from camera (50-100cm recommended)

## 🚨 Security Warnings

- This is experimental software. Do not rely on it as your only security measure
- Keep your authorized face data secure
- Review logs regularly for unauthorized access attempts
- Test panic gestures before relying on them

## 📝 License

MIT License - Use at your own risk

## 🤝 Contributing

Contributions welcome! Perfect for developers, privacy enthusiasts, and cyberpunk fanatics.

## 🎯 Use Cases

- Hands-free development environment control
- Privacy-conscious system access
- Accessibility tool for limited mobility
- Just plain cool cyberpunk vibes

---

**Warning**: With great power comes great responsibility. Don't use this to scare your roommates... or do. We're not your parents.
