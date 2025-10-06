"""
app_flexible.py - Flask Application with Flexible Port Configuration
Handles varying ports and network configurations
"""

from flask import Flask, render_template, request, session, send_file, jsonify
from core_logic import MetFileProcessor
import os
import sys
import secrets
import socket
from werkzeug.utils import secure_filename
import io
import argparse

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
processor = MetFileProcessor()


def find_available_port(start_port=5000, max_attempts=100):
    """Find an available port starting from start_port"""
    for port in range(start_port, start_port + max_attempts):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('127.0.0.1', port))
            sock.close()
            return port
        except OSError:
            continue
    raise RuntimeError(f"Could not find available port in range {start_port}-{start_port+max_attempts}")


def get_local_ip():
    """Get the local IP address of the machine"""
    try:
        # Create a socket to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"


# All route handlers remain the same as app.py
@app.route('/', methods=['GET'])
def index():
    return render_template('index.html', 
                         data_loaded=hasattr(processor, 'combined_data') and not processor.combined_data.empty,
                         x_components=processor.x_components if processor.x_components else [],
                         y_components=processor.y_components if processor.y_components else [],
                         all_parameters=processor.all_parameters if processor.all_parameters else [])


@app.route('/upload_folder', methods=['POST'])
def upload_folder():
    try:
        folder_path = request.form.get('folder_path', '').strip()
        
        if not folder_path:
            return jsonify({"success": False, "error": "Please provide a folder path"})
        
        if not os.path.exists(folder_path):
            return jsonify({"success": False, "error": "Folder does not exist"})
        
        if not os.path.isdir(folder_path):
            return jsonify({"success": False, "error": "Path is not a directory"})
        
        result = processor.process_folder(folder_path)
        
        if result['success']:
            session['data_loaded'] = True
            session['folder_path'] = folder_path
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/apply_filters', methods=['POST'])
def apply_filters():
    try:
        modeid = request.form.get('modeid', '').strip()
        start_date = request.form.get('start_date', '').strip()
        end_date = request.form.get('end_date', '').strip()
        
        advanced_filters = []
        filter_params = request.form.getlist('filter_param[]')
        filter_conditions = request.form.getlist('filter_condition[]')
        filter_values = request.form.getlist('filter_value[]')
        
        for param, condition, value in zip(filter_params, filter_conditions, filter_values):
            if param and value:
                advanced_filters.append({
                    'parameter': param,
                    'condition': condition,
                    'value': value
                })
        
        result = processor.apply_filters(
            modeid_list=modeid if modeid else None,
            start_date=start_date if start_date else None,
            end_date=end_date if end_date else None,
            advanced_filters=advanced_filters if advanced_filters else None
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/clear_filters', methods=['POST'])
def clear_filters():
    try:
        processor.filtered_data = processor.combined_data.copy()
        processor.active_filters = []
        
        return jsonify({
            "success": True,
            "total_rows": len(processor.combined_data),
            "filtered_rows": len(processor.filtered_data)
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/generate_plot', methods=['POST'])
def generate_plot():
    try:
        x_component = request.form.get('x_component')
        y_component = request.form.get('y_component')
        plot_type = request.form.get('plot_type', 'Scatter Plot')
        
        if not x_component or not y_component:
            return jsonify({"success": False, "error": "Please select both X and Y components"})
        
        plot_options = {
            'sample_size': int(request.form.get('sample_size', 2000)),
            'alpha': float(request.form.get('alpha', 0.7)),
            'marker_size': float(request.form.get('marker_size', 5)),
            'num_bins': int(request.form.get('num_bins', 20)),
            'bar_width': float(request.form.get('bar_width', 0.8)),
            'color_scheme': request.form.get('color_scheme', 'tab10'),
            'show_grid': request.form.get('show_grid') == 'true',
            'show_legend': request.form.get('show_legend') == 'true',
            'plot_title': request.form.get('plot_title', ''),
            'x_label': request.form.get('x_label', ''),
            'y_label': request.form.get('y_label', '')
        }
        
        result = processor.generate_plot(x_component, y_component, plot_type, **plot_options)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/get_statistics', methods=['POST'])
def get_statistics():
    try:
        x_component = request.form.get('x_component')
        y_component = request.form.get('y_component')
        
        if not x_component or not y_component:
            return jsonify({"success": False, "error": "Please select both X and Y components"})
        
        result = processor.get_statistics(x_component, y_component)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route('/export_data', methods=['POST'])
def export_data():
    try:
        selected_columns = request.form.getlist('selected_columns[]')
        
        result = processor.export_data(selected_columns)
        
        if result['success']:
            output = io.BytesIO()
            output.write(result['csv_content'].encode('utf-8'))
            output.seek(0)
            
            return send_file(
                output,
                mimetype='text/csv',
                as_attachment=True,
                download_name='metfile_export.csv'
            )
        else:
            return jsonify(result), 400
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/get_data_info', methods=['GET'])
def get_data_info():
    try:
        return jsonify({
            "success": True,
            "data_loaded": not processor.combined_data.empty,
            "total_rows": len(processor.combined_data) if not processor.combined_data.empty else 0,
            "filtered_rows": len(processor.filtered_data) if not processor.filtered_data.empty else 0,
            "x_components": processor.x_components,
            "y_components": processor.y_components,
            "all_parameters": processor.all_parameters
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


if __name__ == '__main__':
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='MetFile Plotter Web Application')
    parser.add_argument('--port', type=int, default=None, 
                       help='Port to run the server on (default: auto-detect)')
    parser.add_argument('--host', type=str, default='127.0.0.1',
                       help='Host to bind to (default: 127.0.0.1, use 0.0.0.0 for network access)')
    parser.add_argument('--auto-port', action='store_true',
                       help='Automatically find an available port')
    
    args = parser.parse_args()
    
    # Determine port
    if args.auto_port or args.port is None:
        try:
            port = find_available_port(start_port=5000)
            print(f"Auto-detected available port: {port}")
        except RuntimeError as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        port = args.port
    
    # Determine host
    host = args.host
    
    # Get local IP for network access info
    local_ip = get_local_ip()
    
    print("=" * 70)
    print("MetFile Plotter - Web Application (Flexible Configuration)")
    print("=" * 70)
    print(f"\nServer Configuration:")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"\nAccess URLs:")
    print(f"  Local:   http://127.0.0.1:{port}")
    print(f"  Local:   http://localhost:{port}")
    
    if host == '0.0.0.0':
        print(f"  Network: http://{local_ip}:{port}")
        print(f"\n  Note: Application is accessible from other devices on the network!")
    else:
        print(f"\n  Note: Application is only accessible from this machine.")
        print(f"        Use --host 0.0.0.0 to allow network access.")
    
    print(f"\nPress CTRL+C to stop the server")
    print("=" * 70)
    print()
    
    # Write port to file for launcher script
    with open('server_config.txt', 'w') as f:
        f.write(f"HOST={host}\n")
        f.write(f"PORT={port}\n")
        f.write(f"URL=http://{host if host != '0.0.0.0' else '127.0.0.1'}:{port}\n")
    
    try:
        app.run(host=host, port=port, debug=False, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\nError: Port {port} is already in use!")
            print("Try using --auto-port flag to automatically find an available port.")
            sys.exit(1)
        else:
            raise