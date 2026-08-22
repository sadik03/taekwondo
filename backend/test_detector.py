"""Test PoseDetector initialization and basic functionality"""
import sys
import traceback

print("=" * 60)
print("Testing PoseDetector Initialization")
print("=" * 60)

try:
    print("\n1. Importing modules...")
    from pose_detector import PoseDetector
    print("   ✓ Imports successful")
    
    print("\n2. Creating PoseDetector instance...")
    detector = PoseDetector()
    print("   ✓ PoseDetector created successfully")
    
    print("\n3. Detector initialized with:")
    print(f"   - Model: {detector.MODEL_PATH}")
    print(f"   - Detector object: {type(detector.detector)}")
    
    print("\n4. Testing with a dummy frame...")
    import numpy as np
    import cv2
    
    # Create a dummy frame (black image)
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = detector.process_frame(frame, 0, 0.0)
    
    print(f"   ✓ Frame processed")
    print(f"   - Detected: {result.detected}")
    print(f"   - Landmarks count: {len(result.landmarks)}")
    
    detector.close()
    print("\n✓ All tests passed!")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
