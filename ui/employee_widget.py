"""
Employee management widget for adding, editing, and viewing employee data
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                            QTableWidgetItem, QPushButton, QHeaderView, QFrame,
                            QLabel, QLineEdit, QTextEdit, QComboBox, QMessageBox,
                            QAbstractItemView, QSplitter, QGroupBox, QFormLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import List, Optional

from database.database_manager import DatabaseManager
from database.models import Employee
from utils.translations import TranslationManager
from .dialogs import EmployeeDialog

class EmployeeWidget(QWidget):
    """Main widget for employee management"""
    
    data_changed = pyqtSignal()
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        
        self.employees = []
        self.selected_employee = None
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Set up the employee management UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Employee Management")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Action buttons
        self.add_btn = QPushButton("Add Employee")
        self.edit_btn = QPushButton("Edit Employee")
        self.delete_btn = QPushButton("Delete Employee")
        
        button_style = """
            QPushButton {
                padding: 8px 16px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
            }
        """
        
        self.add_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #28a745;
                color: white;
                border: 1px solid #28a745;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        self.edit_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #007bff;
                color: white;
                border: 1px solid #007bff;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        
        self.delete_btn.setStyleSheet(button_style + """
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: 1px solid #dc3545;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        
        # Initially disable edit and delete buttons
        self.edit_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        
        header_layout.addWidget(self.add_btn)
        header_layout.addWidget(self.edit_btn)
        header_layout.addWidget(self.delete_btn)
        
        layout.addLayout(header_layout)
        
        # Main content area with splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - Employee list
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Employee details
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setSizes([800, 400])
        
        layout.addWidget(splitter)
        
        self.setup_connections()
    
    def create_left_panel(self) -> QWidget:
        """Create the left panel with employee table"""
        panel = QFrame()
        panel.setFrameStyle(QFrame.Shape.StyledPanel)
        panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search employees by name, position, or contact...")
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)
        layout.addLayout(search_layout)
        
        # Employee table
        self.employee_table = QTableWidget()
        self.employee_table.setAlternatingRowColors(True)
        self.employee_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.employee_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        
        # Set up columns
        columns = ["Name", "Position", "Contact", "Total Hours", "Status"]
        self.employee_table.setColumnCount(len(columns))
        self.employee_table.setHorizontalHeaderLabels(columns)
        
        # Configure headers
        header = self.employee_table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Name column
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.employee_table)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with employee details"""
        panel = QFrame()
        panel.setFrameStyle(QFrame.Shape.StyledPanel)
        panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)
        panel.setMinimumWidth(350)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Details title
        details_title = QLabel("Employee Details")
        details_title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 15px;")
        layout.addWidget(details_title)
        
        # Employee info group
        info_group = QGroupBox("Personal Information")
        info_layout = QFormLayout(info_group)
        
        self.detail_name = QLabel("Not selected")
        self.detail_contact = QLabel("Not selected")
        self.detail_position = QLabel("Not selected")
        
        info_layout.addRow("Name:", self.detail_name)
        info_layout.addRow("Contact:", self.detail_contact)
        info_layout.addRow("Position:", self.detail_position)
        
        layout.addWidget(info_group)
        
        # Work stats group
        stats_group = QGroupBox("Work Statistics")
        stats_layout = QFormLayout(stats_group)
        
        self.detail_total_hours = QLabel("0.0")
        self.detail_weekly_hours = QLabel("0.0")
        self.detail_assigned_clients = QLabel("0")
        
        stats_layout.addRow("Total Hours:", self.detail_total_hours)
        stats_layout.addRow("This Week:", self.detail_weekly_hours)
        stats_layout.addRow("Assigned Clients:", self.detail_assigned_clients)
        
        layout.addWidget(stats_group)
        
        # Notes group
        notes_group = QGroupBox("Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.detail_notes = QLabel("No notes available")
        self.detail_notes.setWordWrap(True)
        self.detail_notes.setStyleSheet("background-color: #f8f9fa; padding: 8px; border-radius: 4px;")
        
        notes_layout.addWidget(self.detail_notes)
        layout.addWidget(notes_group)
        
        # Availability group
        availability_group = QGroupBox("Availability")
        availability_layout = QVBoxLayout(availability_group)
        
        self.detail_availability = QLabel("Not specified")
        self.detail_availability.setWordWrap(True)
        self.detail_availability.setStyleSheet("background-color: #f8f9fa; padding: 8px; border-radius: 4px;")
        
        availability_layout.addWidget(self.detail_availability)
        layout.addWidget(availability_group)
        
        layout.addStretch()
        
        return panel
    
    def setup_connections(self):
        """Set up signal connections"""
        self.add_btn.clicked.connect(self.add_employee)
        self.edit_btn.clicked.connect(self.edit_employee)
        self.delete_btn.clicked.connect(self.delete_employee)
        
        self.employee_table.selectionModel().selectionChanged.connect(self.on_selection_changed)
        self.employee_table.cellDoubleClicked.connect(self.edit_employee)
        
        self.search_edit.textChanged.connect(self.filter_employees)
    
    def refresh_data(self):
        """Refresh employee data from database"""
        try:
            self.employees = self.db_manager.get_employees()
            self.update_employee_table()
            self.update_employee_details()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh employee data: {str(e)}")
    
    def update_employee_table(self):
        """Update the employee table with current data"""
        # Filter employees based on search
        search_text = self.search_edit.text().lower()
        filtered_employees = []
        
        for employee in self.employees:
            if (search_text in employee.name.lower() or
                search_text in employee.position.lower() or
                search_text in employee.contact.lower()):
                filtered_employees.append(employee)
        
        # Set table size
        self.employee_table.setRowCount(len(filtered_employees))
        
        # Populate table
        for row, employee in enumerate(filtered_employees):
            # Name
            name_item = QTableWidgetItem(employee.name)
            name_item.setData(Qt.ItemDataRole.UserRole, employee.id)
            self.employee_table.setItem(row, 0, name_item)
            
            # Position
            position_item = QTableWidgetItem(employee.position or "N/A")
            self.employee_table.setItem(row, 1, position_item)
            
            # Contact
            contact_item = QTableWidgetItem(employee.contact or "N/A")
            self.employee_table.setItem(row, 2, contact_item)
            
            # Total hours
            hours_item = QTableWidgetItem(f"{employee.total_hours:.1f}")
            hours_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.employee_table.setItem(row, 3, hours_item)
            
            # Status (active/inactive based on recent activity)
            status_item = QTableWidgetItem("Active")  # Simplified for now
            self.employee_table.setItem(row, 4, status_item)
    
    def update_employee_details(self):
        """Update the employee details panel"""
        if not self.selected_employee:
            # Reset to default state
            self.detail_name.setText("Not selected")
            self.detail_contact.setText("Not selected")
            self.detail_position.setText("Not selected")
            self.detail_total_hours.setText("0.0")
            self.detail_weekly_hours.setText("0.0")
            self.detail_assigned_clients.setText("0")
            self.detail_notes.setText("No notes available")
            self.detail_availability.setText("Not specified")
            return
        
        # Update with selected employee data
        employee = self.selected_employee
        
        self.detail_name.setText(employee.name or "N/A")
        self.detail_contact.setText(employee.contact or "N/A")
        self.detail_position.setText(employee.position or "N/A")
        self.detail_total_hours.setText(f"{employee.total_hours:.1f} hours")
        
        # Calculate weekly hours (current week)
        from datetime import date, timedelta
        today = date.today()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        weekly_hours = self.db_manager.get_employee_hours(employee.id, start_of_week, end_of_week)
        self.detail_weekly_hours.setText(f"{weekly_hours:.1f} hours")
        
        # Count assigned clients (simplified - would need proper assignment tracking)
        shifts = self.db_manager.get_shifts()
        assigned_clients = len(set(shift.client_id for shift in shifts if shift.employee_id == employee.id))
        self.detail_assigned_clients.setText(str(assigned_clients))
        
        # Notes
        self.detail_notes.setText(employee.notes if employee.notes else "No notes available")
        
        # Availability
        self.detail_availability.setText(employee.availability if employee.availability else "Not specified")
    
    def filter_employees(self, search_text: str):
        """Filter employees based on search text"""
        self.update_employee_table()
    
    def on_selection_changed(self, selected, deselected):
        """Handle employee selection change"""
        selection = self.employee_table.selectionModel().selectedRows()
        
        if selection:
            row = selection[0].row()
            item = self.employee_table.item(row, 0)
            employee_id = item.data(Qt.ItemDataRole.UserRole)
            
            # Find selected employee
            self.selected_employee = next(
                (emp for emp in self.employees if emp.id == employee_id), None
            )
            
            # Enable edit/delete buttons
            self.edit_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
        else:
            self.selected_employee = None
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
        
        self.update_employee_details()
    
    def add_employee(self):
        """Show add employee dialog"""
        dialog = EmployeeDialog(self.db_manager, self.translation_manager)
        if dialog.exec() == dialog.DialogCode.Accepted:
            self.refresh_data()
            self.data_changed.emit()
    
    def edit_employee(self):
        """Show edit employee dialog"""
        if not self.selected_employee:
            return
        
        dialog = EmployeeDialog(self.db_manager, self.translation_manager, self.selected_employee)
        if dialog.exec() == dialog.DialogCode.Accepted:
            self.refresh_data()
            self.data_changed.emit()
    
    def delete_employee(self):
        """Delete selected employee"""
        if not self.selected_employee:
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self, "Confirm Deletion",
            f"Are you sure you want to delete employee '{self.selected_employee.name}'?\n"
            "This will also delete all associated shifts.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if self.db_manager.delete_employee(self.selected_employee.id):
                    QMessageBox.information(self, "Success", "Employee deleted successfully.")
                    self.refresh_data()
                    self.data_changed.emit()
                else:
                    QMessageBox.critical(self, "Error", "Failed to delete employee.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error deleting employee: {str(e)}")
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update buttons
        self.add_btn.setText(t.get("add_employee", "Add Employee"))
        self.edit_btn.setText(t.get("edit_employee", "Edit Employee"))
        self.delete_btn.setText(t.get("delete_employee", "Delete Employee"))
        
        # Update search placeholder
        self.search_edit.setPlaceholderText(
            t.get("search_employees", "Search employees by name, position, or contact...")
        )
        
        # Update table headers
        headers = [
            t.get("name", "Name"),
            t.get("position", "Position"), 
            t.get("contact", "Contact"),
            t.get("total_hours", "Total Hours"),
            t.get("status", "Status")
        ]
        self.employee_table.setHorizontalHeaderLabels(headers)
        
        # Refresh data to update dynamic content
        self.update_employee_table()
        self.update_employee_details()
