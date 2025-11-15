#!/usr/bin/env python
# Quick test script to verify chat app works

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from apps.chatApp import create_chatapp
    
    print("=" * 50)
    print("Testing Chat Application")
    print("=" * 50)
    
    app = create_chatapp()
    print("[OK] Chat app created successfully")
    print("[OK] Number of routes: {}".format(len(app.routes)))
    
    # List all routes
    print("\nRoutes registered:")
    for (method, path), handler in app.routes.items():
        print("  {:6s} {}".format(method, path))
    
    print("\n" + "=" * 50)
    print("[OK] All tests passed! You can now run:")
    print("  python start_backend.py")
    print("=" * 50)
    
except Exception as e:
    print("[ERROR] Error: {}".format(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)

