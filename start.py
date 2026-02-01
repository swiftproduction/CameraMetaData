#!/usr/bin/env python3
"""
Cinema Metadata Pipeline - Quick Start
Simple launcher that chooses the best interface
"""

import sys
import os
import argparse

def launch_gui():
    """Launch Desktop GUI Application"""
    print("\n🚀 Launching Desktop GUI Application...")
    os.system("python3 gui_app.py")

def launch_web(port=5001):
    """Launch Web Interface"""
    print(f"\n🌐 Launching Web Interface on port {port}...")
    os.system(f"python3 simple_app.py --port {port}")

def launch_launcher():
    """Launch Interactive Launcher"""
    print("\n🎯 Opening Launcher...")
    os.system("python3 launcher.py")

def main():
    parser = argparse.ArgumentParser(
        description="Cinema Metadata Pipeline Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 start.py              # Launch GUI (default)
  python3 start.py --gui         # Launch Desktop GUI
  python3 start.py --web         # Launch Web Interface
  python3 start.py --web --port 8080  # Launch Web on custom port
  python3 start.py --launcher    # Launch Interactive Launcher
  python3 start.py --interactive # Show interactive menu
        """
    )
    
    parser.add_argument('--gui', action='store_true', 
                       help='Launch Desktop GUI Application (default)')
    parser.add_argument('--web', action='store_true',
                       help='Launch Web Interface')
    parser.add_argument('--launcher', action='store_true',
                       help='Launch Interactive Launcher')
    parser.add_argument('--port', type=int, default=5001,
                       help='Port for web interface (default: 5001)')
    parser.add_argument('--interactive', action='store_true',
                       help='Show interactive menu')
    
    args = parser.parse_args()
    
    # If specific option provided, use it
    if args.web:
        launch_web(args.port)
        return
    elif args.launcher:
        launch_launcher()
        return
    elif args.interactive:
        # Show interactive menu
        show_interactive_menu()
        return
    elif args.gui or len(sys.argv) == 1:
        # Default to GUI if no arguments or --gui specified
        launch_gui()
        return

def show_interactive_menu():
    """Show interactive menu for interface selection"""
    print("🎬 Cinema Metadata Pipeline")
    print("=" * 40)
    print()
    print("Choose your interface:")
    print("1. Desktop GUI Application (Recommended)")
    print("2. Web Interface")
    print("3. Launcher (Choose Interface)")
    print()
    
    # Check if stdin is available (interactive terminal)
    try:
        choice = input("Enter your choice (1-3): ").strip()
        
        if choice == "1":
            launch_gui()
        elif choice == "2":
            port = input("Enter port number (default 5001): ").strip()
            port = int(port) if port else 5001
            launch_web(port)
        elif choice == "3":
            launch_launcher()
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
    except EOFError:
        # Non-interactive terminal, default to GUI
        print("⚠️  Non-interactive terminal detected. Launching GUI by default...")
        launch_gui()

if __name__ == "__main__":
    main()

