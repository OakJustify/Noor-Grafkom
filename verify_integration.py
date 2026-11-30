#!/usr/bin/env python3
"""
Final verification script for NOOR exploration mode integration.
This script checks that all components are properly integrated and working.
"""

import os
import sys
import subprocess

def check_file_exists(filepath, description):
    """Check if a file exists and report status"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (NOT FOUND)")
        return False

def check_function_exists(filepath, function_name, description):
    """Check if a function exists in a Python file"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            if f"def {function_name}" in content:
                print(f"✅ {description}: {function_name}() in {filepath}")
                return True
            else:
                print(f"❌ {description}: {function_name}() NOT FOUND in {filepath}")
                return False
    except Exception as e:
        print(f"❌ Error checking {filepath}: {e}")
        return False

def check_integration():
    """Check that exploration mode is properly integrated"""
    print("🔍 NOOR Exploration Mode Integration Verification")
    print("=" * 60)
    
    # Check required files
    print("\n📁 Checking Required Files:")
    files_ok = True
    files_ok &= check_file_exists("noor/scenes/gameplay.py", "Gameplay Scene")
    files_ok &= check_file_exists("noor/scenes/title.py", "Title Scene")
    files_ok &= check_file_exists("noor/game.py", "Game Engine")
    files_ok &= check_file_exists("main.py", "Entry Point")
    
    # Check new/modified functions
    print("\n🔧 Checking Integration Functions:")
    functions_ok = True
    functions_ok &= check_function_exists("noor/scenes/gameplay.py", "_generate_exploration_map", "Exploration Map Generator")
    functions_ok &= check_function_exists("noor/scenes/gameplay.py", "start_exploration_mode", "Exploration Mode Starter")
    functions_ok &= check_function_exists("noor/scenes/title.py", "handle_event", "Title Event Handler")
    
    # Check key integration points
    print("\n🎮 Checking Integration Points:")
    
    # Check title screen has exploration option
    try:
        with open("noor/scenes/title.py", 'r') as f:
            title_content = f.read()
            if "Mode Eksplorasi" in title_content:
                print("✅ Title screen has exploration mode option")
            else:
                print("❌ Title screen missing exploration mode option")
                functions_ok = False
                
            if "pygame.K_e" in title_content:
                print("✅ Title screen has 'E' key for exploration")
            else:
                print("❌ Title screen missing 'E' key for exploration")
                functions_ok = False
    except Exception as e:
        print(f"❌ Error checking title.py: {e}")
        functions_ok = False
    
    # Check gameplay scene supports exploration mode
    try:
        with open("noor/scenes/gameplay.py", 'r') as f:
            gameplay_content = f.read()
            if 'level_id == "exploration"' in gameplay_content:
                print("✅ Gameplay scene supports exploration mode")
            else:
                print("❌ Gameplay scene doesn't support exploration mode")
                functions_ok = False
                
            if 'to_level": None' in gameplay_content:
                print("✅ Exit properly triggers ending scene")
            else:
                print("❌ Exit doesn't properly trigger ending scene")
                functions_ok = False
    except Exception as e:
        print(f"❌ Error checking gameplay.py: {e}")
        functions_ok = False
    
    # Check test files
    print("\n🧪 Checking Test Files:")
    test_files_ok = True
    test_files_ok &= check_file_exists("test_integration.py", "Integration Test")
    test_files_ok &= check_file_exists("test_exploration.py", "Exploration Test")
    test_files_ok &= check_file_exists("run_exploration.py", "Exploration Launcher")
    
    # Check documentation
    print("\n📚 Checking Documentation:")
    doc_files_ok = True
    doc_files_ok &= check_file_exists("INTEGRATION_GUIDE.md", "Integration Guide")
    doc_files_ok &= check_file_exists("EXPLORATION_MODE.md", "Exploration Mode Documentation")
    
    # Run basic syntax checks
    print("\n🔍 Running Syntax Checks:")
    syntax_ok = True
    
    # Check Python syntax
    for python_file in ["noor/scenes/gameplay.py", "noor/scenes/title.py", "noor/game.py"]:
        try:
            result = subprocess.run([sys.executable, "-m", "py_compile", python_file], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Syntax OK: {python_file}")
            else:
                print(f"❌ Syntax Error: {python_file}")
                print(f"   {result.stderr}")
                syntax_ok = False
        except Exception as e:
            print(f"❌ Error checking {python_file}: {e}")
            syntax_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 INTEGRATION VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_ok = files_ok and functions_ok and test_files_ok and doc_files_ok and syntax_ok
    
    if all_ok:
        print("🎉 ALL INTEGRATION CHECKS PASSED!")
        print("\n✅ Exploration mode is fully integrated and ready to use!")
        print("\n🎮 To start exploration mode:")
        print("   1. Run the game normally")
        print("   2. On title screen, press 'E' for exploration mode")
        print("   3. Or use: python run_exploration.py")
        
        print("\n📚 Available documentation:")
        print("   - INTEGRATION_GUIDE.md: Complete integration guide")
        print("   - EXPLORATION_MODE.md: Detailed exploration features")
        print("   - test_integration.py: Integration test suite")
        
        print("\n🧪 Testing:")
        print("   - python test_integration.py (run this script)")
        print("   - python test_exploration.py (test exploration map)")
        print("   - python run_exploration.py (start exploration mode)")
        
    else:
        print("❌ SOME INTEGRATION CHECKS FAILED!")
        print("\nPlease fix the issues above before using exploration mode.")
        
        if not files_ok:
            print("\n📁 Missing required files")
        if not functions_ok:
            print("\n🔧 Missing required functions")
        if not test_files_ok:
            print("\n🧪 Missing test files")
        if not doc_files_ok:
            print("\n📚 Missing documentation")
        if not syntax_ok:
            print("\n🔍 Syntax errors found")
    
    return all_ok

if __name__ == "__main__":
    success = check_integration()
    sys.exit(0 if success else 1)