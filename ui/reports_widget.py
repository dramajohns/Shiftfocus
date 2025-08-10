"""
Reports widget for generating and viewing work hour analytics and charts
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QPushButton, QComboBox, QDateEdit, QFrame,
                            QScrollArea, QGroupBox, QFormLayout, QProgressBar,
                            QMessageBox, QFileDialog, QSplitter, QTableWidget,
                            QTableWidgetItem, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QThread, pyqtSlot
from PyQt6.QtGui import QFont, QPixmap
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional

from database.database_manager import DatabaseManager
from utils.translations import TranslationManager
from utils.chart_generator import ChartGenerator
from utils.pdf_generator import PDFGenerator

class ReportGenerationThread(QThread):
    """Background thread for generating reports"""
    
    progress_updated = pyqtSignal(int)
    report_generated = pyqtSignal(str)  # file path
    error_occurred = pyqtSignal(str)
    
    def __init__(self, db_manager: DatabaseManager, pdf_generator: PDFGenerator,
                 chart_generator: ChartGenerator, report_type: str, 
                 start_date: date, end_date: date, filters: Dict):
        super().__init__()
        self.db_manager = db_manager
        self.pdf_generator = pdf_generator
        self.chart_generator = chart_generator
        self.report_type = report_type
        self.start_date = start_date
        self.end_date = end_date
        self.filters = filters
    
    def run(self):
        """Generate report in background"""
        try:
            self.progress_updated.emit(10)
            
            # Get data
            shifts = self.db_manager.get_shifts(self.start_date, self.end_date)
            employees = {emp.id: emp for emp in self.db_manager.get_employees()}
            clients = {client.id: client for client in self.db_manager.get_clients()}
            
            self.progress_updated.emit(30)
            
            # Apply filters
            if self.filters.get('employee_id'):
                shifts = [s for s in shifts if s.employee_id == self.filters['employee_id']]
            if self.filters.get('client_id'):
                shifts = [s for s in shifts if s.client_id == self.filters['client_id']]
            
            self.progress_updated.emit(50)
            
            # Generate charts
            charts = {}
            if self.report_type in ['summary', 'employee', 'all']:
                charts['employee_hours'] = self.chart_generator.generate_employee_hours_chart(shifts, employees)
            
            if self.report_type in ['summary', 'client', 'all']:
                charts['client_hours'] = self.chart_generator.generate_client_hours_chart(shifts, clients)
            
            if self.report_type in ['summary', 'trends', 'all']:
                charts['weekly_trends'] = self.chart_generator.generate_weekly_trends_chart(shifts)
            
            self.progress_updated.emit(80)
            
            # Generate PDF
            output_path = self.pdf_generator.generate_report(
                self.report_type, shifts, employees, clients, charts,
                self.start_date, self.end_date
            )
            
            self.progress_updated.emit(100)
            self.report_generated.emit(output_path)
            
        except Exception as e:
            self.error_occurred.emit(str(e))

class ReportsWidget(QWidget):
    """Main widget for reports and analytics"""
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        self.chart_generator = ChartGenerator()
        self.pdf_generator = PDFGenerator()
        
        self.current_charts = {}
        self.report_thread = None
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Set up the reports UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Reports & Analytics")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Export button
        self.export_btn = QPushButton("Export PDF Report")
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        header_layout.addWidget(self.export_btn)
        
        layout.addLayout(header_layout)
        
        # Filters section
        filters_frame = self.create_filters_section()
        layout.addWidget(filters_frame)
        
        # Main content area with splitter
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Charts section
        charts_section = self.create_charts_section()
        splitter.addWidget(charts_section)
        
        # Data table section
        table_section = self.create_table_section()
        splitter.addWidget(table_section)
        
        splitter.setStretchFactor(0, 2)  # Charts get more space
        splitter.setStretchFactor(1, 1)  # Table gets less space
        
        layout.addWidget(splitter)
        
        # Progress bar (hidden by default)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.setup_connections()
    
    def create_filters_section(self) -> QFrame:
        """Create the filters section"""
        frame = QFrame()
        frame.setFrameStyle(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout(frame)
        
        # Date range
        layout.addWidget(QLabel("From:"))
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setDate(QDate.currentDate().addDays(-30))
        self.start_date_edit.setCalendarPopup(True)
        layout.addWidget(self.start_date_edit)
        
        layout.addWidget(QLabel("To:"))
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setCalendarPopup(True)
        layout.addWidget(self.end_date_edit)
        
        layout.addWidget(QLabel("|"))
        
        # Employee filter
        layout.addWidget(QLabel("Employee:"))
        self.employee_combo = QComboBox()
        self.employee_combo.addItem("All Employees", None)
        layout.addWidget(self.employee_combo)
        
        # Client filter
        layout.addWidget(QLabel("Client:"))
        self.client_combo = QComboBox()
        self.client_combo.addItem("All Clients", None)
        layout.addWidget(self.client_combo)
        
        layout.addWidget(QLabel("|"))
        
        # Report type
        layout.addWidget(QLabel("Report Type:"))
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems(["Summary", "Employee Hours", "Client Hours", "Weekly Trends", "All Charts"])
        layout.addWidget(self.report_type_combo)
        
        # Update button
        self.update_btn = QPushButton("Update Charts")
        self.update_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        layout.addWidget(self.update_btn)
        
        layout.addStretch()
        
        return frame
    
    def create_charts_section(self) -> QFrame:
        """Create the charts display section"""
        frame = QFrame()
        frame.setFrameStyle(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Charts title
        charts_title = QLabel("Charts")
        charts_title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(charts_title)
        
        # Scrollable area for charts
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.charts_widget = QWidget()
        self.charts_layout = QGridLayout(self.charts_widget)
        scroll_area.setWidget(self.charts_widget)
        
        layout.addWidget(scroll_area)
        
        return frame
    
    def create_table_section(self) -> QFrame:
        """Create the data table section"""
        frame = QFrame()
        frame.setFrameStyle(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Table title
        table_title = QLabel("Detailed Data")
        table_title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 10px;")
        layout.addWidget(table_title)
        
        # Data table
        self.data_table = QTableWidget()
        self.data_table.setAlternatingRowColors(True)
        self.data_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.data_table.horizontalHeader().setStretchLastSection(True)
        
        # Set up columns
        columns = ["Date", "Employee", "Client", "Start Time", "End Time", "Duration", "Status"]
        self.data_table.setColumnCount(len(columns))
        self.data_table.setHorizontalHeaderLabels(columns)
        
        # Configure column widths
        header = self.data_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Date
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Employee
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Client
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Start
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # End
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)  # Duration
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # Status
        
        layout.addWidget(self.data_table)
        
        return frame
    
    def setup_connections(self):
        """Set up signal connections"""
        self.update_btn.clicked.connect(self.update_charts)
        self.export_btn.clicked.connect(self.export_pdf_report)
        
        # Auto-update when date range changes
        self.start_date_edit.dateChanged.connect(self.update_charts)
        self.end_date_edit.dateChanged.connect(self.update_charts)
        self.employee_combo.currentTextChanged.connect(self.update_charts)
        self.client_combo.currentTextChanged.connect(self.update_charts)
        self.report_type_combo.currentTextChanged.connect(self.update_charts)
    
    def refresh_data(self):
        """Refresh data from database"""
        try:
            # Update employee combo
            self.employee_combo.clear()
            self.employee_combo.addItem("All Employees", None)
            employees = self.db_manager.get_employees()
            for employee in employees:
                self.employee_combo.addItem(employee.name, employee.id)
            
            # Update client combo
            self.client_combo.clear()
            self.client_combo.addItem("All Clients", None)
            clients = self.db_manager.get_clients()
            for client in clients:
                self.client_combo.addItem(client.name, client.id)
            
            # Update charts and table
            self.update_charts()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh data: {str(e)}")
    
    def update_charts(self):
        """Update charts based on current filters"""
        try:
            # Get filter values
            start_date = self.start_date_edit.date().toPython()
            end_date = self.end_date_edit.date().toPython()
            employee_id = self.employee_combo.currentData()
            client_id = self.client_combo.currentData()
            report_type = self.report_type_combo.currentText().lower()
            
            # Get filtered data
            shifts = self.db_manager.get_shifts(start_date, end_date)
            
            if employee_id:
                shifts = [s for s in shifts if s.employee_id == employee_id]
            if client_id:
                shifts = [s for s in shifts if s.client_id == client_id]
            
            # Get reference data
            employees = {emp.id: emp for emp in self.db_manager.get_employees()}
            clients = {client.id: client for client in self.db_manager.get_clients()}
            
            # Clear existing charts
            self.clear_charts()
            
            # Generate new charts based on report type
            if not shifts:
                self.show_no_data_message()
                self.update_data_table([])
                return
            
            charts_to_show = []
            if "summary" in report_type or "all" in report_type:
                charts_to_show.extend(["employee_hours", "client_hours", "weekly_trends"])
            elif "employee" in report_type:
                charts_to_show.append("employee_hours")
            elif "client" in report_type:
                charts_to_show.append("client_hours")
            elif "weekly" in report_type or "trends" in report_type:
                charts_to_show.append("weekly_trends")
            
            # Generate and display charts
            row, col = 0, 0
            for chart_type in charts_to_show:
                try:
                    if chart_type == "employee_hours":
                        chart_path = self.chart_generator.generate_employee_hours_chart(shifts, employees)
                        self.add_chart_to_layout("Employee Hours", chart_path, row, col)
                    elif chart_type == "client_hours":
                        chart_path = self.chart_generator.generate_client_hours_chart(shifts, clients)
                        self.add_chart_to_layout("Client Hours", chart_path, row, col)
                    elif chart_type == "weekly_trends":
                        chart_path = self.chart_generator.generate_weekly_trends_chart(shifts)
                        self.add_chart_to_layout("Weekly Trends", chart_path, row, col)
                    
                    col += 1
                    if col >= 2:  # 2 charts per row
                        col = 0
                        row += 1
                        
                except Exception as e:
                    print(f"Error generating {chart_type} chart: {e}")
            
            # Update data table
            self.update_data_table(shifts, employees, clients)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update charts: {str(e)}")
    
    def clear_charts(self):
        """Clear all charts from the layout"""
        for i in reversed(range(self.charts_layout.count())):
            child = self.charts_layout.itemAt(i).widget()
            if child:
                child.setParent(None)
        self.current_charts.clear()
    
    def add_chart_to_layout(self, title: str, chart_path: str, row: int, col: int):
        """Add a chart to the charts layout"""
        if not chart_path:
            return
        
        # Create chart widget
        chart_widget = QFrame()
        chart_widget.setFrameStyle(QFrame.Shape.StyledPanel)
        chart_widget.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        chart_widget.setMaximumHeight(300)
        
        layout = QVBoxLayout(chart_widget)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: bold; font-size: 14px; text-align: center;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Chart image
        chart_label = QLabel()
        pixmap = QPixmap(chart_path)
        if not pixmap.isNull():
            # Scale pixmap to fit
            scaled_pixmap = pixmap.scaled(400, 250, Qt.AspectRatioMode.KeepAspectRatio, 
                                        Qt.TransformationMode.SmoothTransformation)
            chart_label.setPixmap(scaled_pixmap)
            chart_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            chart_label.setText("Chart could not be loaded")
            chart_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(chart_label)
        
        # Add to layout
        self.charts_layout.addWidget(chart_widget, row, col)
        self.current_charts[title] = chart_path
    
    def show_no_data_message(self):
        """Show message when no data is available"""
        message_widget = QFrame()
        message_widget.setFrameStyle(QFrame.Shape.StyledPanel)
        message_widget.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 6px;
                padding: 40px;
            }
        """)
        
        layout = QVBoxLayout(message_widget)
        
        message_label = QLabel("No data available for the selected filters")
        message_label.setStyleSheet("font-size: 16px; color: #6c757d; text-align: center;")
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message_label)
        
        suggestion_label = QLabel("Try adjusting the date range or removing filters")
        suggestion_label.setStyleSheet("font-size: 12px; color: #adb5bd; text-align: center;")
        suggestion_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(suggestion_label)
        
        self.charts_layout.addWidget(message_widget, 0, 0, 1, 2)  # Span 2 columns
    
    def update_data_table(self, shifts: List = None, employees: Dict = None, clients: Dict = None):
        """Update the data table with shift information"""
        if shifts is None:
            shifts = []
        if employees is None:
            employees = {}
        if clients is None:
            clients = {}
        
        self.data_table.setRowCount(len(shifts))
        
        for row, shift in enumerate(shifts):
            # Date
            date_str = shift.shift_date.strftime("%Y-%m-%d") if shift.shift_date else "N/A"
            self.data_table.setItem(row, 0, QTableWidgetItem(date_str))
            
            # Employee
            employee = employees.get(shift.employee_id)
            employee_name = employee.name if employee else f"ID: {shift.employee_id}"
            self.data_table.setItem(row, 1, QTableWidgetItem(employee_name))
            
            # Client
            client = clients.get(shift.client_id)
            client_name = client.name if client else f"ID: {shift.client_id}"
            self.data_table.setItem(row, 2, QTableWidgetItem(client_name))
            
            # Start time
            start_time = shift.start_time.strftime("%H:%M") if shift.start_time else "N/A"
            self.data_table.setItem(row, 3, QTableWidgetItem(start_time))
            
            # End time
            end_time = shift.end_time.strftime("%H:%M") if shift.end_time else "N/A"
            self.data_table.setItem(row, 4, QTableWidgetItem(end_time))
            
            # Duration
            duration_item = QTableWidgetItem(f"{shift.duration_hours:.1f}h")
            duration_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.data_table.setItem(row, 5, duration_item)
            
            # Status
            status_item = QTableWidgetItem(shift.status.title())
            # Color code by status
            if shift.status == "completed":
                status_item.setBackground(Qt.GlobalColor.green)
            elif shift.status == "cancelled":
                status_item.setBackground(Qt.GlobalColor.red)
            else:
                status_item.setBackground(Qt.GlobalColor.yellow)
            
            self.data_table.setItem(row, 6, status_item)
    
    def export_pdf_report(self):
        """Export current report as PDF"""
        try:
            # Get filter values
            start_date = self.start_date_edit.date().toPython()
            end_date = self.end_date_edit.date().toPython()
            employee_id = self.employee_combo.currentData()
            client_id = self.client_combo.currentData()
            report_type = self.report_type_combo.currentText().lower()
            
            # Get default save location
            default_filename = f"workforce_report_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.pdf"
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Report", default_filename, "PDF Files (*.pdf)"
            )
            
            if not file_path:
                return
            
            # Show progress bar
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.export_btn.setEnabled(False)
            
            # Create and start report generation thread
            filters = {
                'employee_id': employee_id,
                'client_id': client_id
            }
            
            self.report_thread = ReportGenerationThread(
                self.db_manager, self.pdf_generator, self.chart_generator,
                report_type, start_date, end_date, filters
            )
            
            self.report_thread.progress_updated.connect(self.update_progress)
            self.report_thread.report_generated.connect(self.on_report_generated)
            self.report_thread.error_occurred.connect(self.on_report_error)
            
            self.report_thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start report generation: {str(e)}")
            self.export_btn.setEnabled(True)
            self.progress_bar.setVisible(False)
    
    @pyqtSlot(int)
    def update_progress(self, value: int):
        """Update progress bar"""
        self.progress_bar.setValue(value)
    
    @pyqtSlot(str)
    def on_report_generated(self, file_path: str):
        """Handle successful report generation"""
        self.progress_bar.setVisible(False)
        self.export_btn.setEnabled(True)
        
        QMessageBox.information(self, "Success", f"Report saved successfully to:\n{file_path}")
        
        # Ask if user wants to open the file
        reply = QMessageBox.question(
            self, "Open Report", "Would you like to open the generated report?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            import os
            import subprocess
            import platform
            
            try:
                if platform.system() == "Windows":
                    os.startfile(file_path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", file_path])
                else:  # Linux
                    subprocess.run(["xdg-open", file_path])
            except Exception as e:
                QMessageBox.warning(self, "Warning", f"Could not open file: {str(e)}")
    
    @pyqtSlot(str)
    def on_report_error(self, error_message: str):
        """Handle report generation error"""
        self.progress_bar.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.critical(self, "Error", f"Failed to generate report:\n{error_message}")
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update buttons and labels
        self.export_btn.setText(t.get("export_pdf", "Export PDF Report"))
        self.update_btn.setText(t.get("update_charts", "Update Charts"))
        
        # Update table headers
        headers = [
            t.get("date", "Date"),
            t.get("employee", "Employee"),
            t.get("client", "Client"), 
            t.get("start_time", "Start Time"),
            t.get("end_time", "End Time"),
            t.get("duration", "Duration"),
            t.get("status", "Status")
        ]
        self.data_table.setHorizontalHeaderLabels(headers)
        
        # Refresh to update dynamic content
        self.update_charts()
