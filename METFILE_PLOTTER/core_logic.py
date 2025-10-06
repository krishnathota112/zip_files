"""
core_logic.py - Core business logic for MetFile Plotter
Extracted from Tkinter GUI - No GUI dependencies
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import json
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.figure import Figure


class MetFileProcessor:
    """Core logic for processing .met files"""
    
    def __init__(self):
        self.combined_data = pd.DataFrame()
        self.filtered_data = pd.DataFrame()
        self.all_parameters = []
        
        # Define allowed X-axis components
        self.allowed_x_components = ["DateOfPass", "ObservationID", "DateAndID"]
        
        # Define Y-axis components to exclude
        self.excluded_y_components = {
            "ImageHeadingAngle", "ImageLLLat", "ImageLLLon", "ImageLLMapX", "ImageLLMapY",
            "ImageLRLat", "ImageLRLon", "ImageLRMapX", "ImageLRMapY", "ImageTraceHeadingAngle",
            "ImageULLat", "ImageULLon", "ImageULMapX", "ImageULMapY", "ImageURLat",
            "ImageURLon", "ImageURMapX", "ImageURMapY", "ProdCode", "ProdLLLat",
            "ProdLLLon", "ProdLLMapX", "ProdLLMapY", "ProdLRLat", "ProdLRLon",
            "ProdLRMapX", "ProdLRMapY", "ProdULLat", "ProdULLon", "ProdULMapX",
            "ProdULMapY", "ProdURLat", "ProdURLon", "ProdURMapX", "ProdURMapY", "ProductID"
        }
        
        self.x_components = []
        self.y_components = []
        self.active_filters = []
    
    def process_folder(self, folder_path):
        """Process all .met files in a folder"""
        try:
            met_files = list(Path(folder_path).glob("*.met"))
            
            if not met_files:
                return {"success": False, "error": "No .met files found in the selected folder."}
            
            all_data = []
            file_count = 0
            error_files = []
            
            for file_path in met_files:
                try:
                    data = self.parse_met_file(file_path)
                    if data:
                        data['filename'] = file_path.name
                        all_data.append(data)
                        file_count += 1
                except Exception as e:
                    error_files.append(f"{file_path.name}: {str(e)}")
            
            if not all_data:
                return {"success": False, "error": "No valid .met files could be parsed."}
            
            self.combined_data = pd.DataFrame(all_data)
            self.filtered_data = self.combined_data.copy()
            
            # Create DateAndID if both components exist
            if 'DateOfPass' in self.combined_data.columns and 'ObservationID' in self.combined_data.columns:
                self.combined_data['DateAndID'] = (
                    self.combined_data['DateOfPass'].astype(str) + '_' + 
                    self.combined_data['ObservationID'].astype(str)
                )
                self.filtered_data['DateAndID'] = self.combined_data['DateAndID']
            
            self.optimize_data_types()
            self.all_parameters = [col for col in self.combined_data.columns if col != 'filename']
            self.filter_components()
            
            return {
                "success": True,
                "file_count": file_count,
                "error_count": len(error_files),
                "error_files": error_files[:10],
                "total_points": len(self.combined_data),
                "x_components": self.x_components,
                "y_components": self.y_components,
                "all_parameters": self.all_parameters
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def parse_met_file(self, file_path):
        """Parse a single .met file with enhanced date handling"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read().strip()
                
                try:
                    json_data = json.loads(content)
                    data = {}
                    
                    for key, value in json_data.items():
                        try:
                            if key == "DateOfPass":
                                parsed_date = self.parse_date_flexible(value)
                                if parsed_date is not None:
                                    data[key] = parsed_date
                            else:
                                data[key] = float(value)
                        except (ValueError, TypeError):
                            continue
                    
                    return data if data else None

                except json.JSONDecodeError:
                    return self.parse_line_by_line(content)
                    
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")
    
    def parse_date_flexible(self, date_str):
        """Enhanced flexible date parsing"""
        if not date_str or pd.isna(date_str):
            return None
            
        date_str = str(date_str).strip()
        
        # Format 1: YYYYMMDD (numeric)
        if date_str.isdigit() and len(date_str) == 8:
            try:
                datetime.strptime(date_str, "%Y%m%d")
                return int(date_str)
            except ValueError:
                pass
        
        # Format 2: YYYY-MM-DD
        if len(date_str) == 10 and date_str.count('-') == 2:
            if date_str[4] == '-' and date_str[7] == '-':
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                    return int(date_obj.strftime("%Y%m%d"))
                except ValueError:
                    pass
        
        # Format 3: DD-MON-YYYY
        if '-' in date_str:
            try:
                date_obj = datetime.strptime(date_str, "%d-%b-%Y")
                return int(date_obj.strftime("%Y%m%d"))
            except ValueError:
                pass
        
        return None
    
    def parse_line_by_line(self, content):
        """Fallback parser for non-JSON format"""
        data = {}
        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if ':' in line:
                try:
                    key, value_str = line.split(':', 1)
                    key = key.strip().strip('"')
                    value_str = value_str.strip().strip('",')
                    
                    if key == "DateOfPass":
                        parsed_date = self.parse_date_flexible(value_str)
                        if parsed_date is not None:
                            data[key] = parsed_date
                    else:
                        try:
                            data[key] = float(value_str)
                        except ValueError:
                            continue
                except (ValueError, IndexError):
                    continue
        return data if data else None
    
    def optimize_data_types(self):
        """Optimize data types for better performance"""
        for col in self.combined_data.columns:
            if col not in ['filename', 'DateAndID']:
                if self.combined_data[col].dtype == 'object':
                    try:
                        self.combined_data[col] = pd.to_numeric(self.combined_data[col], errors='coerce')
                    except:
                        pass
    
    def filter_components(self):
        """Filter components based on requirements"""
        all_components = [col for col in self.combined_data.columns if col != 'filename']
        self.x_components = [comp for comp in self.allowed_x_components if comp in all_components]
        self.y_components = [comp for comp in all_components if comp not in self.excluded_y_components]
    
    def apply_filters(self, modeid_list=None, start_date=None, end_date=None, advanced_filters=None):
        """Apply filters to the data"""
        try:
            self.filtered_data = self.combined_data.copy()
            applied_filters = []
            
            # Apply ModeID filter
            if modeid_list and 'ModeId' in self.filtered_data.columns:
                try:
                    mode_ids = [int(x.strip()) for x in modeid_list.split(',') if x.strip()]
                    if mode_ids:
                        self.filtered_data = self.filtered_data[self.filtered_data['ModeId'].isin(mode_ids)]
                        applied_filters.append(f"ModeID in {mode_ids}")
                except ValueError:
                    return {"success": False, "error": "Invalid ModeID values"}
            
            # Apply date filters
            if (start_date or end_date) and 'DateOfPass' in self.filtered_data.columns:
                try:
                    if start_date:
                        start_numeric = self.parse_date_flexible(start_date)
                        if start_numeric:
                            self.filtered_data = self.filtered_data[self.filtered_data['DateOfPass'] >= start_numeric]
                            applied_filters.append(f"DateOfPass >= {start_date}")
                    
                    if end_date:
                        end_numeric = self.parse_date_flexible(end_date)
                        if end_numeric:
                            self.filtered_data = self.filtered_data[self.filtered_data['DateOfPass'] <= end_numeric]
                            applied_filters.append(f"DateOfPass <= {end_date}")
                except Exception as e:
                    return {"success": False, "error": f"Date parsing error: {str(e)}"}
            
            # Apply advanced filters
            if advanced_filters:
                for filter_dict in advanced_filters:
                    param = filter_dict.get('parameter')
                    condition = filter_dict.get('condition')
                    value = filter_dict.get('value')
                    
                    if param in self.filtered_data.columns:
                        try:
                            if condition == "=":
                                if pd.api.types.is_numeric_dtype(self.filtered_data[param]):
                                    self.filtered_data = self.filtered_data[self.filtered_data[param] == float(value)]
                                else:
                                    self.filtered_data = self.filtered_data[self.filtered_data[param].astype(str) == value]
                            elif condition == "!=":
                                if pd.api.types.is_numeric_dtype(self.filtered_data[param]):
                                    self.filtered_data = self.filtered_data[self.filtered_data[param] != float(value)]
                            elif condition == ">":
                                self.filtered_data = self.filtered_data[self.filtered_data[param] > float(value)]
                            elif condition == ">=":
                                self.filtered_data = self.filtered_data[self.filtered_data[param] >= float(value)]
                            elif condition == "<":
                                self.filtered_data = self.filtered_data[self.filtered_data[param] < float(value)]
                            elif condition == "<=":
                                self.filtered_data = self.filtered_data[self.filtered_data[param] <= float(value)]
                            elif condition == "contains":
                                self.filtered_data = self.filtered_data[
                                    self.filtered_data[param].astype(str).str.contains(value, case=False, na=False)
                                ]
                            
                            applied_filters.append(f"{param} {condition} {value}")
                        except Exception as e:
                            continue
            
            return {
                "success": True,
                "total_rows": len(self.combined_data),
                "filtered_rows": len(self.filtered_data),
                "applied_filters": applied_filters
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_plot(self, x_component, y_component, plot_type, **plot_options):
        """Generate plot and return as base64 encoded image"""
        try:
            data_to_plot = self.filtered_data if not self.filtered_data.empty else self.combined_data
            
            # Prepare data
            plot_data = data_to_plot[[x_component, y_component, 'filename']].dropna()
            plot_data = plot_data.sort_values(by=x_component)
            
            if plot_data.empty:
                return {"success": False, "error": "No valid data points found"}
            
            # Apply sampling
            sample_size = plot_options.get('sample_size', 2000)
            if len(plot_data) > sample_size and sample_size > 0:
                plot_data = plot_data.sample(n=sample_size, random_state=42)
            
            # Create figure
            fig = Figure(figsize=(12, 7), dpi=100)
            ax = fig.add_subplot(111)
            
            # Get plot options
            alpha = float(plot_options.get('alpha', 0.7))
            marker_size = float(plot_options.get('marker_size', 5))
            num_bins = int(plot_options.get('num_bins', 20))
            bar_width = float(plot_options.get('bar_width', 0.8))
            color_scheme = plot_options.get('color_scheme', 'tab10')
            show_grid = plot_options.get('show_grid', True)
            show_legend = plot_options.get('show_legend', True)
            
            plot_title = plot_options.get('plot_title', f"{plot_type}: {y_component} vs {x_component}")
            x_label = plot_options.get('x_label', x_component)
            y_label = plot_options.get('y_label', y_component)
            
            unique_files = plot_data['filename'].unique()
            colors = plt.cm.get_cmap(color_scheme, len(unique_files))
            
            # Generate plot based on type
            if plot_type == "Scatter Plot":
                for i, filename in enumerate(unique_files[:20]):
                    file_data = plot_data[plot_data['filename'] == filename]
                    if not file_data.empty:
                        ax.scatter(file_data[x_component], file_data[y_component], 
                                  color=colors(i), label=filename, s=marker_size**2, alpha=alpha)
                        
            elif plot_type == "Line Plot":
                for i, filename in enumerate(unique_files[:20]):
                    file_data = plot_data[plot_data['filename'] == filename].sort_values(x_component)
                    if not file_data.empty:
                        ax.plot(file_data[x_component], file_data[y_component], 
                               color=colors(i), label=filename, alpha=alpha, linewidth=2, 
                               marker='o', markersize=marker_size)
                               
            elif plot_type == "Bar Plot":
                if len(plot_data) > 50:
                    plot_data = plot_data.head(50)
                
                x_values = range(len(plot_data))
                ax.bar(x_values, plot_data[y_component], width=bar_width, 
                       color='skyblue', alpha=alpha, edgecolor='navy')
                
                labels = plot_data[x_component].astype(str).tolist()
                ax.set_xticks(x_values)
                rotation = 45 if len(labels) > 10 else 0
                ax.set_xticklabels(labels, rotation=rotation, ha='right' if rotation else 'center', fontsize=8)
                
            elif plot_type == "Histogram":
                ax.hist(plot_data[y_component], bins=num_bins, alpha=alpha, color='skyblue', 
                       edgecolor='navy')
                
                mean_val = plot_data[y_component].mean()
                ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, 
                          label=f'Mean: {mean_val:.2f}')
                
            elif plot_type == "Box Plot":
                data_for_boxplot = []
                labels = []
                
                for filename in unique_files[:10]:
                    file_data = plot_data[plot_data['filename'] == filename]
                    if not file_data.empty:
                        data_for_boxplot.append(file_data[y_component].values)
                        labels.append(filename[:15])
                
                if data_for_boxplot:
                    bp = ax.boxplot(data_for_boxplot, labels=labels, patch_artist=True)
                    colors_box = plt.cm.Set3(np.linspace(0, 1, len(bp['boxes'])))
                    for patch, color in zip(bp['boxes'], colors_box):
                        patch.set_facecolor(color)
                        patch.set_alpha(0.7)
            
            # Apply labels
            ax.set_xlabel(x_label, fontweight='bold', fontsize=11)
            ax.set_ylabel(y_label, fontweight='bold', fontsize=11)
            ax.set_title(plot_title, fontweight='bold', fontsize=13)
            
            # Add grid
            if show_grid:
                ax.grid(True, linestyle='--', alpha=0.6)
            
            # Add legend
            if show_legend and plot_type not in ["Histogram", "Bar Plot", "Box Plot"]:
                if len(unique_files) <= 20:
                    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
                    fig.tight_layout(rect=[0, 0, 0.85, 1])
            
            if not show_legend or plot_type in ["Histogram", "Bar Plot", "Box Plot"]:
                fig.tight_layout()
            
            # Convert plot to base64 image
            img_buffer = io.BytesIO()
            fig.savefig(img_buffer, format='png', bbox_inches='tight')
            img_buffer.seek(0)
            img_base64 = base64.b64encode(img_buffer.read()).decode()
            plt.close(fig)
            
            return {
                "success": True,
                "image": img_base64,
                "total_points": len(plot_data)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_statistics(self, x_component, y_component):
        """Get statistical summary"""
        try:
            data_to_analyze = self.filtered_data if not self.filtered_data.empty else self.combined_data
            
            if data_to_analyze.empty:
                return {"success": False, "error": "No data available"}
            
            stats_data = data_to_analyze[[x_component, y_component]].describe()
            
            result = {
                "success": True,
                "total_files": len(data_to_analyze['filename'].unique()),
                "total_points": len(data_to_analyze),
                "statistics": stats_data.to_dict()
            }
            
            # Add correlation if both are numeric
            if pd.api.types.is_numeric_dtype(data_to_analyze[x_component]) and \
               pd.api.types.is_numeric_dtype(data_to_analyze[y_component]):
                correlation = data_to_analyze[x_component].corr(data_to_analyze[y_component])
                result['correlation'] = correlation
            
            return result
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def export_data(self, selected_columns):
        """Export filtered data to CSV"""
        try:
            data_to_export = self.filtered_data if not self.filtered_data.empty else self.combined_data
            
            if data_to_export.empty:
                return {"success": False, "error": "No data available"}
            
            if not selected_columns:
                return {"success": False, "error": "No columns selected"}
            
            export_columns = selected_columns.copy()
            if 'filename' in data_to_export.columns and 'filename' not in export_columns:
                export_columns.insert(0, 'filename')
            
            export_data = data_to_export[export_columns]
            
            # Convert to CSV
            csv_buffer = io.StringIO()
            export_data.to_csv(csv_buffer, index=False)
            csv_content = csv_buffer.getvalue()
            
            return {
                "success": True,
                "csv_content": csv_content,
                "rows": len(export_data),
                "columns": len(export_columns)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}