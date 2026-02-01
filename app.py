#!/usr/bin/env python3
"""
Cinema Metadata Pipeline Application
Web interface for handling metadata flow from camera capture through server ingestion
Supports Cook/i, Zeiss XD lens data, Pomfort SilverStack, and enterprise storage
"""

import os
import sys
import logging
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, flash
from flask_cors import CORS
from werkzeug.utils import secure_filename
import json
from datetime import datetime
import uuid

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.metadata_pipeline import MetadataPipeline
from src.database import DatabaseManager
from src.config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize database
db_manager = DatabaseManager()

# Initialize metadata pipeline
pipeline = MetadataPipeline()

# Ensure required directories exist
os.makedirs('uploads', exist_ok=True)
os.makedirs('sidecars', exist_ok=True)
os.makedirs('logs', exist_ok=True)
os.makedirs('temp', exist_ok=True)

ALLOWED_EXTENSIONS = {'mxf', 'ari', 'r3d', 'mov', 'mp4', 'xml'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main application interface"""
    return render_template('index.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'python_version': sys.version,
        'database_status': db_manager.test_connection()
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'File type not allowed'}), 400
        
        # Get form data
        lens_system = request.form.get('lens_system', 'none')
        project_name = request.form.get('project_name', 'default')
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = Path('uploads') / unique_filename
        file.save(str(file_path))
        
        logger.info(f"Processing file: {filename} with lens system: {lens_system}")
        
        # Process file through metadata pipeline
        output_dir = Path('sidecars')
        metadata, sidecar_path = pipeline.process_file(
            file_path, 
            output_dir, 
            lens_system=lens_system if lens_system != 'none' else None
        )
        
        # Store metadata in database
        db_manager.store_metadata(metadata)
        
        return jsonify({
            'success': True,
            'message': 'File processed successfully',
            'metadata_id': metadata.file_id,
            'sidecar_path': str(sidecar_path),
            'metadata': {
                'filename': metadata.original_filename,
                'camera_model': metadata.camera_meta.camera_model,
                'lens_model': metadata.lens_meta.lens_model if metadata.lens_meta else None,
                'file_size': metadata.file_size,
                'file_hash': metadata.file_hash
            }
        })
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/metadata/<metadata_id>')
def get_metadata(metadata_id):
    """Get metadata by ID"""
    try:
        metadata = db_manager.get_metadata(metadata_id)
        if not metadata:
            return jsonify({'success': False, 'error': 'Metadata not found'}), 404
        
        return jsonify({
            'success': True,
            'metadata': {
                'file_id': metadata.file_id,
                'original_filename': metadata.original_filename,
                'file_hash': metadata.file_hash,
                'file_size': metadata.file_size,
                'creation_time': metadata.creation_time,
                'camera_meta': {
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
                },
                'lens_meta': {
                    'lens_model': metadata.lens_meta.lens_model,
                    'serial_number': metadata.lens_meta.serial_number,
                    'focal_length': metadata.lens_meta.focal_length,
                    'aperture': metadata.lens_meta.aperture,
                    'focus_distance': metadata.lens_meta.focus_distance,
                    'system_type': metadata.lens_meta.system_type
                } if metadata.lens_meta else None
            }
        })
        
    except Exception as e:
        logger.error(f"Error retrieving metadata: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/metadata')
def list_metadata():
    """List all metadata entries"""
    try:
        metadata_list = db_manager.list_metadata()
        return jsonify({
            'success': True,
            'metadata': metadata_list
        })
        
    except Exception as e:
        logger.error(f"Error listing metadata: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/sidecar/<metadata_id>')
def download_sidecar(metadata_id):
    """Download sidecar file for metadata"""
    try:
        metadata = db_manager.get_metadata(metadata_id)
        if not metadata:
            return jsonify({'success': False, 'error': 'Metadata not found'}), 404
        
        sidecar_path = Path('sidecars') / f"{metadata.original_filename}.xml"
        if not sidecar_path.exists():
            return jsonify({'success': False, 'error': 'Sidecar file not found'}), 404
        
        return send_file(str(sidecar_path), as_attachment=True)
        
    except Exception as e:
        logger.error(f"Error downloading sidecar: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/storage/connect', methods=['POST'])
def connect_storage():
    """Test connection to storage server"""
    try:
        data = request.get_json()
        storage_config = {
            'type': data.get('type', 'sns'),
            'params': {
                'host': data.get('host'),
                'username': data.get('username'),
                'password': data.get('password'),
                'port': data.get('port', 80)
            }
        }
        
        # Test storage connection
        success = pipeline.test_storage_connection(storage_config)
        
        return jsonify({
            'success': success,
            'message': 'Storage connection successful' if success else 'Storage connection failed'
        })
        
    except Exception as e:
        logger.error(f"Error testing storage connection: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/storage/ingest', methods=['POST'])
def ingest_to_storage():
    """Ingest metadata to storage server"""
    try:
        data = request.get_json()
        metadata_id = data.get('metadata_id')
        storage_config = data.get('storage_config')
        
        if not metadata_id or not storage_config:
            return jsonify({'success': False, 'error': 'Missing required parameters'}), 400
        
        metadata = db_manager.get_metadata(metadata_id)
        if not metadata:
            return jsonify({'success': False, 'error': 'Metadata not found'}), 404
        
        sidecar_path = Path('sidecars') / f"{metadata.original_filename}.xml"
        if not sidecar_path.exists():
            return jsonify({'success': False, 'error': 'Sidecar file not found'}), 404
        
        success = pipeline.ingest_to_storage(metadata, sidecar_path, storage_config)
        
        return jsonify({
            'success': success,
            'message': 'Metadata ingested successfully' if success else 'Failed to ingest metadata'
        })
        
    except Exception as e:
        logger.error(f"Error ingesting to storage: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/silverstack/connect', methods=['POST'])
def connect_silverstack():
    """Connect to SilverStack project"""
    try:
        data = request.get_json()
        project_path = data.get('project_path')
        project_name = data.get('project_name')
        
        if not project_path or not project_name:
            return jsonify({'success': False, 'error': 'Missing project path or name'}), 400
        
        success = pipeline.test_silverstack_connection(Path(project_path), project_name)
        
        return jsonify({
            'success': success,
            'message': 'SilverStack connection successful' if success else 'SilverStack connection failed'
        })
        
    except Exception as e:
        logger.error(f"Error testing SilverStack connection: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/silverstack/integrate', methods=['POST'])
def integrate_silverstack():
    """Integrate metadata with SilverStack project"""
    try:
        data = request.get_json()
        metadata_id = data.get('metadata_id')
        project_path = data.get('project_path')
        project_name = data.get('project_name')
        
        if not all([metadata_id, project_path, project_name]):
            return jsonify({'success': False, 'error': 'Missing required parameters'}), 400
        
        metadata = db_manager.get_metadata(metadata_id)
        if not metadata:
            return jsonify({'success': False, 'error': 'Metadata not found'}), 404
        
        success = pipeline.integrate_with_silverstack(Path(project_path), project_name, metadata)
        
        return jsonify({
            'success': success,
            'message': 'Metadata integrated with SilverStack successfully' if success else 'Failed to integrate with SilverStack'
        })
        
    except Exception as e:
        logger.error(f"Error integrating with SilverStack: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database tables
    db_manager.init_database()
    
    # Start the application
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting Cinema Metadata Pipeline on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
