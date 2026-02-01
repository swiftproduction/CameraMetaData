# Cinema Metadata Pipeline

A comprehensive web application for processing and managing cinema camera metadata, supporting Cook/i, Zeiss XD lens data, Pomfort SilverStack integration, and enterprise storage solutions.

## 🎯 Features

- **Multi-format Support**: Process MXF, ARRI, RED, and other cinema camera formats
- **Lens Metadata Integration**: Support for Cooke /i and Zeiss XD lens systems
- **SilverStack Integration**: Direct integration with Pomfort SilverStack projects
- **Storage Server Support**: Integration with SNS and Elements storage systems
- **Web Interface**: Modern, responsive web interface for easy operation
- **Database Storage**: SQLite database for metadata persistence
- **XML Sidecar Generation**: Automatic creation of XML metadata sidecar files
- **File Upload & Processing**: Drag-and-drop file upload with progress tracking

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Modern web browser

### Installation

1. **Clone or download the application**:
   ```bash
   git clone <repository-url>
   cd cinema-metadata-pipeline
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application**:
   ```bash
   cp env.example .env
   # Edit .env with your specific configuration
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Open your browser** and navigate to `http://localhost:5000`

## 📁 Project Structure

```
cinema-metadata-pipeline/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── env.example           # Environment configuration template
├── README.md             # This file
├── src/                  # Source code modules
│   ├── __init__.py
│   ├── metadata_pipeline.py  # Core metadata processing
│   ├── database.py           # Database management
│   └── config.py             # Configuration management
├── templates/            # HTML templates
│   └── index.html        # Main web interface
├── uploads/              # Uploaded files (created automatically)
├── sidecars/             # Generated XML sidecar files
├── temp/                 # Temporary files
└── logs/                 # Application logs
```

## 🔧 Configuration

The application is configured through environment variables. Copy `env.example` to `.env` and modify the values:

### Key Configuration Options

- **SECRET_KEY**: Flask secret key for sessions (change in production)
- **DEBUG**: Enable debug mode (False for production)
- **UPLOAD_FOLDER**: Directory for uploaded files
- **SIDECAR_FOLDER**: Directory for generated XML sidecar files
- **SILVERSTACK_PATH**: Path to SilverStack installation
- **DEFAULT_SNS_HOST**: SNS storage server hostname
- **LOG_LEVEL**: Logging level (DEBUG, INFO, WARNING, ERROR)

## 🎬 Usage

### 1. Upload and Process Files

1. Navigate to the "Upload & Process" tab
2. Drag and drop camera files or click to browse
3. Select lens system (Cooke /i, Zeiss XD, or None)
4. Enter project name
5. Click "Choose Files" to start processing

### 2. View Metadata Library

1. Go to the "Metadata Library" tab
2. Browse all processed files
3. Search for specific files
4. Click the eye icon to view detailed metadata
5. Download XML sidecar files

### 3. Storage Integration

1. Navigate to the "Storage Integration" tab
2. Configure storage server connection (SNS or Elements)
3. Test the connection
4. Select metadata to ingest to storage
5. Click "Ingest to Storage"

### 4. SilverStack Integration

1. Go to the "SilverStack" tab
2. Configure SilverStack project path and name
3. Test the connection
4. Select metadata to integrate
5. Click "Integrate with SilverStack"

## 🔌 API Endpoints

The application provides a REST API for programmatic access:

### File Processing
- `POST /api/upload` - Upload and process files
- `GET /api/metadata` - List all metadata
- `GET /api/metadata/<id>` - Get specific metadata
- `GET /api/sidecar/<id>` - Download sidecar file

### Storage Integration
- `POST /api/storage/connect` - Test storage connection
- `POST /api/storage/ingest` - Ingest metadata to storage

### SilverStack Integration
- `POST /api/silverstack/connect` - Test SilverStack connection
- `POST /api/silverstack/integrate` - Integrate with SilverStack

### System
- `GET /api/health` - Health check endpoint

## 🗄️ Database Schema

The application uses SQLite with the following main tables:

- **metadata**: Stores file metadata and camera/lens information
- **processing_history**: Logs all processing operations
- **storage_integrations**: Tracks storage server integrations
- **silverstack_integrations**: Tracks SilverStack integrations

## 🔧 Development

### Running in Development Mode

```bash
export FLASK_ENV=development
python app.py
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/ app.py
flake8 src/ app.py
```

## 🚀 Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Environment Variables for Production

```bash
export SECRET_KEY="your-production-secret-key"
export DEBUG=False
export LOG_LEVEL=INFO
export DATABASE_URL="sqlite:///production.db"
```

## 🔒 Security Considerations

- Change the SECRET_KEY in production
- Use HTTPS in production environments
- Implement proper authentication for production use
- Regularly backup the database
- Monitor log files for security issues

## 🐛 Troubleshooting

### Common Issues

1. **File upload fails**: Check file size limits and permissions
2. **Database errors**: Ensure write permissions on the database directory
3. **SilverStack connection fails**: Verify SilverStack path and project exists
4. **Storage connection fails**: Check network connectivity and credentials

### Log Files

Check the `logs/app.log` file for detailed error information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section above
- Review the log files
- Create an issue in the repository

## 🔄 Version History

- **v1.0.0**: Initial release with basic metadata processing and web interface
- Support for MXF, ARRI, and RED file formats
- Cooke /i and Zeiss XD lens integration
- SilverStack and storage server integration
- Modern web interface with drag-and-drop upload
