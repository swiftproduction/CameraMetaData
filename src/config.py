#!/usr/bin/env python3
"""
Configuration management for Cinema Metadata Pipeline
Handles environment variables and application settings
"""

import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration class"""
    
    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Database configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///metadata.db')
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'metadata.db')
    
    # File upload configuration
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 500 * 1024 * 1024))  # 500MB
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    SIDECAR_FOLDER = os.getenv('SIDECAR_FOLDER', 'sidecars')
    TEMP_FOLDER = os.getenv('TEMP_FOLDER', 'temp')
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        'mxf', 'ari', 'arx', 'r3d', 'mov', 'mp4', 'xml',
        'mts', 'm2ts', 'avi', 'mkv', 'prores', 'dnxhd'
    }
    
    # Lens system configuration
    COOKE_I_SERIAL_PORT = os.getenv('COOKE_I_SERIAL_PORT', '/dev/ttyUSB0')
    ZEISS_XD_ENABLED = os.getenv('ZEISS_XD_ENABLED', 'True').lower() == 'true'
    
    # SilverStack configuration
    SILVERSTACK_PATH = os.getenv('SILVERSTACK_PATH', '/Applications/SilverStack')
    SILVERSTACK_PROJECTS_PATH = os.getenv('SILVERSTACK_PROJECTS_PATH', 'Projects')
    
    # Storage server configuration
    DEFAULT_STORAGE_TYPE = os.getenv('DEFAULT_STORAGE_TYPE', 'sns')
    DEFAULT_SNS_HOST = os.getenv('DEFAULT_SNS_HOST', 'sns.studio.local')
    DEFAULT_SNS_PORT = int(os.getenv('DEFAULT_SNS_PORT', 80))
    DEFAULT_SNS_USERNAME = os.getenv('DEFAULT_SNS_USERNAME', 'admin')
    DEFAULT_SNS_PASSWORD = os.getenv('DEFAULT_SNS_PASSWORD', '')
    
    # Logging configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')
    LOG_MAX_SIZE = int(os.getenv('LOG_MAX_SIZE', 10 * 1024 * 1024))  # 10MB
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', 5))
    
    # Security configuration
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 3600))  # 1 hour
    API_RATE_LIMIT = os.getenv('API_RATE_LIMIT', '100 per hour')
    
    # Processing configuration
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 10))
    PROCESSING_TIMEOUT = int(os.getenv('PROCESSING_TIMEOUT', 300))  # 5 minutes
    MAX_CONCURRENT_UPLOADS = int(os.getenv('MAX_CONCURRENT_UPLOADS', 5))
    
    # Metadata extraction configuration
    EXTRACT_THUMBNAILS = os.getenv('EXTRACT_THUMBNAILS', 'True').lower() == 'true'
    THUMBNAIL_SIZE = (int(os.getenv('THUMBNAIL_WIDTH', 320)), int(os.getenv('THUMBNAIL_HEIGHT', 240)))
    THUMBNAIL_FORMAT = os.getenv('THUMBNAIL_FORMAT', 'JPEG')
    THUMBNAIL_QUALITY = int(os.getenv('THUMBNAIL_QUALITY', 85))
    
    # File validation configuration
    MIN_FILE_SIZE = int(os.getenv('MIN_FILE_SIZE', 1024))  # 1KB
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 100 * 1024 * 1024 * 1024))  # 100GB
    
    # Cleanup configuration
    TEMP_FILE_CLEANUP_HOURS = int(os.getenv('TEMP_FILE_CLEANUP_HOURS', 24))
    OLD_METADATA_CLEANUP_DAYS = int(os.getenv('OLD_METADATA_CLEANUP_DAYS', 90))
    
    @classmethod
    def get_storage_config(cls, storage_type: str = None) -> Dict[str, Any]:
        """Get storage configuration for a specific type"""
        storage_type = storage_type or cls.DEFAULT_STORAGE_TYPE
        
        if storage_type == 'sns':
            return {
                'type': 'sns',
                'params': {
                    'host': cls.DEFAULT_SNS_HOST,
                    'port': cls.DEFAULT_SNS_PORT,
                    'username': cls.DEFAULT_SNS_USERNAME,
                    'password': cls.DEFAULT_SNS_PASSWORD
                }
            }
        elif storage_type == 'elements':
            return {
                'type': 'elements',
                'params': {
                    'host': os.getenv('ELEMENTS_HOST', 'elements.studio.local'),
                    'port': int(os.getenv('ELEMENTS_PORT', 80)),
                    'username': os.getenv('ELEMENTS_USERNAME', 'admin'),
                    'password': os.getenv('ELEMENTS_PASSWORD', '')
                }
            }
        else:
            raise ValueError(f"Unsupported storage type: {storage_type}")
    
    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure all required directories exist"""
        directories = [
            cls.UPLOAD_FOLDER,
            cls.SIDECAR_FOLDER,
            cls.TEMP_FOLDER,
            'logs',
            'static',
            'templates'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """Validate configuration and return any issues"""
        issues = []
        warnings = []
        
        # Check required directories
        try:
            cls.ensure_directories()
        except Exception as e:
            issues.append(f"Failed to create directories: {e}")
        
        # Check file size limits
        if cls.MAX_FILE_SIZE > cls.MAX_CONTENT_LENGTH:
            warnings.append("MAX_FILE_SIZE is larger than MAX_CONTENT_LENGTH")
        
        # Check SilverStack path
        if not Path(cls.SILVERSTACK_PATH).exists():
            warnings.append(f"SilverStack path does not exist: {cls.SILVERSTACK_PATH}")
        
        # Check log level
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if cls.LOG_LEVEL not in valid_log_levels:
            issues.append(f"Invalid LOG_LEVEL: {cls.LOG_LEVEL}. Must be one of {valid_log_levels}")
        
        # Check thumbnail configuration
        if cls.THUMBNAIL_QUALITY < 1 or cls.THUMBNAIL_QUALITY > 100:
            issues.append(f"THUMBNAIL_QUALITY must be between 1 and 100, got {cls.THUMBNAIL_QUALITY}")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'warnings': warnings
        }
    
    @classmethod
    def get_config_summary(cls) -> Dict[str, Any]:
        """Get a summary of current configuration"""
        return {
            'debug': cls.DEBUG,
            'host': cls.HOST,
            'port': cls.PORT,
            'database_path': cls.DATABASE_PATH,
            'upload_folder': cls.UPLOAD_FOLDER,
            'sidecar_folder': cls.SIDECAR_FOLDER,
            'max_file_size_mb': cls.MAX_FILE_SIZE // (1024 * 1024),
            'allowed_extensions': list(cls.ALLOWED_EXTENSIONS),
            'log_level': cls.LOG_LEVEL,
            'storage_type': cls.DEFAULT_STORAGE_TYPE,
            'silverstack_path': cls.SILVERSTACK_PATH
        }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    SECRET_KEY = 'dev-secret-key-not-for-production'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'INFO'
    # SECRET_KEY should be set via environment variable in production


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_PATH = 'test_metadata.db'
    UPLOAD_FOLDER = 'test_uploads'
    SIDECAR_FOLDER = 'test_sidecars'
    TEMP_FOLDER = 'test_temp'


# Configuration mapping
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': Config
}


def get_config(config_name: str = None) -> Config:
    """Get configuration class based on environment"""
    config_name = config_name or os.getenv('FLASK_ENV', 'default')
    return config_map.get(config_name, Config)
