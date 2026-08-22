"""
Test script for multi-person detection system
"""
import sys
from pathlib import Path

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from person_detector import PersonDetector
        print("✓ PersonDetector imported")
        
        from person_tracker import PersonTracker
        print("✓ PersonTracker imported")
        
        from visualization_generator import VisualizationGenerator
        print("✓ VisualizationGenerator imported")
        
        from report_generator import ReportGenerator
        print("✓ ReportGenerator imported")
        
        from multi_person_pipeline import MultiPersonPipeline
        print("✓ MultiPersonPipeline imported")
        
        print("\n✅ All imports successful!")
        return True
    
    except ImportError as e:
        print(f"\n❌ Import failed: {e}")
        return False

def test_yolo_model():
    """Test YOLO model loading"""
    print("\nTesting YOLO model...")
    
    try:
        from person_detector import PersonDetector
        detector = PersonDetector()
        print("✓ YOLO model loaded successfully")
        print(f"  Model: {detector.model}")
        print("\n✅ YOLO test passed!")
        return True
    
    except Exception as e:
        print(f"\n❌ YOLO test failed: {e}")
        return False

def test_visualization_generator():
    """Test visualization generator"""
    print("\nTesting visualization generator...")
    
    try:
        from visualization_generator import VisualizationGenerator
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            viz_gen = VisualizationGenerator(tmpdir)
            print("✓ VisualizationGenerator created")
            print(f"  Output dir: {viz_gen.output_dir}")
        
        print("\n✅ Visualization generator test passed!")
        return True
    
    except Exception as e:
        print(f"\n❌ Visualization test failed: {e}")
        return False

def test_report_generator():
    """Test report generator"""
    print("\nTesting report generator...")
    
    try:
        from report_generator import ReportGenerator
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            report_gen = ReportGenerator(tmpdir)
            print("✓ ReportGenerator created")
            print(f"  Output dir: {report_gen.output_dir}")
        
        print("\n✅ Report generator test passed!")
        return True
    
    except Exception as e:
        print(f"\n❌ Report test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Multi-Person Detection System - Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("YOLO Model", test_yolo_model()))
    results.append(("Visualization Generator", test_visualization_generator()))
    results.append(("Report Generator", test_report_generator()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name:30s}: {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total_tests - total_passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
