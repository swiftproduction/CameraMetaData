#!/usr/bin/env python3
"""
Cinema Metadata Pipeline Launcher
Choose between GUI and Web interface
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
import webbrowser
import threading
import time

class LauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Cinema Metadata Pipeline - Launcher")
        self.root.geometry("500x400")
        self.root.configure(bg='#f0f0f0')
        
        # Center window
        self.center_window()
        
        # Create interface
        self.create_widgets()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_width() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_height() // 2)
        self.root.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create launcher interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="🎬 Cinema Metadata Pipeline", 
                               font=('Arial', 20, 'bold'))
        title_label.pack(pady=(0, 20))
        
        subtitle_label = ttk.Label(main_frame, text="Choose your interface:", 
                                  font=('Arial', 12))
        subtitle_label.pack(pady=(0, 30))
        
        # Interface options
        options_frame = ttk.Frame(main_frame)
        options_frame.pack(fill=tk.BOTH, expand=True)
        
        # Desktop GUI option
        gui_frame = ttk.LabelFrame(options_frame, text="Desktop Application", padding="20")
        gui_frame.pack(fill=tk.X, pady=(0, 20))
        
        gui_desc = ttk.Label(gui_frame, text="Native desktop application with full features", 
                            font=('Arial', 10))
        gui_desc.pack(pady=(0, 10))
        
        gui_features = ttk.Label(gui_frame, text="• File drag & drop\n• Real-time processing\n• Metadata library\n• Sidecar generation\n• Export capabilities", 
                                justify=tk.LEFT)
        gui_features.pack(anchor=tk.W, pady=(0, 15))
        
        gui_button = ttk.Button(gui_frame, text="🚀 Launch Desktop App", 
                               command=self.launch_desktop, style='Primary.TButton')
        gui_button.pack()
        
        # Web Interface option
        web_frame = ttk.LabelFrame(options_frame, text="Web Interface", padding="20")
        web_frame.pack(fill=tk.X, pady=(0, 20))
        
        web_desc = ttk.Label(web_frame, text="Modern web-based interface accessible from any device", 
                            font=('Arial', 10))
        web_desc.pack(pady=(0, 10))
        
        web_features = ttk.Label(web_frame, text="• Cross-platform compatibility\n• Mobile-friendly interface\n• REST API access\n• Team collaboration\n• Remote access", 
                                justify=tk.LEFT)
        web_features.pack(anchor=tk.W, pady=(0, 15))
        
        web_button = ttk.Button(web_frame, text="🌐 Launch Web Interface", 
                               command=self.launch_web, style='Primary.TButton')
        web_button.pack()
        
        # Status frame
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.status_label = ttk.Label(status_frame, text="Ready to launch", 
                                     font=('Arial', 10), foreground='green')
        self.status_label.pack()
        
        # Bottom buttons
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(bottom_frame, text="📖 Documentation", 
                  command=self.open_docs).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(bottom_frame, text="ℹ️ About", 
                  command=self.show_about).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(bottom_frame, text="❌ Exit", 
                  command=self.root.quit).pack(side=tk.RIGHT)
    
    def launch_desktop(self):
        """Launch desktop GUI application"""
        try:
            self.status_label.config(text="Starting desktop application...", foreground='blue')
            self.root.update()
            
            # Launch GUI app
            subprocess.Popen([sys.executable, "gui_app.py"])
            
            self.status_label.config(text="Desktop application launched!", foreground='green')
            
            # Close launcher after a delay
            self.root.after(2000, self.root.quit)
            
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", foreground='red')
            messagebox.showerror("Launch Error", f"Failed to launch desktop application:\n{str(e)}")
    
    def launch_web(self):
        """Launch web interface"""
        try:
            self.status_label.config(text="Starting web server...", foreground='blue')
            self.root.update()
            
            # Find available port
            port = self.find_available_port()
            
            # Launch web server in background
            subprocess.Popen([sys.executable, "simple_app.py", "--port", str(port)])
            
            # Wait for server to start
            self.status_label.config(text="Waiting for web server...", foreground='blue')
            self.root.update()
            
            # Check if server is running
            if self.wait_for_server(port, timeout=10):
                # Open browser
                webbrowser.open(f"http://localhost:{port}")
                self.status_label.config(text=f"Web interface launched at port {port}!", foreground='green')
            else:
                self.status_label.config(text="Failed to start web server", foreground='red')
                messagebox.showerror("Launch Error", "Failed to start web server. Please try again.")
            
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", foreground='red')
            messagebox.showerror("Launch Error", f"Failed to launch web interface:\n{str(e)}")
    
    def find_available_port(self, start_port=5000):
        """Find an available port starting from start_port"""
        import socket
        
        for port in range(start_port, start_port + 100):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    return port
            except OSError:
                continue
        return 5000  # Fallback
    
    def wait_for_server(self, port, timeout=10):
        """Wait for web server to start"""
        import socket
        import time
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(1)
                    s.connect(('localhost', port))
                    return True
            except (socket.error, ConnectionRefusedError):
                time.sleep(0.5)
        return False
    
    def open_docs(self):
        """Open documentation"""
        try:
            webbrowser.open("https://github.com/your-repo/cinema-metadata-pipeline")
        except:
            messagebox.showinfo("Documentation", "Documentation will be available online soon!")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Cinema Metadata Pipeline v1.0.0

A comprehensive tool for processing cinema camera metadata.

Features:
• Multi-format camera file support
• Lens metadata integration
• Desktop and web interfaces
• XML sidecar generation
• Metadata management

Choose your preferred interface:
• Desktop App: Full-featured native application
• Web Interface: Cross-platform web application

Built with Python, tkinter, and Flask."""
        
        messagebox.showinfo("About", about_text)

def main():
    """Main entry point"""
    root = tk.Tk()
    app = LauncherGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

