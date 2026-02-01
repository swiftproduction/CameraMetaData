#!/usr/bin/env python3
"""
Simple Cinema Metadata Pipeline - Web Interface Demo
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import json
from datetime import datetime
import uuid

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Ensure required directories exist
os.makedirs('uploads', exist_ok=True)
os.makedirs('sidecars', exist_ok=True)
os.makedirs('temp', exist_ok=True)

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
        'message': 'Cinema Metadata Pipeline is running!'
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
        
        # Get form data
        lens_system = request.form.get('lens_system', 'none')
        project_name = request.form.get('project_name', 'default')
        
        # Save uploaded file
        filename = file.filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = os.path.join('uploads', unique_filename)
        file.save(file_path)
        
        # Create mock metadata
        metadata = {
            'file_id': str(uuid.uuid4()),
            'filename': filename,
            'camera_model': 'Sony FX9',
            'lens_model': 'Cooke S7/i 25mm' if lens_system == 'cooke_i' else 'Zeiss CP.3 50mm' if lens_system == 'zeiss_xd' else 'No Lens Data',
            'file_size': os.path.getsize(file_path),
            'file_hash': f"hash_{timestamp}",
            'project_name': project_name,
            'lens_system': lens_system,
            'processed_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'message': 'File processed successfully!',
            'metadata': metadata
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/metadata')
def list_metadata():
    """List all metadata entries"""
    # Mock data for demo
    mock_metadata = [
        {
            'file_id': 'demo-1',
            'original_filename': 'A001_C001_010101.mxf',
            'camera_model': 'Sony FX9',
            'lens_model': 'Cooke S7/i 25mm',
            'file_size': 1024000000,
            'created_at': '2024-01-15 10:30:00'
        },
        {
            'file_id': 'demo-2', 
            'original_filename': 'A001_C002_010102.mxf',
            'camera_model': 'ARRI ALEXA Mini LF',
            'lens_model': 'Zeiss CP.3 50mm',
            'file_size': 2048000000,
            'created_at': '2024-01-15 11:45:00'
        }
    ]
    
    return jsonify({
        'success': True,
        'metadata': mock_metadata
    })

@app.route('/api/storage/connect', methods=['POST'])
def test_storage_connection():
    """Test connection to storage server"""
    data = request.get_json()
    return jsonify({
        'success': True,
        'message': f'Storage connection test successful for {data.get("type", "unknown")} server'
    })

@app.route('/api/silverstack/connect', methods=['POST'])
def test_silverstack_connection():
    """Test connection to SilverStack project"""
    data = request.get_json()
    return jsonify({
        'success': True,
        'message': f'SilverStack connection test successful for project: {data.get("project_name", "unknown")}'
    })

if __name__ == '__main__':
    import sys
    
    # Get port from command line arguments
    port = 5000
    if len(sys.argv) > 1 and sys.argv[1] == '--port':
        try:
            port = int(sys.argv[2])
        except (IndexError, ValueError):
            port = 5000
    
    print("🚀 Starting Cinema Metadata Pipeline Web Interface...")
    print(f"📱 Open your browser and go to: http://localhost:{port}")
    print("🔧 Press Ctrl+C to stop the server")
    
    app.run(host='0.0.0.0', port=port, debug=True)
