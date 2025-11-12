# Ghost Mode Terminal - Setup Guide

## Detailed Setup Instructions

### Step 1: System Requirements

**Required:**
- Python 3.8 or higher
- Webcam (built-in or external)
- 2GB RAM minimum
- Linux, macOS, or Windows

**Recommended:**
- Python 3.10+
- Good lighting for face recognition
- HD webcam for better gesture detection

### Step 2: Installation

#### Option A: Using Virtual Environment (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd stupid-apps

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Option B: System-wide Installation

```bash
# Install dependencies system-wide
pip install -r requirements.txt
```

### Step 3: Verify Installation

Run the system check script:

```bash
python src/check_system.py
```

This will verify:
- Python version
- All dependencies installed
- Camera access
- Write permissions for logs

### Step 4: Register Your Face

Before using Ghost Mode Terminal, you must register at least one authorized face:

```bash
python src/register_face.py
```

Follow the on-screen instructions:
1. Position your face in the camera view
2. Ensure good lighting
3. Press SPACE to capture
4. Wait for confirmation

**Tips for successful registration:**
- Face the camera directly
- Remove glasses if possible (or register with and without)
- Use consistent lighting
- Avoid backlighting
- Be 50-100cm from camera

#### Register Multiple Users

```bash
python src/register_face.py --name "alice"
python src/register_face.py --name "bob"
```

#### List Registered Faces

```bash
python src/register_face.py --list
```

#### Reset All Faces

```bash
python src/register_face.py --reset
```

### Step 5: Configure Gestures

Edit `config/gestures.json` to customize gesture mappings:

```json
{
  "gestures": {
    "open_palm": {
      "action": "launch_terminal",
      "command": "gnome-terminal",
      "enabled": true,
      "require_hand": "Right"
    }
  }
}
```

**Available Actions:**
- `launch_terminal` - Open terminal
- `open_notes` - Open text editor
- `vpn_toggle` - Toggle VPN (requires custom command)
- `screenshot` - Take screenshot
- `panic_lock` - Lock screen
- `decoy_shell` - Launch decoy terminal
- `custom_command` - Execute custom shell command

### Step 6: Test the System

Start Ghost Mode Terminal:

```bash
python src/main.py
```

**Keyboard Controls:**
- `q` - Quit
- `h` - Show help
- `c` - Show configured gestures
- `r` - Reset face verification

### Step 7: Customize Settings

Edit `config/gestures.json` settings section:

```json
{
  "settings": {
    "gesture_confidence_threshold": 0.7,
    "face_verification_threshold": 0.6,
    "verification_interval_seconds": 30,
    "action_cooldown_seconds": 2,
    "camera_index": 0,
    "enable_unauthorized_logging": true,
    "enable_evidence_capture": true
  }
}
```

**Settings explained:**
- `gesture_confidence_threshold` - How confident the system must be (0.0-1.0)
- `face_verification_threshold` - Face matching threshold (lower = stricter)
- `verification_interval_seconds` - How often to re-verify face
- `action_cooldown_seconds` - Delay between repeated actions
- `camera_index` - Which camera to use (0 = default)
- `enable_unauthorized_logging` - Log failed attempts
- `enable_evidence_capture` - Save photos of unauthorized attempts

## Troubleshooting

### Camera Issues

**Problem:** "Failed to open camera"

**Solutions:**
1. Check camera is connected: `ls /dev/video*` (Linux)
2. Close other applications using camera
3. Try different camera index in config
4. Check camera permissions

### Face Recognition Issues

**Problem:** "Face not verified"

**Solutions:**
1. Improve lighting
2. Face camera directly
3. Re-register face with `--reset`
4. Lower `face_verification_threshold` in config
5. Ensure face is clearly visible

### Gesture Detection Issues

**Problem:** Gestures not recognized

**Solutions:**
1. Hold gesture steady for 2-3 seconds
2. Ensure hand is clearly visible
3. Check distance from camera (50-100cm ideal)
4. Adjust `gesture_confidence_threshold`
5. Check lighting
6. Try different background

### Performance Issues

**Problem:** Lag or slow response

**Solutions:**
1. Close other applications
2. Use better hardware
3. Reduce camera resolution
4. Increase `action_cooldown_seconds`

### Permission Issues

**Problem:** Cannot create logs or save faces

**Solutions:**
1. Check write permissions: `ls -la logs/ data/`
2. Create directories: `mkdir -p logs data/authorized_faces`
3. Fix permissions: `chmod -R u+w logs data`

## Platform-Specific Notes

### Linux

**Terminal commands:**
- Ubuntu/Debian: `gnome-terminal`
- KDE: `konsole`
- Generic: `x-terminal-emulator`

**Lock screen:**
- GNOME: `gnome-screensaver-command -l`
- KDE: `qdbus org.freedesktop.ScreenSaver /ScreenSaver Lock`
- Generic: `xdg-screensaver lock`

### macOS

**Camera permissions:**
- System Preferences → Security & Privacy → Camera
- Allow Terminal/Python to access camera

**Terminal:** Uses built-in Terminal.app

### Windows

**Camera permissions:**
- Settings → Privacy → Camera
- Allow Python to access camera

**Terminal:** Uses cmd.exe by default

## Security Best Practices

1. **Protect your face data:**
   ```bash
   chmod 700 data/authorized_faces
   ```

2. **Review logs regularly:**
   ```bash
   tail -f logs/security.log
   ```

3. **Use strong panic gesture:**
   - Test emergency lock works
   - Practice panic gesture

4. **Backup face data:**
   ```bash
   cp -r data/authorized_faces ~/backup/
   ```

5. **Don't commit secrets:**
   - Face images in `.gitignore`
   - Log files excluded
   - Custom configs private

## Advanced Configuration

### Custom VPN Toggle

Edit `config/gestures.json`:

```json
{
  "closed_fist": {
    "action": "vpn_toggle",
    "command": "nmcli con up MyVPN",
    "enabled": true
  }
}
```

### Multiple Camera Support

```json
{
  "settings": {
    "camera_index": 1
  }
}
```

Test cameras:
```bash
# Linux
ls /dev/video*

# macOS
system_profiler SPCameraDataType
```

### Custom Actions

Add custom gestures:

```json
{
  "ok_sign": {
    "action": "custom_command",
    "command": "notify-send 'Ghost Mode' 'OK received'",
    "enabled": true
  }
}
```

## Getting Help

- Check logs: `cat logs/security.log`
- Test camera: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"`
- Verify deps: `pip list | grep -E "opencv|mediapipe|deepface"`
- GitHub Issues: Report bugs and feature requests

## Performance Tips

1. **Better lighting = better detection**
2. **Solid backgrounds help** (avoid busy patterns)
3. **Close camera saves CPU**
4. **Disable unused gestures**
5. **Increase cooldown for less CPU usage**

Happy hacking! 👻
