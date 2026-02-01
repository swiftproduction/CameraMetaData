# Cinema Metadata Reconnection Tool - CORRECTED Production Installation Guide

## 🎯 Overview
This corrected guide will help you deploy the Cinema Metadata Reconnection Tool in your production environment, supporting both desktop and web-based deployments for DITs, data wranglers, and post-production teams.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Windows 10+, macOS 10.15+, or Linux Ubuntu 18.04+
- **Python**: Version 3.8 or higher
- **Node.js**: Version 16+ (for Electron desktop app)
- **Network**: Access to SNS storage systems
- **Storage**: 2GB free disk space
- **RAM**: 4GB minimum (8GB recommended for large projects)

### Network Requirements
- **SNS Access**: HTTP/HTTPS access to SNS ShareBrowser API (typically port 80/443)
- **SilverStack**: Access to SilverStack project files and XML exports
- **Storage Access**: Read/write permissions on shared storage systems

---

## 🖥️ Installation Method 1: Desktop Application (Recommended for Individual Workstations)

### Step 1: Download and Setup
```bash
# Create project directory
mkdir cinema-metadata-tool
cd cinema-metadata-tool

# Download the application files (replace with actual download URL)
curl -O https://your-server.com/cinema-metadata-tool.zip
unzip cinema-metadata-tool.zip

# Verify file structure
ls -la
# Should include: app.py, requirements.txt, package.json, src/, web/, etc.
```

### Step 2: Install Python Dependencies
```bash
# Create virtual environment
python -m venv metadata-env

# Activate virtual environment
# On Windows:
metadata-env\Scripts\activate
# On macOS/Linux:
source metadata-env/bin/activate

# Install required packages
pip install -r requirements.txt
```

**CORRECTED requirements.txt:**
```
requests>=2.28.0
lxml>=4.9.0
flask>=2.2.0
flask-cors>=3.0.10
python-dotenv>=0.19.0
psutil>=5.9.0
cryptography>=3.4.8
```

### Step 3: Configure Environment
Create `.env` file in the project root:
```env
# Default SNS Configuration
DEFAULT_SNS_HOST=sns.studio.local
DEFAULT_SNS_PORT=80
DEFAULT_SNS_USERNAME=dit_user
DEFAULT_SNS_PASSWORD=your_password_here

# Application Settings
APP_PORT=8080
DEBUG_MODE=False
LOG_LEVEL=INFO

# Storage Paths (adjust for your environment)
SILVERSTACK_PATH=/Applications/SilverStack
REPORTS_OUTPUT=./reports
TEMP_DIRECTORY=./temp

# Security Settings (generate a secure key)
SESSION_SECRET_KEY=your-random-secret-key-here-generate-a-secure-one
API_TIMEOUT=30
MAX_FILE_SIZE_MB=500

# Database (if using SQLite)
DATABASE_URL=sqlite:///metadata_tool.db
```

### Step 4: Create Main Application File
Create `app.py` in the project root:
```python
#!/usr/bin/env python3
"""
Cinema Metadata Reconnection Tool - Desktop Application
"""
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Import your actual metadata processing module here
# from src.sns_metadata_reconnection import SNSMetadataReconnectionPipeline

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
        'python_version': sys.version
    })

@app.route('/api/process', methods=['POST'])
def process_metadata():
    """Process SilverStack metadata"""
    try:
        data = request.get_json()
        logger.info(f"Processing metadata request: {data.get('project_name', 'Unknown')}")
        
        # TODO: Implement actual processing logic
        # pipeline = SNSMetadataReconnectionPipeline(...)
        # results = pipeline.process_silverstack_export_to_sns(...)
        
        return jsonify({
            'success': True,
            'message': 'Processing completed',
            'results': {'placeholder': 'Implement actual processing'}
        })
        
    except Exception as e:
        logger.error(f"Error processing metadata: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Create necessary directories
    Path(os.getenv('REPORTS_OUTPUT', './reports')).mkdir(exist_ok=True)
    Path(os.getenv('TEMP_DIRECTORY', './temp')).mkdir(exist_ok=True)
    
    port = int(os.getenv('APP_PORT', 8080))
    debug = os.getenv('DEBUG_MODE', 'False').lower() == 'true'
    
    logger.info(f"Starting Cinema Metadata Tool on port {port}")
    app.run(host='127.0.0.1', port=port, debug=debug)
```

### Step 5: Create Web Interface
Create `templates/index.html`:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cinema Metadata Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: 0 auto; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input, select, textarea { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .status { margin-top: 20px; padding: 10px; border-radius: 4px; }
        .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Cinema Metadata Reconnection Tool</h1>
        
        <form id="metadataForm">
            <div class="form-group">
                <label for="projectName">Project Name:</label>
                <input type="text" id="projectName" name="projectName" required>
            </div>
            
            <div class="form-group">
                <label for="snsHost">SNS Host:</label>
                <input type="text" id="snsHost" name="snsHost" value="sns.studio.local" required>
            </div>
            
            <div class="form-group">
                <label for="snsUsername">SNS Username:</label>
                <input type="text" id="snsUsername" name="snsUsername" required>
            </div>
            
            <div class="form-group">
                <label for="snsPassword">SNS Password:</label>
                <input type="password" id="snsPassword" name="snsPassword" required>
            </div>
            
            <div class="form-group">
                <label for="silverstackFile">SilverStack XML File:</label>
                <input type="file" id="silverstackFile" name="silverstackFile" accept=".xml" required>
            </div>
            
            <button type="submit">Process Metadata</button>
        </form>
        
        <div id="status" class="status" style="display: none;"></div>
    </div>

    <script>
        document.getElementById('metadataForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData();
            formData.append('projectName', document.getElementById('projectName').value);
            formData.append('snsHost', document.getElementById('snsHost').value);
            formData.append('snsUsername', document.getElementById('snsUsername').value);
            formData.append('snsPassword', document.getElementById('snsPassword').value);
            formData.append('silverstackFile', document.getElementById('silverstackFile').files[0]);
            
            const statusDiv = document.getElementById('status');
            statusDiv.style.display = 'block';
            statusDiv.className = 'status';
            statusDiv.textContent = 'Processing...';
            
            try {
                const response = await fetch('/api/process', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (result.success) {
                    statusDiv.className = 'status success';
                    statusDiv.textContent = 'Processing completed successfully!';
                } else {
                    statusDiv.className = 'status error';
                    statusDiv.textContent = 'Error: ' + result.error;
                }
            } catch (error) {
                statusDiv.className = 'status error';
                statusDiv.textContent = 'Error: ' + error.message;
            }
        });
    </script>
</body>
</html>
```

### Step 6: Desktop App Setup (Electron) - OPTIONAL
```bash
# Install Node.js dependencies
npm install

# Package for your platform
# Windows:
npm run build:win
# macOS:
npm run build:mac
# Linux:
npm run build:linux
```

**CORRECTED package.json:**
```json
{
  "name": "cinema-metadata-tool",
  "version": "1.0.0",
  "description": "Cinema Metadata Reconnection Tool",
  "main": "electron-main.js",
  "scripts": {
    "start": "electron .",
    "build:win": "electron-builder --win",
    "build:mac": "electron-builder --mac",
    "build:linux": "electron-builder --linux",
    "dev": "concurrently \"python app.py\" \"electron .\""
  },
  "build": {
    "appId": "com.studio.metadata-tool",
    "productName": "Cinema Metadata Tool",
    "directories": {
      "output": "dist"
    },
    "files": [
      "**/*",
      "!node_modules",
      "!dist",
      "!*.md"
    ],
    "win": {
      "target": "nsis",
      "icon": "assets/icon.ico"
    },
    "mac": {
      "target": "dmg",
      "icon": "assets/icon.icns"
    },
    "linux": {
      "target": "AppImage",
      "icon": "assets/icon.png"
    }
  },
  "devDependencies": {
    "electron": "^22.0.0",
    "electron-builder": "^23.6.0",
    "concurrently": "^7.6.0"
  }
}
```

Create `electron-main.js`:
```javascript
const { app, BrowserWindow } = require('electron');
const path = require('path');

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  // Load the Flask app
  mainWindow.loadURL('http://localhost:8080');
  
  // Open DevTools in development
  if (process.env.NODE_ENV === 'development') {
    mainWindow.webContents.openDevTools();
  }
}

app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});
```

---

## 🌐 Installation Method 2: Web Application (Recommended for Team Access)

### Step 1: Server Setup
```bash
# On your production server
sudo mkdir -p /opt/cinema-metadata-tool
cd /opt/cinema-metadata-tool

# Download application (replace with actual repository)
sudo git clone https://github.com/your-org/cinema-metadata-tool.git .
sudo chown -R www-data:www-data /opt/cinema-metadata-tool

# Create Python virtual environment
sudo -u www-data python3 -m venv metadata-env
sudo -u www-data /opt/cinema-metadata-tool/metadata-env/bin/pip install -r requirements.txt
```

### Step 2: Web Server Configuration

#### Option A: Apache Configuration
Create `/etc/apache2/sites-available/metadata-tool.conf`:
```apache
<VirtualHost *:80>
    ServerName metadata-tool.studio.local
    DocumentRoot /opt/cinema-metadata-tool/web
    
    # Enable CORS for API access
    Header always set Access-Control-Allow-Origin "*"
    Header always set Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS"
    Header always set Access-Control-Allow-Headers "Content-Type, Authorization"
    
    # Python API proxy
    ProxyPass /api/ http://localhost:5000/api/
    ProxyPassReverse /api/ http://localhost:5000/api/
    
    # Static files
    <Directory /opt/cinema-metadata-tool/web>
        Options Indexes FollowSymLinks
        AllowOverride All
        Require all granted
    </Directory>
    
    # Logging
    ErrorLog ${APACHE_LOG_DIR}/metadata-tool-error.log
    CustomLog ${APACHE_LOG_DIR}/metadata-tool-access.log combined
</VirtualHost>
```

Enable the site:
```bash
sudo a2ensite metadata-tool
sudo a2enmod headers proxy proxy_http
sudo systemctl restart apache2
```

#### Option B: Nginx Configuration
Create `/etc/nginx/sites-available/metadata-tool`:
```nginx
server {
    listen 80;
    server_name metadata-tool.studio.local;
    root /opt/cinema-metadata-tool/web;
    index index.html;
    
    # Static files
    location / {
        try_files $uri $uri/ =404;
        add_header Access-Control-Allow-Origin *;
    }
    
    # Python API proxy
    location /api/ {
        proxy_pass http://localhost:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # File upload size limit
    client_max_body_size 500M;
    
    # Logging
    access_log /var/log/nginx/metadata-tool-access.log;
    error_log /var/log/nginx/metadata-tool-error.log;
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/metadata-tool /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 3: Python Backend Service
Create Flask backend service at `/opt/cinema-metadata-tool/api/app.py`:
```python
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0'
    })

@app.route('/api/process', methods=['POST'])
def process_metadata():
    """Process SilverStack metadata"""
    try:
        # Get form data
        data = request.form.to_dict()
        
        # Get uploaded file
        silverstack_file = request.files.get('silverstackFile')
        if not silverstack_file:
            return jsonify({'success': False, 'error': 'No SilverStack XML provided'}), 400
        
        # Save uploaded file temporarily
        temp_dir = Path(os.getenv('TEMP_DIRECTORY', '/tmp/metadata_processing'))
        temp_dir.mkdir(exist_ok=True)
        
        temp_path = temp_dir / silverstack_file.filename
        silverstack_file.save(temp_path)
        
        logger.info(f"Processing file: {temp_path}")
        
        # TODO: Implement actual processing logic
        # pipeline = SNSMetadataReconnectionPipeline(
        #     sns_host=data['snsHost'],
        #     sns_username=data['snsUsername'],
        #     sns_password=data['snsPassword'],
        #     sns_port=int(data.get('snsPort', 80))
        # )
        # 
        # results = pipeline.process_silverstack_export_to_sns(
        #     silverstack_xml_path=temp_path,
        #     project_name=data['projectName'],
        #     min_confidence=float(data.get('confidenceThreshold', 0.75))
        # )
        
        # Clean up temp file
        temp_path.unlink()
        
        return jsonify({
            'success': True,
            'message': 'Processing completed successfully',
            'results': {'placeholder': 'Implement actual processing logic'}
        })
        
    except Exception as e:
        logger.error(f"Error processing metadata: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/test-sns', methods=['POST'])
def test_sns_connection():
    """Test SNS connection"""
    try:
        data = request.get_json()
        
        # TODO: Implement actual SNS connection test
        # pipeline = SNSMetadataReconnectionPipeline(
        #     sns_host=data['host'],
        #     sns_username=data['username'],
        #     sns_password=data['password'],
        #     sns_port=data.get('port', 80)
        # )
        # 
        # success = pipeline.authenticate_sns()
        
        return jsonify({'success': True, 'message': 'SNS connection test not implemented yet'})
        
    except Exception as e:
        logger.error(f"SNS connection test failed: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Create necessary directories
    Path(os.getenv('REPORTS_OUTPUT', '/opt/cinema-metadata-tool/reports')).mkdir(exist_ok=True)
    Path(os.getenv('TEMP_DIRECTORY', '/tmp/metadata_processing')).mkdir(exist_ok=True)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
```

Create systemd service `/etc/systemd/system/metadata-tool-api.service`:
```ini
[Unit]
Description=Cinema Metadata Tool API
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/cinema-metadata-tool
Environment=PATH=/opt/cinema-metadata-tool/metadata-env/bin
EnvironmentFile=/opt/cinema-metadata-tool/.env
ExecStart=/opt/cinema-metadata-tool/metadata-env/bin/python /opt/cinema-metadata-tool/api/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable metadata-tool-api
sudo systemctl start metadata-tool-api
sudo systemctl status metadata-tool-api
```

---

## 🔧 Configuration for Production Environments

### DIT Workstation Setup
```bash
# Create desktop shortcut (Windows)
# Save as "Metadata Tool.bat" on desktop:
@echo off
cd /d "C:\cinema-metadata-tool"
call metadata-env\Scripts\activate
python app.py
pause

# Create desktop shortcut (macOS)
# Save as "Metadata Tool.command" on desktop:
#!/bin/bash
cd "/Applications/cinema-metadata-tool"
source metadata-env/bin/activate
python app.py

# Create desktop shortcut (Linux)
# Save as metadata-tool.desktop on desktop:
[Desktop Entry]
Name=Cinema Metadata Tool
Comment=Reconnect SilverStack metadata to SNS storage
Exec=/opt/cinema-metadata-tool/run.sh
Icon=/opt/cinema-metadata-tool/assets/icon.png
Terminal=false
Type=Application
Categories=AudioVideo;
```

Create `run.sh` script:
```bash
#!/bin/bash
cd /opt/cinema-metadata-tool
source metadata-env/bin/activate
python app.py
```

### Security Configuration
```bash
# Generate secure secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Create SSL certificate (production)
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/metadata-tool.key \
  -out /etc/ssl/certs/metadata-tool.crt \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=metadata-tool.studio.local"
```

---

## 🧪 Testing & Validation

### Installation Test Script
```bash
#!/bin/bash
# test-installation.sh

echo "🧪 Testing Cinema Metadata Tool Installation..."

# Test Python dependencies
echo "Checking Python dependencies..."
python -c "import requests, lxml, flask; print('✅ Dependencies OK')" || echo "❌ Missing dependencies"

# Test SNS connectivity (replace with your SNS server)
echo "Testing SNS connectivity..."
curl -f http://sns.studio.local/api/browse || echo "❌ SNS connection failed"

# Test file permissions
echo "Testing file permissions..."
touch /opt/cinema-metadata-tool/test-write && rm /opt/cinema-metadata-tool/test-write && echo "✅ Write permissions OK" || echo "❌ Permission issues"

# Test web server
echo "Testing web server..."
curl -f http://metadata-tool.studio.local/api/health || echo "❌ Web server not accessible"

echo "Installation test complete!"
```

### Production Smoke Test
```python
# smoke_test.py - Run after installation
import requests
import json

def test_api_endpoints():
    base_url = "http://metadata-tool.studio.local"
    
    # Test health endpoint
    response = requests.get(f"{base_url}/api/health")
    assert response.status_code == 200
    print("✅ Health endpoint working")
    
    # Test SNS connection endpoint
    test_data = {
        "host": "sns.studio.local",
        "username": "test_user", 
        "password": "test_pass"
    }
    response = requests.post(f"{base_url}/api/test-sns", json=test_data)
    print(f"✅ SNS Test: {response.json()}")

if __name__ == "__main__":
    test_api_endpoints()
    print("✅ All API endpoints responding")
```

---

## 🔧 Troubleshooting

### Common Issues

#### Issue: "Module not found" errors
```bash
# Solution: Ensure virtual environment is activated
source metadata-env/bin/activate  # Linux/macOS
# or
metadata-env\Scripts\activate  # Windows
pip install -r requirements.txt
```

#### Issue: Permission denied errors
```bash
# Fix file permissions
sudo chown -R www-data:www-data /opt/cinema-metadata-tool
sudo chmod -R 755 /opt/cinema-metadata-tool
```

#### Issue: Web interface not loading
```bash
# Check web server status
sudo systemctl status apache2  # or nginx
sudo systemctl status metadata-tool-api

# Check logs
sudo tail -f /var/log/apache2/metadata-tool-error.log
sudo journalctl -u metadata-tool-api -f
```

### Log Locations
- **Application Logs**: `/var/log/metadata-tool/`
- **Web Server Logs**: `/var/log/apache2/` or `/var/log/nginx/`
- **System Service Logs**: `journalctl -u metadata-tool-api`

---

## 🚀 Production Deployment Checklist

### Pre-Deployment
- [ ] SNS server connectivity verified
- [ ] SilverStack access confirmed
- [ ] Network storage mounted and accessible
- [ ] SSL certificates configured (if using HTTPS)
- [ ] Firewall rules configured
- [ ] Backup strategy implemented
- [ ] Core application files created and tested

### Deployment
- [ ] Python environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] Environment variables configured
- [ ] Web server configuration deployed
- [ ] System services created and enabled
- [ ] File permissions set correctly
- [ ] Application tested with sample data

### Post-Deployment
- [ ] Smoke tests passed
- [ ] User accounts created and tested
- [ ] Training materials distributed
- [ ] Monitoring and alerting configured
- [ ] Documentation updated with local specifics

---

## 📞 Support & Maintenance

### Regular Maintenance Tasks
```bash
# Weekly log rotation
sudo logrotate /etc/logrotate.d/metadata-tool

# Monthly dependency updates
source metadata-env/bin/activate
pip list --outdated
pip install --upgrade package-name

# Quarterly security updates
sudo apt update && sudo apt upgrade  # Linux
brew update && brew upgrade  # macOS
```

### Monitoring Setup
```bash
# Add health check to cron
echo "*/5 * * * * curl -f http://metadata-tool.studio.local/api/health || echo 'Metadata tool down'" >> /etc/crontab
```

---

## ⚠️ CRITICAL MISSING COMPONENTS

The following components need to be implemented for a complete solution:

1. **Core Processing Module**: `src/sns_metadata_reconnection.py` with `SNSMetadataReconnectionPipeline` class
2. **Database Integration**: For storing processing results and user sessions
3. **Authentication System**: User login and session management
4. **Error Handling**: Comprehensive error handling and recovery
5. **Logging System**: Structured logging with log rotation
6. **Configuration Management**: Proper configuration validation
7. **File Upload Handling**: Secure file upload and validation
8. **Progress Tracking**: Real-time progress updates for long-running operations
9. **Backup and Recovery**: Data backup and disaster recovery procedures
10. **Monitoring and Alerting**: System health monitoring and alerting

This corrected guide provides a solid foundation, but the actual metadata processing logic needs to be implemented based on your specific SNS and SilverStack integration requirements.
