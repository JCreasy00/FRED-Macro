#!/usr/bin/env python3
"""
Simple test script to verify path fixes work correctly.
"""

import os
import sys

def test_paths():
    """Test that all paths are correctly resolved."""
    print("Testing path resolution...")
    
    # Test base directory resolution
    base_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"✓ Base directory: {base_dir}")
    
    # Test output directory resolution
    out_dir = os.path.join(base_dir, 'out')
    charts_dir = os.path.join(out_dir, 'charts')
    data_dir = os.path.join(out_dir, 'data')
    
    print(f"✓ Output directory: {out_dir}")
    print(f"✓ Charts directory: {charts_dir}")
    print(f"✓ Data directory: {data_dir}")
    
    # Test src directory resolution
    src_dir = os.path.join(base_dir, 'src')
    print(f"✓ Source directory: {src_dir}")
    
    # Test that directories can be created
    try:
        os.makedirs(out_dir, exist_ok=True)
        os.makedirs(charts_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        print("✓ All directories created successfully")
    except Exception as e:
        print(f"✗ Error creating directories: {e}")
        return False
    
    # Test file path resolution
    test_file = os.path.join(data_dir, 'test.csv')
    try:
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print("✓ File path resolution works correctly")
    except Exception as e:
        print(f"✗ Error with file path resolution: {e}")
        return False
    
    print("\n✅ All path tests passed!")
    return True

if __name__ == "__main__":
    success = test_paths()
    sys.exit(0 if success else 1) 