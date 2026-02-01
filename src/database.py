#!/usr/bin/env python3
"""
Database management for Cinema Metadata Pipeline
Handles SQLite database operations for storing and retrieving metadata
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from .metadata_pipeline import FileMetadata, CameraMetadata, LensMetadata

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database operations for metadata storage"""
    
    def __init__(self, db_path: str = "metadata.db"):
        self.db_path = db_path
        self.connection = None
    
    def connect(self) -> bool:
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from the database"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def init_database(self) -> bool:
        """Initialize database tables"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            
            # Create metadata table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS metadata (
                    file_id TEXT PRIMARY KEY,
                    original_filename TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    creation_time TEXT NOT NULL,
                    camera_metadata TEXT NOT NULL,
                    lens_metadata TEXT,
                    custom_metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create processing history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS processing_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id TEXT NOT NULL,
                    operation TEXT NOT NULL,
                    status TEXT NOT NULL,
                    message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES metadata (file_id)
                )
            """)
            
            # Create storage integrations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS storage_integrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id TEXT NOT NULL,
                    storage_type TEXT NOT NULL,
                    storage_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES metadata (file_id)
                )
            """)
            
            # Create SilverStack integrations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS silverstack_integrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id TEXT NOT NULL,
                    project_name TEXT NOT NULL,
                    project_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES metadata (file_id)
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_metadata_filename ON metadata (original_filename)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_metadata_hash ON metadata (file_hash)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_metadata_created ON metadata (created_at)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_file_id ON processing_history (file_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_storage_file_id ON storage_integrations (file_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_silverstack_file_id ON silverstack_integrations (file_id)")
            
            self.connection.commit()
            logger.info("Database initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            return False
        finally:
            self.disconnect()
    
    def store_metadata(self, metadata: FileMetadata) -> bool:
        """Store metadata in the database"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            
            # Convert metadata to JSON strings
            camera_metadata_json = json.dumps({
                'camera_model': metadata.camera_meta.camera_model,
                'camera_serial': metadata.camera_meta.camera_serial,
                'firmware_version': metadata.camera_meta.firmware_version,
                'sensor_mode': metadata.camera_meta.sensor_mode,
                'recording_format': metadata.camera_meta.recording_format,
                'frame_rate': metadata.camera_meta.frame_rate,
                'resolution': metadata.camera_meta.resolution,
                'color_space': metadata.camera_meta.color_space,
                'gamma': metadata.camera_meta.gamma,
                'white_balance': metadata.camera_meta.white_balance,
                'iso': metadata.camera_meta.iso,
                'shutter_angle': metadata.camera_meta.shutter_angle,
                'timecode': metadata.camera_meta.timecode,
                'date_recorded': metadata.camera_meta.date_recorded
            })
            
            lens_metadata_json = None
            if metadata.lens_meta:
                lens_metadata_json = json.dumps({
                    'lens_model': metadata.lens_meta.lens_model,
                    'serial_number': metadata.lens_meta.serial_number,
                    'focal_length': metadata.lens_meta.focal_length,
                    'aperture': metadata.lens_meta.aperture,
                    'focus_distance': metadata.lens_meta.focus_distance,
                    'zoom_position': metadata.lens_meta.zoom_position,
                    'iris_position': metadata.lens_meta.iris_position,
                    'focus_position': metadata.lens_meta.focus_position,
                    'system_type': metadata.lens_meta.system_type
                })
            
            custom_metadata_json = None
            if metadata.custom_metadata:
                custom_metadata_json = json.dumps(metadata.custom_metadata)
            
            # Insert or update metadata
            cursor.execute("""
                INSERT OR REPLACE INTO metadata 
                (file_id, original_filename, file_hash, file_size, creation_time, 
                 camera_metadata, lens_metadata, custom_metadata, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                metadata.file_id,
                metadata.original_filename,
                metadata.file_hash,
                metadata.file_size,
                metadata.creation_time,
                camera_metadata_json,
                lens_metadata_json,
                custom_metadata_json
            ))
            
            self.connection.commit()
            logger.info(f"Metadata stored successfully: {metadata.file_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store metadata: {e}")
            return False
        finally:
            self.disconnect()
    
    def get_metadata(self, file_id: str) -> Optional[FileMetadata]:
        """Retrieve metadata by file ID"""
        try:
            if not self.connect():
                return None
            
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM metadata WHERE file_id = ?", (file_id,))
            row = cursor.fetchone()
            
            if not row:
                return None
            
            # Parse camera metadata
            camera_data = json.loads(row['camera_metadata'])
            camera_meta = CameraMetadata(**camera_data)
            
            # Parse lens metadata if present
            lens_meta = None
            if row['lens_metadata']:
                lens_data = json.loads(row['lens_metadata'])
                lens_meta = LensMetadata(**lens_data)
            
            # Parse custom metadata if present
            custom_metadata = None
            if row['custom_metadata']:
                custom_metadata = json.loads(row['custom_metadata'])
            
            return FileMetadata(
                file_id=row['file_id'],
                original_filename=row['original_filename'],
                file_hash=row['file_hash'],
                file_size=row['file_size'],
                creation_time=row['creation_time'],
                camera_meta=camera_meta,
                lens_meta=lens_meta,
                custom_metadata=custom_metadata
            )
            
        except Exception as e:
            logger.error(f"Failed to retrieve metadata: {e}")
            return None
        finally:
            self.disconnect()
    
    def list_metadata(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """List metadata entries with pagination"""
        try:
            if not self.connect():
                return []
            
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT file_id, original_filename, file_hash, file_size, 
                       creation_time, created_at, updated_at
                FROM metadata 
                ORDER BY created_at DESC 
                LIMIT ? OFFSET ?
            """, (limit, offset))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to list metadata: {e}")
            return []
        finally:
            self.disconnect()
    
    def search_metadata(self, query: str) -> List[Dict[str, Any]]:
        """Search metadata by filename or camera model"""
        try:
            if not self.connect():
                return []
            
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT file_id, original_filename, file_hash, file_size, 
                       creation_time, created_at, updated_at
                FROM metadata 
                WHERE original_filename LIKE ? OR camera_metadata LIKE ?
                ORDER BY created_at DESC
            """, (f"%{query}%", f"%{query}%"))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to search metadata: {e}")
            return []
        finally:
            self.disconnect()
    
    def log_processing_event(self, file_id: str, operation: str, 
                           status: str, message: str = None) -> bool:
        """Log a processing event"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO processing_history 
                (file_id, operation, status, message)
                VALUES (?, ?, ?, ?)
            """, (file_id, operation, status, message))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to log processing event: {e}")
            return False
        finally:
            self.disconnect()
    
    def log_storage_integration(self, file_id: str, storage_type: str, 
                              storage_path: str, status: str) -> bool:
        """Log a storage integration event"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO storage_integrations 
                (file_id, storage_type, storage_path, status)
                VALUES (?, ?, ?, ?)
            """, (file_id, storage_type, storage_path, status))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to log storage integration: {e}")
            return False
        finally:
            self.disconnect()
    
    def log_silverstack_integration(self, file_id: str, project_name: str, 
                                  project_path: str, status: str) -> bool:
        """Log a SilverStack integration event"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO silverstack_integrations 
                (file_id, project_name, project_path, status)
                VALUES (?, ?, ?, ?)
            """, (file_id, project_name, project_path, status))
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to log SilverStack integration: {e}")
            return False
        finally:
            self.disconnect()
    
    def get_processing_history(self, file_id: str) -> List[Dict[str, Any]]:
        """Get processing history for a file"""
        try:
            if not self.connect():
                return []
            
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT operation, status, message, timestamp
                FROM processing_history 
                WHERE file_id = ?
                ORDER BY timestamp DESC
            """, (file_id,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get processing history: {e}")
            return []
        finally:
            self.disconnect()
    
    def get_storage_integrations(self, file_id: str) -> List[Dict[str, Any]]:
        """Get storage integrations for a file"""
        try:
            if not self.connect():
                return []
            
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT storage_type, storage_path, status, timestamp
                FROM storage_integrations 
                WHERE file_id = ?
                ORDER BY timestamp DESC
            """, (file_id,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get storage integrations: {e}")
            return []
        finally:
            self.disconnect()
    
    def get_silverstack_integrations(self, file_id: str) -> List[Dict[str, Any]]:
        """Get SilverStack integrations for a file"""
        try:
            if not self.connect():
                return []
            
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT project_name, project_path, status, timestamp
                FROM silverstack_integrations 
                WHERE file_id = ?
                ORDER BY timestamp DESC
            """, (file_id,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get SilverStack integrations: {e}")
            return []
        finally:
            self.disconnect()
    
    def delete_metadata(self, file_id: str) -> bool:
        """Delete metadata and all related records"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            
            # Delete related records first
            cursor.execute("DELETE FROM processing_history WHERE file_id = ?", (file_id,))
            cursor.execute("DELETE FROM storage_integrations WHERE file_id = ?", (file_id,))
            cursor.execute("DELETE FROM silverstack_integrations WHERE file_id = ?", (file_id,))
            
            # Delete main metadata record
            cursor.execute("DELETE FROM metadata WHERE file_id = ?", (file_id,))
            
            self.connection.commit()
            logger.info(f"Metadata deleted successfully: {file_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete metadata: {e}")
            return False
        finally:
            self.disconnect()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            if not self.connect():
                return {}
            
            cursor = self.connection.cursor()
            
            # Get total metadata count
            cursor.execute("SELECT COUNT(*) as total FROM metadata")
            total_metadata = cursor.fetchone()['total']
            
            # Get recent uploads (last 24 hours)
            cursor.execute("""
                SELECT COUNT(*) as recent FROM metadata 
                WHERE created_at > datetime('now', '-1 day')
            """)
            recent_uploads = cursor.fetchone()['recent']
            
            # Get processing status counts
            cursor.execute("""
                SELECT status, COUNT(*) as count 
                FROM processing_history 
                GROUP BY status
            """)
            processing_stats = {row['status']: row['count'] for row in cursor.fetchall()}
            
            # Get storage integration counts
            cursor.execute("""
                SELECT storage_type, COUNT(*) as count 
                FROM storage_integrations 
                GROUP BY storage_type
            """)
            storage_stats = {row['storage_type']: row['count'] for row in cursor.fetchall()}
            
            return {
                'total_metadata': total_metadata,
                'recent_uploads': recent_uploads,
                'processing_stats': processing_stats,
                'storage_stats': storage_stats
            }
            
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}
        finally:
            self.disconnect()
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            if not self.connect():
                return False
            
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            return result is not None
            
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
        finally:
            self.disconnect()
