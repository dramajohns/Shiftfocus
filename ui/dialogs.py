"""
Dialog windows for adding and editing employees, clients, and shifts
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                            QLabel, QLineEdit, QTextEdit, QComboBox, QPushButton,
                            QDateEdit, QTimeEdit, QSpinBox, QDialogButtonBox,
                            QMessageBox, QGroupBox, QCheckBox, QFrame)
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtGui import QFont
from datetime import datetime, date, time
from typing import Optional

from database.database_manager import DatabaseManager
from database.models import Employee, Client, Shift
from utils.translations import TranslationManager

class BaseDialog(QDialog):
    """Base dialog class with common functionality"""
    
    def __init__(self, parent=None, title: str = "Dialog"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(400)
        
        # Set common style
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 5px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QLineEdit, QTextEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox {
                border: 1px solid #ced4da;
                border-radius: 4px;
                padding: 6px;
                background-color: white;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus {
                border-color: #80bdff;
            }
        """)

class EmployeeDialog(BaseDialog):
    """Dialog for adding/editing employees"""
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager, 
                 employee: Optional[Employee] = None):
        super().__init__(title="Add Employee" if employee is None else "Edit Employee")
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        self.employee = employee
        self.is_edit_mode = employee is not None
        
        self.setup_ui()
        
        if self.is_edit_mode:
            self.populate_fields()
    
    def setup_ui(self):
        """Set up the employee dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Personal Information Group
        personal_group = QGroupBox("Personal Information")
        personal_layout = QFormLayout(personal_group)
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter full name")
        personal_layout.addRow("Full Name *:", self.name_edit)
        
        self.contact_edit = QLineEdit()
        self.contact_edit.setPlaceholderText("Phone number or email")
        personal_layout.addRow("Contact:", self.contact_edit)
        
        self.position_combo = QComboBox()
        self.position_combo.setEditable(True)
        self.position_combo.addItems([
            "Cleaner",
            "Senior Cleaner", 
            "Team Leader",
            "Supervisor",
            "Manager"
        ])
        personal_layout.addRow("Position:", self.position_combo)
        
        layout.addWidget(personal_group)
        
        # Work Information Group
        work_group = QGroupBox("Work Information")
        work_layout = QFormLayout(work_group)
        
        # Availability (simplified - could be more complex)
        self.availability_edit = QTextEdit()
        self.availability_edit.setPlaceholderText("e.g., Monday-Friday 9AM-5PM, Weekends available")
        self.availability_edit.setMaximumHeight(80)
        work_layout.addRow("Availability:", self.availability_edit)
        
        layout.addWidget(work_group)
        
        # Notes Group
        notes_group = QGroupBox("Additional Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Any additional information about the employee...")
        self.notes_edit.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_edit)
        
        layout.addWidget(notes_group)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept_dialog)
        button_box.rejected.connect(self.reject)
        
        # Style the buttons
        ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setText("Save" if self.is_edit_mode else "Add Employee")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        cancel_button = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        layout.addWidget(button_box)
        
        # Set focus to name field
        self.name_edit.setFocus()
    
    def populate_fields(self):
        """Populate fields with employee data for editing"""
        if self.employee:
            self.name_edit.setText(self.employee.name or "")
            self.contact_edit.setText(self.employee.contact or "")
            self.position_combo.setCurrentText(self.employee.position or "")
            self.availability_edit.setPlainText(self.employee.availability or "")
            self.notes_edit.setPlainText(self.employee.notes or "")
    
    def accept_dialog(self):
        """Handle dialog acceptance"""
        # Validate required fields
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Validation Error", "Employee name is required.")
            self.name_edit.setFocus()
            return
        
        try:
            # Create or update employee object
            if self.is_edit_mode:
                employee = self.employee
            else:
                employee = Employee()
            
            employee.name = self.name_edit.text().strip()
            employee.contact = self.contact_edit.text().strip()
            employee.position = self.position_combo.currentText().strip()
            employee.availability = self.availability_edit.toPlainText().strip()
            employee.notes = self.notes_edit.toPlainText().strip()
            
            # Save to database
            if self.is_edit_mode:
                success = self.db_manager.update_employee(employee)
                action = "updated"
            else:
                employee_id = self.db_manager.add_employee(employee)
                success = employee_id is not None
                action = "added"
            
            if success:
                QMessageBox.information(self, "Success", f"Employee {action} successfully.")
                self.accept()
            else:
                QMessageBox.critical(self, "Error", f"Failed to {action[:-1]} employee.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")

class ClientDialog(BaseDialog):
    """Dialog for adding/editing clients"""
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager,
                 client: Optional[Client] = None):
        super().__init__(title="Add Client" if client is None else "Edit Client")
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        self.client = client
        self.is_edit_mode = client is not None
        
        self.setup_ui()
        
        if self.is_edit_mode:
            self.populate_fields()
    
    def setup_ui(self):
        """Set up the client dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Basic Information Group
        basic_group = QGroupBox("Basic Information")
        basic_layout = QFormLayout(basic_group)
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter client/company name")
        basic_layout.addRow("Client Name *:", self.name_edit)
        
        self.location_edit = QLineEdit()
        self.location_edit.setPlaceholderText("Address or location")
        basic_layout.addRow("Location:", self.location_edit)
        
        self.contact_edit = QLineEdit()
        self.contact_edit.setPlaceholderText("Phone number or email")
        basic_layout.addRow("Contact:", self.contact_edit)
        
        layout.addWidget(basic_group)
        
        # Service Information Group
        service_group = QGroupBox("Service Information")
        service_layout = QFormLayout(service_group)
        
        self.frequency_combo = QComboBox()
        self.frequency_combo.setEditable(True)
        self.frequency_combo.addItems([
            "Daily",
            "Weekly",
            "Bi-weekly",
            "Monthly",
            "As needed",
            "One-time"
        ])
        service_layout.addRow("Cleaning Frequency:", self.frequency_combo)
        
        layout.addWidget(service_group)
        
        # Notes Group
        notes_group = QGroupBox("Additional Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Special instructions, access codes, preferences, etc...")
        self.notes_edit.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_edit)
        
        layout.addWidget(notes_group)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept_dialog)
        button_box.rejected.connect(self.reject)
        
        # Style the buttons
        ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setText("Save" if self.is_edit_mode else "Add Client")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        cancel_button = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        layout.addWidget(button_box)
        
        # Set focus to name field
        self.name_edit.setFocus()
    
    def populate_fields(self):
        """Populate fields with client data for editing"""
        if self.client:
            self.name_edit.setText(self.client.name or "")
            self.location_edit.setText(self.client.location or "")
            self.contact_edit.setText(self.client.contact or "")
            self.frequency_combo.setCurrentText(self.client.cleaning_frequency or "")
            self.notes_edit.setPlainText(self.client.notes or "")
    
    def accept_dialog(self):
        """Handle dialog acceptance"""
        # Validate required fields
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Validation Error", "Client name is required.")
            self.name_edit.setFocus()
            return
        
        try:
            # Create or update client object
            if self.is_edit_mode:
                client = self.client
            else:
                client = Client()
            
            client.name = self.name_edit.text().strip()
            client.location = self.location_edit.text().strip()
            client.contact = self.contact_edit.text().strip()
            client.cleaning_frequency = self.frequency_combo.currentText().strip()
            client.notes = self.notes_edit.toPlainText().strip()
            
            # Save to database
            if self.is_edit_mode:
                success = self.db_manager.update_client(client)
                action = "updated"
            else:
                client_id = self.db_manager.add_client(client)
                success = client_id is not None
                action = "added"
            
            if success:
                QMessageBox.information(self, "Success", f"Client {action} successfully.")
                self.accept()
            else:
                QMessageBox.critical(self, "Error", f"Failed to {action[:-1]} client.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")

class ShiftDialog(BaseDialog):
    """Dialog for adding/editing shifts"""
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager,
                 employee_id: int = None, client_id: int = None, shift_date: date = None,
                 shift: Optional[Shift] = None):
        super().__init__(title="Add Shift" if shift is None else "Edit Shift")
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        self.shift = shift
        self.is_edit_mode = shift is not None
        
        # Pre-filled values for new shifts
        self.preset_employee_id = employee_id
        self.preset_client_id = client_id
        self.preset_date = shift_date
        
        self.employees = {}
        self.clients = {}
        
        self.setup_ui()
        self.load_data()
        
        if self.is_edit_mode:
            self.populate_fields()
        else:
            self.set_presets()
    
    def setup_ui(self):
        """Set up the shift dialog UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Assignment Group
        assignment_group = QGroupBox("Assignment")
        assignment_layout = QFormLayout(assignment_group)
        
        self.employee_combo = QComboBox()
        assignment_layout.addRow("Employee *:", self.employee_combo)
        
        self.client_combo = QComboBox()
        assignment_layout.addRow("Client *:", self.client_combo)
        
        layout.addWidget(assignment_group)
        
        # Schedule Group
        schedule_group = QGroupBox("Schedule")
        schedule_layout = QFormLayout(schedule_group)
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        schedule_layout.addRow("Date *:", self.date_edit)
        
        self.start_time_edit = QTimeEdit()
        self.start_time_edit.setTime(QTime(9, 0))  # Default 9:00 AM
        self.start_time_edit.setDisplayFormat("HH:mm")
        schedule_layout.addRow("Start Time *:", self.start_time_edit)
        
        self.end_time_edit = QTimeEdit()
        self.end_time_edit.setTime(QTime(17, 0))  # Default 5:00 PM
        self.end_time_edit.setDisplayFormat("HH:mm")
        schedule_layout.addRow("End Time *:", self.end_time_edit)
        
        # Duration (calculated automatically)
        self.duration_label = QLabel("8.0 hours")
        self.duration_label.setStyleSheet("color: #6c757d; font-weight: bold;")
        schedule_layout.addRow("Duration:", self.duration_label)
        
        layout.addWidget(schedule_group)
        
        # Status Group
        status_group = QGroupBox("Status")
        status_layout = QFormLayout(status_group)
        
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Scheduled", "Completed", "Cancelled"])
        status_layout.addRow("Status:", self.status_combo)
        
        layout.addWidget(status_group)
        
        # Notes Group
        notes_group = QGroupBox("Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Special instructions or notes for this shift...")
        self.notes_edit.setMaximumHeight(80)
        notes_layout.addWidget(self.notes_edit)
        
        layout.addWidget(notes_group)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept_dialog)
        button_box.rejected.connect(self.reject)
        
        # Style the buttons
        ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setText("Save" if self.is_edit_mode else "Add Shift")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        cancel_button = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        layout.addWidget(button_box)
        
        # Connect time change signals to update duration
        self.start_time_edit.timeChanged.connect(self.update_duration)
        self.end_time_edit.timeChanged.connect(self.update_duration)
    
    def load_data(self):
        """Load employees and clients from database"""
        try:
            # Load employees
            employees = self.db_manager.get_employees()
            self.employees = {emp.id: emp for emp in employees}
            
            self.employee_combo.clear()
            for employee in employees:
                self.employee_combo.addItem(employee.name, employee.id)
            
            # Load clients
            clients = self.db_manager.get_clients()
            self.clients = {client.id: client for client in clients}
            
            self.client_combo.clear()
            for client in clients:
                self.client_combo.addItem(client.name, client.id)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load data: {str(e)}")
    
    def set_presets(self):
        """Set preset values for new shift"""
        if self.preset_employee_id:
            employee_index = self.employee_combo.findData(self.preset_employee_id)
            if employee_index >= 0:
                self.employee_combo.setCurrentIndex(employee_index)
        
        if self.preset_client_id:
            client_index = self.client_combo.findData(self.preset_client_id)
            if client_index >= 0:
                self.client_combo.setCurrentIndex(client_index)
        
        if self.preset_date:
            self.date_edit.setDate(QDate.fromString(self.preset_date.isoformat(), "yyyy-MM-dd"))
    
    def populate_fields(self):
        """Populate fields with shift data for editing"""
        if self.shift:
            # Set employee
            employee_index = self.employee_combo.findData(self.shift.employee_id)
            if employee_index >= 0:
                self.employee_combo.setCurrentIndex(employee_index)
            
            # Set client
            client_index = self.client_combo.findData(self.shift.client_id)
            if client_index >= 0:
                self.client_combo.setCurrentIndex(client_index)
            
            # Set date
            if self.shift.shift_date:
                q_date = QDate.fromString(self.shift.shift_date.isoformat(), "yyyy-MM-dd")
                self.date_edit.setDate(q_date)
            
            # Set times
            if self.shift.start_time:
                q_time = QTime.fromString(self.shift.start_time.strftime("%H:%M"), "HH:mm")
                self.start_time_edit.setTime(q_time)
            
            if self.shift.end_time:
                q_time = QTime.fromString(self.shift.end_time.strftime("%H:%M"), "HH:mm")
                self.end_time_edit.setTime(q_time)
            
            # Set status
            status_index = self.status_combo.findText(self.shift.status.title())
            if status_index >= 0:
                self.status_combo.setCurrentIndex(status_index)
            
            # Set notes
            self.notes_edit.setPlainText(self.shift.notes or "")
            
            # Update duration
            self.update_duration()
    
    def update_duration(self):
        """Calculate and display shift duration"""
        start_time = self.start_time_edit.time()
        end_time = self.end_time_edit.time()
        
        # Convert to minutes for calculation
        start_minutes = start_time.hour() * 60 + start_time.minute()
        end_minutes = end_time.hour() * 60 + end_time.minute()
        
        # Handle overnight shifts
        if end_minutes <= start_minutes:
            end_minutes += 24 * 60  # Add 24 hours
        
        duration_minutes = end_minutes - start_minutes
        duration_hours = duration_minutes / 60.0
        
        self.duration_label.setText(f"{duration_hours:.1f} hours")
    
    def accept_dialog(self):
        """Handle dialog acceptance"""
        # Validate required fields
        if self.employee_combo.currentData() is None:
            QMessageBox.warning(self, "Validation Error", "Please select an employee.")
            return
        
        if self.client_combo.currentData() is None:
            QMessageBox.warning(self, "Validation Error", "Please select a client.")
            return
        
        # Validate times
        start_time = self.start_time_edit.time()
        end_time = self.end_time_edit.time()
        
        if start_time >= end_time:
            QMessageBox.warning(self, "Validation Error", 
                              "End time must be after start time.\n"
                              "For overnight shifts, please use separate shift entries.")
            return
        
        try:
            # Create or update shift object
            if self.is_edit_mode:
                shift = self.shift
            else:
                shift = Shift()
            
            shift.employee_id = self.employee_combo.currentData()
            shift.client_id = self.client_combo.currentData()
            shift.shift_date = self.date_edit.date().toPython()
            shift.start_time = self.start_time_edit.time().toPython()
            shift.end_time = self.end_time_edit.time().toPython()
            
            # Calculate duration
            start_minutes = shift.start_time.hour * 60 + shift.start_time.minute
            end_minutes = shift.end_time.hour * 60 + shift.end_time.minute
            duration_minutes = end_minutes - start_minutes
            shift.duration_hours = duration_minutes / 60.0
            
            shift.status = self.status_combo.currentText().lower()
            shift.notes = self.notes_edit.toPlainText().strip()
            
            # Save to database
            if self.is_edit_mode:
                success = self.db_manager.update_shift(shift)
                action = "updated"
            else:
                shift_id = self.db_manager.add_shift(shift)
                success = shift_id is not None
                action = "added"
            
            if success:
                QMessageBox.information(self, "Success", f"Shift {action} successfully.")
                self.accept()
            else:
                QMessageBox.critical(self, "Error", f"Failed to {action[:-1]} shift.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
