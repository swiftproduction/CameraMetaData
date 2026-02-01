#!/usr/bin/env python3
"""
Cinema Metadata Pipeline - Desktop GUI Application
Modern desktop interface using tkinter with custom styling
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import json
import threading
from datetime import datetime
import uuid
from pathlib import Path
import hashlib
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
import webbrowser

# Ensure required directories exist
os.makedirs('uploads', exist_ok=True)
os.makedirs('sidecars', exist_ok=True)
os.makedirs('temp', exist_ok=True)
os.makedirs('logs', exist_ok=True)

@dataclass
class LensMetadata:
    """Lens metadata from Cook/i or Zeiss XD systems"""
    lens_model: str
    serial_number: str
    focal_length: float
    aperture: float
    focus_distance: float
    zoom_position: Optional[float] = None
    iris_position: Optional[float] = None
    focus_position: Optional[float] = None
    system_type: str = "unknown"

@dataclass
class CameraMetadata:
    """Camera metadata from cinema cameras"""
    camera_model: str
    camera_serial: str
    firmware_version: str
    sensor_mode: str
    recording_format: str
    frame_rate: float
    resolution: str
    color_space: str
    gamma: str
    white_balance: int
    iso: int
    shutter_angle: float
    timecode: str
    date_recorded: str

@dataclass
class FileMetadata:
    """Complete file metadata package"""
    file_id: str
    original_filename: str
    file_hash: str
    file_size: int
    creation_time: str
    camera_meta: CameraMetadata
    lens_meta: Optional[LensMetadata] = None
    custom_metadata: Optional[Dict] = None

class MetadataProcessor:
    """Handles metadata processing operations"""
    
    def __init__(self):
        self.metadata_list = []
    
    def calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash of file"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def extract_metadata(self, file_path: Path, lens_system: str = "none") -> FileMetadata:
        """Extract metadata from camera file"""
        file_hash = self.calculate_file_hash(file_path)
        
        # Mock camera metadata based on file extension
        file_ext = file_path.suffix.lower()
        if file_ext == '.mxf':
            camera_meta = CameraMetadata(
                camera_model="Sony FX9",
                camera_serial="123456",
                firmware_version="4.10",
                sensor_mode="Full Frame",
                recording_format="XAVC-I",
                frame_rate=24.0,
                resolution="4096x2160",
                color_space="S-Gamut3",
                gamma="S-Log3",
                white_balance=5600,
                iso=800,
                shutter_angle=180.0,
                timecode="01:00:00:00",
                date_recorded=datetime.now().isoformat()
            )
        elif file_ext in ['.ari', '.arx']:
            camera_meta = CameraMetadata(
                camera_model="ARRI ALEXA Mini LF",
                camera_serial="ARRI-789",
                firmware_version="6.0.0",
                sensor_mode="Large Format",
                recording_format="ARRIRAW",
                frame_rate=24.0,
                resolution="4448x3096",
                color_space="ARRI Wide Gamut",
                gamma="ARRI LogC4",
                white_balance=5600,
                iso=800,
                shutter_angle=180.0,
                timecode="01:00:00:00",
                date_recorded=datetime.now().isoformat()
            )
        elif file_ext == '.r3d':
            camera_meta = CameraMetadata(
                camera_model="RED KOMODO",
                camera_serial="RED-456",
                firmware_version="1.5.0",
                sensor_mode="S35",
                recording_format="R3D",
                frame_rate=24.0,
                resolution="6144x3240",
                color_space="REDcolor4",
                gamma="REDlogFilm",
                white_balance=5600,
                iso=800,
                shutter_angle=180.0,
                timecode="01:00:00:00",
                date_recorded=datetime.now().isoformat()
            )
        else:
            camera_meta = CameraMetadata(
                camera_model="Generic Camera",
                camera_serial="UNKNOWN",
                firmware_version="1.0.0",
                sensor_mode="Unknown",
                recording_format="Unknown",
                frame_rate=24.0,
                resolution="Unknown",
                color_space="Unknown",
                gamma="Unknown",
                white_balance=5600,
                iso=800,
                shutter_angle=180.0,
                timecode="01:00:00:00",
                date_recorded=datetime.now().isoformat()
            )
        
        # Add lens metadata if specified
        lens_meta = None
        if lens_system == "cooke_i":
            lens_meta = LensMetadata(
                lens_model="Cooke S7/i 25mm",
                serial_number="CS7-001234",
                focal_length=25.0,
                aperture=2.8,
                focus_distance=1.2,
                focus_position=512,
                iris_position=256,
                system_type="cooke_i"
            )
        elif lens_system == "zeiss_xd":
            lens_meta = LensMetadata(
                lens_model="Zeiss CP.3 50mm",
                serial_number="ZX-789012",
                focal_length=50.0,
                aperture=2.1,
                focus_distance=2.5,
                system_type="zeiss_xd"
            )
        
        return FileMetadata(
            file_id=str(uuid.uuid4()),
            original_filename=file_path.name,
            file_hash=file_hash,
            file_size=file_path.stat().st_size,
            creation_time=datetime.now().isoformat(),
            camera_meta=camera_meta,
            lens_meta=lens_meta
        )
    
    def create_sidecar(self, metadata: FileMetadata, output_path: Path) -> Path:
        """Create XML sidecar file"""
        root = ET.Element("CinemaMetadata")
        root.set("version", "1.0")
        root.set("file_id", metadata.file_id)
        
        # File information
        file_elem = ET.SubElement(root, "File")
        ET.SubElement(file_elem, "OriginalFilename").text = metadata.original_filename
        ET.SubElement(file_elem, "FileHash").text = metadata.file_hash
        ET.SubElement(file_elem, "FileSize").text = str(metadata.file_size)
        ET.SubElement(file_elem, "CreationTime").text = metadata.creation_time
        
        # Camera metadata
        camera_elem = ET.SubElement(root, "Camera")
        for key, value in asdict(metadata.camera_meta).items():
            ET.SubElement(camera_elem, key.title().replace('_', '')).text = str(value)
        
        # Lens metadata
        if metadata.lens_meta:
            lens_elem = ET.SubElement(root, "Lens")
            for key, value in asdict(metadata.lens_meta).items():
                if value is not None:
                    ET.SubElement(lens_elem, key.title().replace('_', '')).text = str(value)
        
        # Write XML file
        tree = ET.ElementTree(root)
        sidecar_path = output_path / f"{metadata.original_filename}.xml"
        tree.write(sidecar_path, encoding='utf-8', xml_declaration=True)
        
        return sidecar_path

class CinemaMetadataGUI:
    """Main GUI application class"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Cinema Metadata Pipeline")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize processor
        self.processor = MetadataProcessor()
        
        # Configure style
        self.setup_styles()
        
        # Create main interface
        self.create_widgets()
        
        # Load initial data
        self.load_metadata_list()
    
    def setup_styles(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f0f0f0')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), background='#f0f0f0')
        style.configure('Info.TLabel', font=('Arial', 10), background='#f0f0f0')
        style.configure('Success.TLabel', font=('Arial', 10), foreground='green', background='#f0f0f0')
        style.configure('Error.TLabel', font=('Arial', 10), foreground='red', background='#f0f0f0')
        
        # Configure button styles
        style.configure('Action.TButton', font=('Arial', 10, 'bold'))
        style.configure('Primary.TButton', font=('Arial', 10, 'bold'))
    
    def create_widgets(self):
        """Create the main GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🎬 Cinema Metadata Pipeline", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Left panel - File Processing
        left_frame = ttk.LabelFrame(main_frame, text="File Processing", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # File selection
        ttk.Label(left_frame, text="Select Camera Files:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        file_frame = ttk.Frame(left_frame)
        file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(0, weight=1)
        
        self.file_listbox = tk.Listbox(file_frame, height=6, selectmode=tk.MULTIPLE)
        self.file_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        scrollbar = ttk.Scrollbar(file_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.file_listbox.configure(yscrollcommand=scrollbar.set)
        
        # File buttons
        file_buttons = ttk.Frame(left_frame)
        file_buttons.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(file_buttons, text="📁 Add Files", command=self.add_files, style='Action.TButton').grid(row=0, column=0, padx=(0, 5))
        ttk.Button(file_buttons, text="🗑️ Remove Selected", command=self.remove_files, style='Action.TButton').grid(row=0, column=1, padx=(0, 5))
        ttk.Button(file_buttons, text="🧹 Clear All", command=self.clear_files, style='Action.TButton').grid(row=0, column=2)
        
        # Processing options
        options_frame = ttk.LabelFrame(left_frame, text="Processing Options", padding="5")
        options_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Lens system selection
        ttk.Label(options_frame, text="Lens System:", style='Info.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.lens_system = tk.StringVar(value="none")
        lens_frame = ttk.Frame(options_frame)
        lens_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Radiobutton(lens_frame, text="None", variable=self.lens_system, value="none").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Radiobutton(lens_frame, text="Cooke /i", variable=self.lens_system, value="cooke_i").grid(row=0, column=1, sticky=tk.W, padx=(0, 10))
        ttk.Radiobutton(lens_frame, text="Zeiss XD", variable=self.lens_system, value="zeiss_xd").grid(row=0, column=2, sticky=tk.W)
        
        # Project name
        ttk.Label(options_frame, text="Project Name:", style='Info.TLabel').grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.project_name = tk.StringVar(value="Default Project")
        ttk.Entry(options_frame, textvariable=self.project_name, width=30).grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Process button
        self.process_button = ttk.Button(left_frame, text="🚀 Process Files", command=self.process_files, style='Primary.TButton')
        self.process_button.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(left_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Status label
        self.status_label = ttk.Label(left_frame, text="Ready to process files", style='Info.TLabel')
        self.status_label.grid(row=6, column=0, sticky=tk.W, pady=(5, 0))
        
        # Right panel - Metadata Library
        right_frame = ttk.LabelFrame(main_frame, text="Metadata Library", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        
        # Search and controls
        controls_frame = ttk.Frame(right_frame)
        controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        controls_frame.columnconfigure(0, weight=1)
        
        ttk.Label(controls_frame, text="Search Files:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        search_frame = ttk.Frame(controls_frame)
        search_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(0, weight=1)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_metadata)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(search_frame, text="🔍", command=self.filter_metadata, style='Action.TButton').grid(row=0, column=1)
        
        # Metadata list
        self.metadata_tree = ttk.Treeview(right_frame, columns=('filename', 'camera', 'lens', 'size', 'date'), show='headings', height=15)
        self.metadata_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Configure columns
        self.metadata_tree.heading('filename', text='Filename')
        self.metadata_tree.heading('camera', text='Camera')
        self.metadata_tree.heading('lens', text='Lens')
        self.metadata_tree.heading('size', text='Size')
        self.metadata_tree.heading('date', text='Date')
        
        self.metadata_tree.column('filename', width=200)
        self.metadata_tree.column('camera', width=120)
        self.metadata_tree.column('lens', width=120)
        self.metadata_tree.column('size', width=80)
        self.metadata_tree.column('date', width=120)
        
        # Metadata buttons
        metadata_buttons = ttk.Frame(right_frame)
        metadata_buttons.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(metadata_buttons, text="👁️ View Details", command=self.view_metadata, style='Action.TButton').grid(row=0, column=0, padx=(0, 5))
        ttk.Button(metadata_buttons, text="💾 Download Sidecar", command=self.download_sidecar, style='Action.TButton').grid(row=0, column=1, padx=(0, 5))
        ttk.Button(metadata_buttons, text="🗑️ Delete", command=self.delete_metadata, style='Action.TButton').grid(row=0, column=2, padx=(0, 5))
        ttk.Button(metadata_buttons, text="🔄 Refresh", command=self.load_metadata_list, style='Action.TButton').grid(row=0, column=3)
        
        # Bottom panel - Log
        log_frame = ttk.LabelFrame(main_frame, text="Processing Log", padding="5")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Menu bar
        self.create_menu()
    
    def create_menu(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Add Files...", command=self.add_files)
        file_menu.add_separator()
        file_menu.add_command(label="Export Metadata...", command=self.export_metadata)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Open Web Interface", command=self.open_web_interface)
        tools_menu.add_command(label="Clear All Data", command=self.clear_all_data)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def log_message(self, message, level="INFO"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def add_files(self):
        """Add files to processing list"""
        filetypes = [
            ("Camera Files", "*.mxf *.ari *.arx *.r3d *.mov *.mp4"),
            ("MXF Files", "*.mxf"),
            ("ARRI Files", "*.ari *.arx"),
            ("RED Files", "*.r3d"),
            ("All Files", "*.*")
        ]
        
        files = filedialog.askopenfilenames(
            title="Select Camera Files",
            filetypes=filetypes
        )
        
        for file_path in files:
            if file_path not in self.file_listbox.get(0, tk.END):
                self.file_listbox.insert(tk.END, file_path)
                self.log_message(f"Added file: {os.path.basename(file_path)}")
    
    def remove_files(self):
        """Remove selected files from list"""
        selected = self.file_listbox.curselection()
        for index in reversed(selected):
            file_path = self.file_listbox.get(index)
            self.file_listbox.delete(index)
            self.log_message(f"Removed file: {os.path.basename(file_path)}")
    
    def clear_files(self):
        """Clear all files from list"""
        self.file_listbox.delete(0, tk.END)
        self.log_message("Cleared all files from processing list")
    
    def process_files(self):
        """Process selected files in a separate thread"""
        files = list(self.file_listbox.get(0, tk.END))
        if not files:
            messagebox.showwarning("No Files", "Please select files to process.")
            return
        
        # Disable process button and start progress
        self.process_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Processing files...", style='Info.TLabel')
        
        # Start processing in separate thread
        thread = threading.Thread(target=self._process_files_thread, args=(files,))
        thread.daemon = True
        thread.start()
    
    def _process_files_thread(self, files):
        """Process files in background thread"""
        try:
            lens_system = self.lens_system.get()
            project_name = self.project_name.get()
            
            for i, file_path in enumerate(files):
                try:
                    self.log_message(f"Processing: {os.path.basename(file_path)}")
                    
                    # Extract metadata
                    metadata = self.processor.extract_metadata(Path(file_path), lens_system)
                    
                    # Create sidecar
                    sidecar_path = self.processor.create_sidecar(metadata, Path('sidecars'))
                    
                    # Add to metadata list
                    self.processor.metadata_list.append(metadata)
                    
                    self.log_message(f"✓ Processed: {metadata.original_filename}")
                    
                except Exception as e:
                    self.log_message(f"✗ Error processing {os.path.basename(file_path)}: {str(e)}", "ERROR")
            
            # Update UI in main thread
            self.root.after(0, self._processing_complete)
            
        except Exception as e:
            self.root.after(0, lambda: self._processing_error(str(e)))
    
    def _processing_complete(self):
        """Called when processing is complete"""
        self.progress.stop()
        self.process_button.config(state='normal')
        self.status_label.config(text="Processing complete!", style='Success.TLabel')
        self.load_metadata_list()
        self.log_message("All files processed successfully!")
    
    def _processing_error(self, error_msg):
        """Called when processing encounters an error"""
        self.progress.stop()
        self.process_button.config(state='normal')
        self.status_label.config(text="Processing failed!", style='Error.TLabel')
        self.log_message(f"Processing failed: {error_msg}", "ERROR")
    
    def load_metadata_list(self):
        """Load metadata into the tree view"""
        # Clear existing items
        for item in self.metadata_tree.get_children():
            self.metadata_tree.delete(item)
        
        # Add metadata items
        for metadata in self.processor.metadata_list:
            lens_info = metadata.lens_meta.lens_model if metadata.lens_meta else "No Lens Data"
            file_size = self.format_file_size(metadata.file_size)
            date_str = datetime.fromisoformat(metadata.creation_time).strftime("%Y-%m-%d %H:%M")
            
            self.metadata_tree.insert('', 'end', values=(
                metadata.original_filename,
                metadata.camera_meta.camera_model,
                lens_info,
                file_size,
                date_str
            ), tags=(metadata.file_id,))
    
    def filter_metadata(self, *args):
        """Filter metadata based on search term"""
        search_term = self.search_var.get().lower()
        
        # Clear existing items
        for item in self.metadata_tree.get_children():
            self.metadata_tree.delete(item)
        
        # Add filtered items
        for metadata in self.processor.metadata_list:
            if search_term in metadata.original_filename.lower() or search_term in metadata.camera_meta.camera_model.lower():
                lens_info = metadata.lens_meta.lens_model if metadata.lens_meta else "No Lens Data"
                file_size = self.format_file_size(metadata.file_size)
                date_str = datetime.fromisoformat(metadata.creation_time).strftime("%Y-%m-%d %H:%M")
                
                self.metadata_tree.insert('', 'end', values=(
                    metadata.original_filename,
                    metadata.camera_meta.camera_model,
                    lens_info,
                    file_size,
                    date_str
                ), tags=(metadata.file_id,))
    
    def view_metadata(self):
        """View detailed metadata for selected item"""
        selected = self.metadata_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a metadata entry to view.")
            return
        
        # Get metadata for selected item
        item = self.metadata_tree.item(selected[0])
        file_id = item['tags'][0]
        
        metadata = None
        for m in self.processor.metadata_list:
            if m.file_id == file_id:
                metadata = m
                break
        
        if not metadata:
            messagebox.showerror("Error", "Metadata not found.")
            return
        
        # Create detail window
        self.show_metadata_details(metadata)
    
    def show_metadata_details(self, metadata):
        """Show detailed metadata in a new window"""
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"Metadata Details - {metadata.original_filename}")
        detail_window.geometry("600x500")
        
        # Create notebook for tabs
        notebook = ttk.Notebook(detail_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # File info tab
        file_frame = ttk.Frame(notebook)
        notebook.add(file_frame, text="File Information")
        
        file_text = scrolledtext.ScrolledText(file_frame, wrap=tk.WORD)
        file_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        file_info = f"""Filename: {metadata.original_filename}
File ID: {metadata.file_id}
File Hash: {metadata.file_hash}
File Size: {self.format_file_size(metadata.file_size)}
Creation Time: {metadata.creation_time}
Project: {getattr(metadata, 'project_name', 'Unknown')}
"""
        file_text.insert(tk.END, file_info)
        file_text.config(state=tk.DISABLED)
        
        # Camera info tab
        camera_frame = ttk.Frame(notebook)
        notebook.add(camera_frame, text="Camera Information")
        
        camera_text = scrolledtext.ScrolledText(camera_frame, wrap=tk.WORD)
        camera_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        camera_info = f"""Model: {metadata.camera_meta.camera_model}
Serial: {metadata.camera_meta.camera_serial}
Firmware: {metadata.camera_meta.firmware_version}
Sensor Mode: {metadata.camera_meta.sensor_mode}
Recording Format: {metadata.camera_meta.recording_format}
Frame Rate: {metadata.camera_meta.frame_rate} fps
Resolution: {metadata.camera_meta.resolution}
Color Space: {metadata.camera_meta.color_space}
Gamma: {metadata.camera_meta.gamma}
White Balance: {metadata.camera_meta.white_balance}K
ISO: {metadata.camera_meta.iso}
Shutter Angle: {metadata.camera_meta.shutter_angle}°
Timecode: {metadata.camera_meta.timecode}
Date Recorded: {metadata.camera_meta.date_recorded}
"""
        camera_text.insert(tk.END, camera_info)
        camera_text.config(state=tk.DISABLED)
        
        # Lens info tab
        lens_frame = ttk.Frame(notebook)
        notebook.add(lens_frame, text="Lens Information")
        
        lens_text = scrolledtext.ScrolledText(lens_frame, wrap=tk.WORD)
        lens_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        if metadata.lens_meta:
            lens_info = f"""Model: {metadata.lens_meta.lens_model}
Serial: {metadata.lens_meta.serial_number}
Focal Length: {metadata.lens_meta.focal_length}mm
Aperture: f/{metadata.lens_meta.aperture}
Focus Distance: {metadata.lens_meta.focus_distance}m
System Type: {metadata.lens_meta.system_type}
"""
            if metadata.lens_meta.zoom_position is not None:
                lens_info += f"Zoom Position: {metadata.lens_meta.zoom_position}\n"
            if metadata.lens_meta.iris_position is not None:
                lens_info += f"Iris Position: {metadata.lens_meta.iris_position}\n"
            if metadata.lens_meta.focus_position is not None:
                lens_info += f"Focus Position: {metadata.lens_meta.focus_position}\n"
        else:
            lens_info = "No lens metadata available"
        
        lens_text.insert(tk.END, lens_info)
        lens_text.config(state=tk.DISABLED)
    
    def download_sidecar(self):
        """Download sidecar file for selected metadata"""
        selected = self.metadata_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a metadata entry to download.")
            return
        
        # Get metadata for selected item
        item = self.metadata_tree.item(selected[0])
        file_id = item['tags'][0]
        
        metadata = None
        for m in self.processor.metadata_list:
            if m.file_id == file_id:
                metadata = m
                break
        
        if not metadata:
            messagebox.showerror("Error", "Metadata not found.")
            return
        
        # Ask user where to save
        filename = f"{metadata.original_filename}.xml"
        file_path = filedialog.asksaveasfilename(
            title="Save Sidecar File",
            defaultextension=".xml",
            filetypes=[("XML Files", "*.xml"), ("All Files", "*.*")],
            initialvalue=filename
        )
        
        if file_path:
            try:
                # Copy sidecar file
                sidecar_path = Path('sidecars') / filename
                if sidecar_path.exists():
                    import shutil
                    shutil.copy2(sidecar_path, file_path)
                    messagebox.showinfo("Success", f"Sidecar file saved to:\n{file_path}")
                    self.log_message(f"Downloaded sidecar: {filename}")
                else:
                    messagebox.showerror("Error", "Sidecar file not found.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save sidecar file:\n{str(e)}")
    
    def delete_metadata(self):
        """Delete selected metadata"""
        selected = self.metadata_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a metadata entry to delete.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected metadata?"):
            # Get metadata for selected item
            item = self.metadata_tree.item(selected[0])
            file_id = item['tags'][0]
            
            # Remove from list
            self.processor.metadata_list = [m for m in self.processor.metadata_list if m.file_id != file_id]
            
            # Refresh display
            self.load_metadata_list()
            self.log_message(f"Deleted metadata: {item['values'][0]}")
    
    def export_metadata(self):
        """Export all metadata to JSON file"""
        if not self.processor.metadata_list:
            messagebox.showwarning("No Data", "No metadata to export.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Metadata",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialvalue="metadata_export.json"
        )
        
        if file_path:
            try:
                # Convert metadata to serializable format
                export_data = []
                for metadata in self.processor.metadata_list:
                    metadata_dict = {
                        'file_id': metadata.file_id,
                        'original_filename': metadata.original_filename,
                        'file_hash': metadata.file_hash,
                        'file_size': metadata.file_size,
                        'creation_time': metadata.creation_time,
                        'camera_meta': asdict(metadata.camera_meta),
                        'lens_meta': asdict(metadata.lens_meta) if metadata.lens_meta else None
                    }
                    export_data.append(metadata_dict)
                
                # Save to file
                with open(file_path, 'w') as f:
                    json.dump(export_data, f, indent=2)
                
                messagebox.showinfo("Success", f"Metadata exported to:\n{file_path}")
                self.log_message(f"Exported metadata to: {file_path}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export metadata:\n{str(e)}")
    
    def open_web_interface(self):
        """Open web interface in browser"""
        try:
            # Start web server in background
            import subprocess
            import sys
            
            # Use a different port to avoid conflicts
            port = 5001
            subprocess.Popen([sys.executable, "simple_app.py", "--port", str(port)])
            
            # Wait a moment for server to start
            import time
            time.sleep(2)
            
            # Open browser
            webbrowser.open(f"http://localhost:{port}")
            self.log_message(f"Opened web interface at http://localhost:{port}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open web interface:\n{str(e)}")
    
    def clear_all_data(self):
        """Clear all metadata and files"""
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to clear all data? This cannot be undone."):
            self.processor.metadata_list.clear()
            self.load_metadata_list()
            self.log_text.delete(1.0, tk.END)
            self.log_message("Cleared all data")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Cinema Metadata Pipeline v1.0.0

A comprehensive tool for processing cinema camera metadata.

Features:
• Multi-format camera file support (MXF, ARRI, RED)
• Lens metadata integration (Cooke /i, Zeiss XD)
• XML sidecar file generation
• Modern desktop GUI interface
• Web interface integration
• Metadata export and management

Built with Python and tkinter."""
        
        messagebox.showinfo("About Cinema Metadata Pipeline", about_text)
    
    def format_file_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = CinemaMetadataGUI(root)
    
    # Center window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    # Start the application
    root.mainloop()

if __name__ == "__main__":
    main()
