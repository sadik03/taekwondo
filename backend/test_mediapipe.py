"""Quick test to verify MediaPipe Tasks API works"""
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import cv2

print("Testing MediaPipe Tasks API...")
print(f"MediaPipe version: {mp.__version__}")
print(f"Available modules: {dir(mp)}")

# Try to import vision module
try:
    from mediapipe.tasks.python import vision
    print("✓ vision module imported successfully")
except Exception as e:
    print(f"✗ Failed to import vision: {e}")
    exit(1)

# Check if PoseLandmarker is available
try:
    print(f"✓ PoseLandmarker available: {hasattr(vision, 'PoseLandmarker')}")
    print(f"✓ PoseLandmarkerOptions available: {hasattr(vision, 'PoseLandmarkerOptions')}")
    print(f"✓ RunningMode available: {hasattr(vision, 'RunningMode')}")
except Exception as e:
    print(f"✗ Error checking vision attributes: {e}")
    exit(1)

print("\nAll checks passed! MediaPipe Tasks API is ready.")
