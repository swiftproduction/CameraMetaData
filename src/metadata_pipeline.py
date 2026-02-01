#!/usr/bin/env python3
"""
Cinema Metadata Pipeline Application
Handles metadata flow from camera capture through server ingestion
Supports Cook/i, Zeiss XD lens data, Pomfort SilverStack, and enterprise storage
"""

import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
import hashlib
import sqlite3
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import uuid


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
    system_type: str = "unknown"  # "cooke_i" or "zeiss_xd"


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


class MetadataExtractor:
    """Extracts metadata from various camera file formats"""
    
    def extract_from_mxf(self, file_path: Path) -> FileMetadata:
        """Extract metadata from MXF files (Sony, Panasonic, etc.)"""
        # Placeholder - would integrate with libraries like pymxf or ffprobe
        file_hash = self._calculate_file_hash(file_path)
        
        # Mock metadata extraction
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
        
        return FileMetadata(
            file_id=str(uuid.uuid4()),
            original_filename=file_path.name,
            file_hash=file_hash,
            file_size=file_path.stat().st_size,
            creation_time=datetime.now().isoformat(),
            camera_meta=camera_meta
        )
    
    def extract_from_arri_format(self, file_path: Path) -> FileMetadata:
        """Extract metadata from ARRI formats (.ari, .mxf)"""
        # Would integrate with ARRI SDK or metadata tools
        file_hash = self._calculate_file_hash(file_path)
        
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
        
        return FileMetadata(
            file_id=str(uuid.uuid4()),
            original_filename=file_path.name,
            file_hash=file_hash,
            file_size=file_path.stat().st_size,
            creation_time=datetime.now().isoformat(),
            camera_meta=camera_meta
        )
    
    def extract_from_red_format(self, file_path: Path) -> FileMetadata:
        """Extract metadata from RED R3D files"""
        # Would integrate with RED SDK
        file_hash = self._calculate_file_hash(file_path)
        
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
        
        return FileMetadata(
            file_id=str(uuid.uuid4()),
            original_filename=file_path.name,
            file_hash=file_hash,
            file_size=file_path.stat().st_size,
            creation_time=datetime.now().isoformat(),
            camera_meta=camera_meta
        )
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash of file for integrity verification"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()


class CookeiLensInterface:
    """Interface for Cook/i lens metadata system"""
    
    def __init__(self, serial_port: str = "/dev/ttyUSB0"):
        self.serial_port = serial_port
        self.connected = False
    
    def connect(self) -> bool:
        """Connect to Cook/i system"""
        # Would implement serial connection to Cook/i system
        print(f"Connecting to Cook/i system on {self.serial_port}")
        self.connected = True
        return self.connected
    
    def get_lens_data(self) -> Optional[LensMetadata]:
        """Get current lens metadata from Cook/i system"""
        if not self.connected:
            return None
        
        # Mock data - would parse actual Cook/i protocol
        return LensMetadata(
            lens_model="Cooke S7/i 25mm",
            serial_number="CS7-001234",
            focal_length=25.0,
            aperture=2.8,
            focus_distance=1.2,
            focus_position=512,
            iris_position=256,
            system_type="cooke_i"
        )


class ZeissXDInterface:
    """Interface for Zeiss eXtended Data system"""
    
    def __init__(self):
        self.connected = False
    
    def connect(self) -> bool:
        """Connect to Zeiss XD system"""
        # Would implement Zeiss XD protocol connection
        print("Connecting to Zeiss XD system")
        self.connected = True
        return self.connected
    
    def get_lens_data(self) -> Optional[LensMetadata]:
        """Get current lens metadata from Zeiss XD system"""
        if not self.connected:
            return None
        
        # Mock data - would parse actual Zeiss XD data
        return LensMetadata(
            lens_model="Zeiss CP.3 50mm",
            serial_number="ZX-789012",
            focal_length=50.0,
            aperture=2.1,
            focus_distance=2.5,
            zoom_position=None,  # Prime lens
            system_type="zeiss_xd"
        )


class SidecarManager:
    """Manages XML sidecar files for metadata storage"""
    
    def create_sidecar(self, metadata: FileMetadata, output_path: Path) -> Path:
        """Create XML sidecar file with all metadata"""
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
        
        # Custom metadata
        if metadata.custom_metadata:
            custom_elem = ET.SubElement(root, "CustomMetadata")
            for key, value in metadata.custom_metadata.items():
                ET.SubElement(custom_elem, key).text = str(value)
        
        # Write XML file
        tree = ET.ElementTree(root)
        sidecar_path = output_path / f"{metadata.original_filename}.xml"
        tree.write(sidecar_path, encoding='utf-8', xml_declaration=True)
        
        return sidecar_path
    
    def read_sidecar(self, sidecar_path: Path) -> Optional[FileMetadata]:
        """Read metadata from XML sidecar file"""
        try:
            tree = ET.parse(sidecar_path)
            root = tree.getroot()
            
            # Extract file metadata
            file_elem = root.find("File")
            file_id = root.get("file_id")
            original_filename = file_elem.find("OriginalFilename").text
            file_hash = file_elem.find("FileHash").text
            file_size = int(file_elem.find("FileSize").text)
            creation_time = file_elem.find("CreationTime").text
            
            # Extract camera metadata
            camera_elem = root.find("Camera")
            camera_data = {}
            for child in camera_elem:
                key = child.tag.lower().replace(' ', '_')
                camera_data[key] = child.text
            
            camera_meta = CameraMetadata(**camera_data)
            
            # Extract lens metadata if present
            lens_meta = None
            lens_elem = root.find("Lens")
            if lens_elem is not None:
                lens_data = {}
                for child in lens_elem:
                    key = child.tag.lower().replace(' ', '_')
                    lens_data[key] = child.text
                lens_meta = LensMetadata(**lens_data)
            
            return FileMetadata(
                file_id=file_id,
                original_filename=original_filename,
                file_hash=file_hash,
                file_size=file_size,
                creation_time=creation_time,
                camera_meta=camera_meta,
                lens_meta=lens_meta
            )
        
        except Exception as e:
            print(f"Error reading sidecar file: {e}")
            return None


class SilverstackIntegration:
    """Integration with Pomfort SilverStack"""
    
    def __init__(self, silverstack_path: Path):
        self.silverstack_path = silverstack_path
        self.project_db = None
    
    def connect_to_project(self, project_name: str) -> bool:
        """Connect to SilverStack project database"""
        # SilverStack uses SQLite databases for project data
        db_path = self.silverstack_path / "Projects" / project_name / "project.db"
        
        if not db_path.exists():
            print(f"SilverStack project not found: {project_name}")
            return False
        
        try:
            self.project_db = sqlite3.connect(str(db_path))
            return True
        except Exception as e:
            print(f"Failed to connect to SilverStack project: {e}")
            return False
    
    def get_clip_metadata(self, clip_name: str) -> Optional[Dict]:
        """Retrieve clip metadata from SilverStack"""
        if not self.project_db:
            return None
        
        cursor = self.project_db.cursor()
        # Query SilverStack database structure (simplified)
        cursor.execute(
            "SELECT * FROM clips WHERE name = ?", (clip_name,)
        )
        result = cursor.fetchone()
        
        if result:
            # Convert to dictionary based on SilverStack schema
            return {"clip_data": result}
        return None
    
    def inject_metadata(self, clip_name: str, metadata: FileMetadata) -> bool:
        """Inject custom metadata into SilverStack project"""
        if not self.project_db:
            return False
        
        try:
            cursor = self.project_db.cursor()
            # Insert/update custom metadata in SilverStack
            metadata_json = json.dumps(asdict(metadata))
            cursor.execute(
                "INSERT OR REPLACE INTO custom_metadata (clip_name, metadata) VALUES (?, ?)",
                (clip_name, metadata_json)
            )
            self.project_db.commit()
            return True
        except Exception as e:
            print(f"Failed to inject metadata: {e}")
            return False


class StorageServerInterface:
    """Interface for enterprise storage solutions"""
    
    def __init__(self, server_type: str, connection_params: Dict):
        self.server_type = server_type  # "sns" or "elements"
        self.connection_params = connection_params
        self.connected = False
    
    def connect(self) -> bool:
        """Connect to storage server"""
        if self.server_type == "sns":
            return self._connect_sns()
        elif self.server_type == "elements":
            return self._connect_elements()
        return False
    
    def _connect_sns(self) -> bool:
        """Connect to Studio Network Solutions storage"""
        # Would implement SNS API connection
        print("Connecting to SNS storage system")
        self.connected = True
        return True
    
    def _connect_elements(self) -> bool:
        """Connect to Elements storage system"""
        # Would implement Elements API connection
        print("Connecting to Elements storage system")
        self.connected = True
        return True
    
    def find_matching_files(self, metadata: FileMetadata) -> List[str]:
        """Find files matching the metadata on storage server"""
        if not self.connected:
            return []
        
        # Search by filename, hash, or other identifying metadata
        # This would use the storage system's search API
        matching_files = [
            f"/storage/project1/{metadata.original_filename}",
            f"/storage/project1/proxies/{metadata.original_filename}.mov"
        ]
        
        return matching_files
    
    def attach_sidecar_to_file(self, file_path: str, sidecar_path: Path) -> bool:
        """Attach sidecar metadata to file on storage server"""
        if not self.connected:
            return False
        
        try:
            # Copy sidecar to server and create association
            server_sidecar_path = f"{file_path}.xml"
            # Would implement actual file copy and metadata association
            print(f"Attaching sidecar {sidecar_path} to {server_sidecar_path}")
            return True
        except Exception as e:
            print(f"Failed to attach sidecar: {e}")
            return False


class MetadataPipeline:
    """Main pipeline orchestrator"""
    
    def __init__(self):
        self.extractor = MetadataExtractor()
        self.sidecar_manager = SidecarManager()
        self.cooke_interface = CookeiLensInterface()
        self.zeiss_interface = ZeissXDInterface()
        
    def process_file(self, file_path: Path, output_dir: Path,
                    lens_system: Optional[str] = None) -> Tuple[FileMetadata, Path]:
        """Process a camera file through the complete metadata pipeline"""
        
        # Determine file type and extract metadata
        file_extension = file_path.suffix.lower()
        
        if file_extension == '.mxf':
            metadata = self.extractor.extract_from_mxf(file_path)
        elif file_extension in ['.ari', '.arx']:
            metadata = self.extractor.extract_from_arri_format(file_path)
        elif file_extension == '.r3d':
            metadata = self.extractor.extract_from_red_format(file_path)
        else:
            # Default to MXF for unknown formats
            metadata = self.extractor.extract_from_mxf(file_path)
        
        # Add lens metadata if available
        if lens_system == "cooke_i" and self.cooke_interface.connect():
            metadata.lens_meta = self.cooke_interface.get_lens_data()
        elif lens_system == "zeiss_xd" and self.zeiss_interface.connect():
            metadata.lens_meta = self.zeiss_interface.get_lens_data()
        
        # Create sidecar file
        sidecar_path = self.sidecar_manager.create_sidecar(metadata, output_dir)
        
        return metadata, sidecar_path
    
    def ingest_to_storage(self, metadata: FileMetadata, sidecar_path: Path,
                         storage_config: Dict) -> bool:
        """Ingest metadata to storage server"""
        
        # Connect to storage system
        storage = StorageServerInterface(
            storage_config["type"], 
            storage_config["params"]
        )
        
        if not storage.connect():
            return False
        
        # Find matching files on server
        matching_files = storage.find_matching_files(metadata)
        
        # Attach sidecar to each matching file
        success = True
        for file_path in matching_files:
            if not storage.attach_sidecar_to_file(file_path, sidecar_path):
                success = False
        
        return success
    
    def integrate_with_silverstack(self, project_path: Path, project_name: str,
                                 metadata: FileMetadata) -> bool:
        """Integrate metadata with SilverStack project"""
        
        silverstack = SilverstackIntegration(project_path)
        
        if not silverstack.connect_to_project(project_name):
            return False
        
        return silverstack.inject_metadata(
            metadata.original_filename, 
            metadata
        )
    
    def test_storage_connection(self, storage_config: Dict) -> bool:
        """Test connection to storage server"""
        try:
            storage = StorageServerInterface(
                storage_config["type"], 
                storage_config["params"]
            )
            return storage.connect()
        except Exception as e:
            print(f"Storage connection test failed: {e}")
            return False
    
    def test_silverstack_connection(self, project_path: Path, project_name: str) -> bool:
        """Test connection to SilverStack project"""
        try:
            silverstack = SilverstackIntegration(project_path)
            return silverstack.connect_to_project(project_name)
        except Exception as e:
            print(f"SilverStack connection test failed: {e}")
            return False


def main():
    """Example usage of the metadata pipeline"""
    
    # Initialize pipeline
    pipeline = MetadataPipeline()
    
    # Process a camera file
    camera_file = Path("/path/to/camera/file.mxf")
    output_dir = Path("/path/to/sidecar/output")
    
    # Process with Cook/i lens data
    metadata, sidecar_path = pipeline.process_file(
        camera_file, 
        output_dir, 
        lens_system="cooke_i"
    )
    
    # Integrate with SilverStack
    silverstack_path = Path("/Applications/SilverStack")
    pipeline.integrate_with_silverstack(
        silverstack_path, 
        "MyProject", 
        metadata
    )
    
    # Ingest to storage server
    storage_config = {
        "type": "sns",
        "params": {
            "host": "192.168.1.100",
            "username": "admin",
            "password": "password"
        }
    }
    
    success = pipeline.ingest_to_storage(
        metadata, 
        sidecar_path, 
        storage_config
    )
    
    print(f"Pipeline processing complete. Success: {success}")
    print(f"Sidecar created: {sidecar_path}")


if __name__ == "__main__":
    main()
