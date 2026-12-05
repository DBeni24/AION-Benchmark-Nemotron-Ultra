# Block-03: Blender 3D Object and Face

This directory contains two Blender Python scripts that generate 3D assets based on reference images.

## Files

- `make_object.py` - Creates a blue two-axle four-wheeled robot vehicle
- `make_face.py` - Creates a stylized human face with animated blinking and mouth movement
- `object_reference.png` - Reference image for the robot vehicle
- `face_reference.png` - Reference image for the stylized face
- `TASK.md` - Task description

## Requirements

- Blender 3.0+ with Python API
- Cycles render engine (used for rendering)

## Usage

Run the scripts with Blender in background mode:

```bash
# Generate robot vehicle
blender --background --python make_object.py

# Generate stylized face with animation
blender --background --python make_face.py
```

## Output Files

### Robot Vehicle (Task A)
- `object.blend` - Blender scene file
- `object.png` - Rendered preview (512x512, transparent background)

**Object Names:**
- `body` - Main blue body mesh
- `wheel_FL` - Front-left wheel
- `wheel_FR` - Front-right wheel
- `wheel_RL` - Rear-left wheel
- `wheel_RR` - Rear-right wheel
- `sensor` - Front sensor cylinder

**Features:**
- Separate mesh for each wheel (4 wheels at different X/Y positions)
- Separate mesh for body and sensor
- Blue metallic body material, dark rubber wheels, red sensor
- Camera, sun light, and fill light
- Cycles rendering at 512x512

### Stylized Face (Task B)
- `face.blend` - Blender scene file with animation
- `face.png` - Rendered preview of frame 1 (512x512, transparent background)

**Object Names:**
- `head` - Main head mesh (UV sphere, scaled)
- `eye_L` - Left eye (sphere)
- `eye_R` - Right eye (sphere)
- `mouth` - Mouth (torus)

**Animation (1-48 frames, 24 fps):**
- **Blinking**: Eye scale Z animated - open (1.0) at frames 1,12,24,36,48; closed (0.05) at frames 6,18,30,42
- **Mouth movement**: Scale Y/Z, location Z, rotation X animated through multiple expressions:
  - Frame 1: Neutral
  - Frame 6: Slight smile
  - Frame 12: Open mouth (surprise)
  - Frame 18: Wide smile
  - Frame 24: Neutral
  - Frame 30: Open mouth
  - Frame 36: Frown
  - Frame 42: Open
  - Frame 48: Neutral

**Features:**
- Skin, eye, and mouth materials
- Camera and lighting setup
- Action "FaceAnimation" with keyframes on all facial objects
- Cycles rendering at 512x512

## Notes

- Scripts are self-contained and regenerate all assets from scratch
- No external dependencies beyond Blender's built-in modules
- GPU rendering not required (uses CPU Cycles)
- Transparent background for easy compositing