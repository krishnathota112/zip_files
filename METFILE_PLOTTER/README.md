# MetFile Plotter - Portable Flask Web Application

## 📋 Overview

This is a portable offline web application for visualizing satellite data from .met files. The application runs entirely on localhost without requiring internet connectivity or Python installation on the target machine.

## 📦 Package Structure

```
METFILE_PLOTTER/
├── start.bat              # Windows launcher
├── start.sh               # Linux launcher (chmod +x required)
├── app.py                 # Flask application entry point
├── core_logic.py          # Core business logic
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Web GUI interface
├── uploads/               # Temporary upload folder (auto-created)
└── [Portable Python Environment]
    ├── Scripts/           # Windows Python binaries
    │   └── python.exe
    └── bin/               # Linux Python binaries
        └── python
```

## 🚀 Quick Start

### Windows

1. Extract the package to your desired location
2. Double-click `start.bat`
3. Your default browser will open to `http://localhost:5000`

### Linux

1. Extract the package to your desired location
2. Make the launcher executable: `chmod +x start.sh`
3. Run: `./start.sh`
4. Your default browser will open to `http://localhost:5000`

## 🛠️ Creating the Portable Package

### Step 1: Create Portable Python Environment

#### For Windows:

```bash
# Create virtual environment
python -m venv portable_python

# Activate environment
portable_python\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Deactivate
deactivate
```

#### For Linux:

```bash
# Create virtual environment
python3 -m venv portable_python

# Activate environment
source portable_python/bin/activate

# Install dependencies
pip install -r requirements.txt

# Deactivate
deactivate
```

### Step 2: Organize Files

```
METFILE_PLOTTER/
├── start.bat              # Copy from package
├── start.sh               # Copy from package
├── app.py                 # Copy from package
├── core_logic.py          # Copy from package
├── requirements.txt       # Copy from package
├── templates/
│   └── index.html         # Copy from package
└── portable_python/       # Rename to Scripts/ for Windows or bin/ for Linux
```

### Step 3: Create Distributable Archive

#### Windows:
```bash
# Compress to ZIP
powershell Compress-Archive -Path METFILE_PLOTTER -DestinationPath MetFilePlotter_Windows.zip
```

#### Linux:
```bash
# Compress to tar.gz
tar -czf MetFilePlotter_Linux.tar.gz METFILE_PLOTTER/
```

## 📖 Usage Guide

### 1. Loading Data

1. Enter the full path to your folder containing .met files
   - Example: `C:\Users\YourName\Documents\met_files`
   - Or: `/home/username/data/met_files`
2. Click "Load Files"
3. Wait for processing to complete

### 2. Filtering Data

#### ModeID Filter:
- Enter comma-separated ModeID values (e.g., `122,75`)

#### Date Filter:
- Supported formats:
  - YYYY-MM-DD (e.g., `2025-09-16`)
  - DD-MON-YYYY (e.g., `16-SEP-2025`)
  - YYYYMMDD (e.g., `20250916`)

#### Advanced Filters:
1. Select a parameter from the dropdown
2. Choose a condition (=, !=, >, >=, <, <=, contains)
3. Enter a value
4. Click "Add Filter"
5. Repeat for multiple filters
6. Click "Apply Filters"

### 3. Generating Plots

1. Select X-axis component (DateOfPass, ObservationID, or DateAndID)
2. Select Y-axis component (any available parameter)
3. Choose plot type:
   - **Scatter Plot**: Individual data points
   - **Line Plot**: Connected data points
   - **Bar Plot**: Categorical comparisons
   - **Histogram**: Distribution analysis
   - **Box Plot**: Statistical distribution by file

4. Configure plot options:
   - Sample size (for large datasets)
   - Transparency (0.0 - 1.0)
   - Color scheme
   - Marker size (Scatter/Line plots only)
   - Bar width (Bar plots only)
   - Number of bins (Histograms only)

5. Customize labels (optional):
   - Plot title
   - X-axis label
   - Y-axis label

6. Click "Generate Plot"

### 4. Exporting Data

1. Select columns to include in export
2. Use "Select All" or "Deselect All" for convenience
3. Click "Export to CSV"
4. Save the downloaded file

### 5. Statistics

1. Select X and Y components
2. Click "Show Statistics"
3. View statistical summary and correlation

## 🔧 Troubleshooting

### Server Won't Start

**Problem**: "Python not found" error

**Solution**:
- Ensure the portable Python environment is in the correct location
- Windows: `Scripts/python.exe` must exist
- Linux: `bin/python` must exist

### Browser Doesn't Open

**Problem**: Browser doesn't open automatically

**Solution**:
- Manually open your browser
- Navigate to: `http://localhost:5000`

### Port Already in Use

**Problem**: "Address already in use" error

**Solution**:
- Close any other applications using port 5000
- Or modify `app.py` to use a different port:
  ```python
  app.run(host='127.0.0.1', port=5001, debug=False)
  ```
- Update launcher scripts accordingly

### Data Not Loading

**Problem**: "No .met files found" error

**Solution**:
- Verify the folder path is correct
- Ensure .met files exist in the specified folder
- Check file permissions

## 📊 Features

### Data Processing
- ✅ Automatic .met file parsing (JSON and key:value formats)
- ✅ Flexible date format handling
- ✅ Memory-optimized processing for large datasets
- ✅ Batch processing with progress tracking

### Filtering
- ✅ ModeID filtering (comma-separated values)
- ✅ Date range filtering (optional)
- ✅ Advanced parameter filtering (multiple conditions)
- ✅ Real-time filter status

### Visualization
- ✅ 5 plot types (Scatter, Line, Bar, Histogram, Box Plot)
- ✅ Customizable colors and transparency
- ✅ Adjustable marker sizes and bar widths
- ✅ Grid and legend control
- ✅ Custom axis labels and titles
- ✅ Smart sampling for large datasets

### Export & Analysis
- ✅ CSV export with column selection
- ✅ Statistical summaries
- ✅ Correlation analysis
- ✅ Multi-file handling

## 🔒 Security & Privacy

- ✅ Runs completely offline
- ✅ No data transmitted over network
- ✅ Local file processing only
- ✅ No external dependencies or API calls

## 🎯 System Requirements

### Minimum:
- OS: Windows 7+ or Linux (Ubuntu 18.04+)
- RAM: 2 GB
- Storage: 500 MB
- Browser: Chrome, Firefox, Edge, or Safari (latest version)

### Recommended:
- OS: Windows 10+ or Linux (Ubuntu 20.04+)
- RAM: 4 GB
- Storage: 1 GB
- Browser: Chrome or Firefox (latest version)

## 📝 File Format Support

### Supported .met file formats:

#### JSON format:
```json
{
  "DateOfPass": "16-SEP-2025",
  "ObservationID": "2025259222744",
  "ModeId": 75,
  "SatelliteAltitude": 753.8515634
}
```

#### Key:Value format:
```
DateOfPass: 16-SEP-2025
ObservationID: 2025259222744
ModeId: 75
SatelliteAltitude: 753.8515634
```

## 🆘 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Verify all files are present in the package
3. Ensure folder paths are correct and accessible

## 📄 License

This application is provided as-is for satellite data analysis purposes.

## 🔄 Version History

### v2.0 (Web Application)
- Converted from Tkinter to Flask web application
- Added portable offline functionality
- Enhanced filtering capabilities
- Improved plot customization
- Added CSV export functionality

### v1.0 (Original)
- Initial Tkinter desktop application
- Basic plotting and filtering
- File processing capabilities

---

**Note**: This is a portable, offline application. No internet connection is required after initial setup.