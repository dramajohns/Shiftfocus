"""
Client management widget for adding, editing, and viewing client data
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                            QTableWidgetItem, QPushButton, QHeaderView, QFrame,
                            QLabel, QLineEdit, QTextEdit, QComboBox, QMessageBox,
                            QAbstractItemView, QSplitter, QGroupBox, QFormLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import List, Optional

from database.database_manager import DatabaseManager
from database.models import Client
from utils.translations import TranslationManager
from .dialogs import ClientDialog

class ClientWidget(QWidget):
    """Main widget for client management"""
    
    data_changed = pyqtSignal()
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        
        self.clients = []
        self.selected_client = None
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Set up the client management UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Client Management")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Action buttons
        self.add_btn = QPushButton("Add Client")
        self.edit_btn = QPushButton("Edit Client")
        self.delete_btn = QPushButton("Delete Client")
        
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
        
        # Left panel - Client list
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Client details
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setSizes([800, 400])
        
        layout.addWidget(splitter)
        
        self.setup_connections()
    
    def create_left_panel(self) -> QWidget:
        """Create the left panel with client table"""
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
        self.search_edit.setPlaceholderText("Search clients by name, location, or contact...")
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)
        layout.addLayout(search_layout)
        
        # Client table
        self.client_table = QTableWidget()
        self.client_table.setAlternatingRowColors(True)
        self.client_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.client_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        
        # Set up columns
        columns = ["Name", "Location", "Contact", "Frequency", "Status"]
        self.client_table.setColumnCount(len(columns))
        self.client_table.setHorizontalHeaderLabels(columns)
        
        # Configure headers
        header = self.client_table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Name column
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.client_table)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with client details"""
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
        details_title = QLabel("Client Details")
        details_title.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 15px;")
        layout.addWidget(details_title)
        
        # Client info group
        info_group = QGroupBox("Contact Information")
        info_layout = QFormLayout(info_group)
        
        self.detail_name = QLabel("Not selected")
        self.detail_contact = QLabel("Not selected")
        self.detail_location = QLabel("Not selected")
        self.detail_frequency = QLabel("Not selected")
        
        info_layout.addRow("Name:", self.detail_name)
        info_layout.addRow("Contact:", self.detail_contact)
        info_layout.addRow("Location:", self.detail_location)
        info_layout.addRow("Frequency:", self.detail_frequency)
        
        layout.addWidget(info_group)
        
        # Service stats group
        stats_group = QGroupBox("Service Statistics")
        stats_layout = QFormLayout(stats_group)
        
        self.detail_total_hours = QLabel("0.0")
        self.detail_weekly_hours = QLabel("0.0")
        self.detail_assigned_employees = QLabel("0")
        self.detail_last_service = QLabel("Never")
        
        stats_layout.addRow("Total Hours:", self.detail_total_hours)
        stats_layout.addRow("This Week:", self.detail_weekly_hours)
        stats_layout.addRow("Assigned Employees:", self.detail_assigned_employees)
        stats_layout.addRow("Last Service:", self.detail_last_service)
        
        layout.addWidget(stats_group)
        
        # Notes group
        notes_group = QGroupBox("Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.detail_notes = QLabel("No notes available")
        self.detail_notes.setWordWrap(True)
        self.detail_notes.setStyleSheet("background-color: #f8f9fa; padding: 8px; border-radius: 4px;")
        
        notes_layout.addWidget(self.detail_notes)
        layout.addWidget(notes_group)
        
        # Recent services group
        services_group = QGroupBox("Recent Services")
        services_layout = QVBoxLayout(services_group)
        
        self.detail_recent_services = QLabel("No recent services")
        self.detail_recent_services.setWordWrap(True)
        self.detail_recent_services.setStyleSheet("background-color: #f8f9fa; padding: 8px; border-radius: 4px;")
        
        services_layout.addWidget(self.detail_recent_services)
        layout.addWidget(services_group)
        
        layout.addStretch()
        
        return panel
    
    def setup_connections(self):
        """Set up signal connections"""
        self.add_btn.clicked.connect(self.add_client)
        self.edit_btn.clicked.connect(self.edit_client)
        self.delete_btn.clicked.connect(self.delete_client)
        
        self.client_table.selectionModel().selectionChanged.connect(self.on_selection_changed)
        self.client_table.cellDoubleClicked.connect(self.edit_client)
        
        self.search_edit.textChanged.connect(self.filter_clients)
    
    def refresh_data(self):
        """Refresh client data from database"""
        try:
            self.clients = self.db_manager.get_clients()
            self.update_client_table()
            self.update_client_details()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh client data: {str(e)}")
    
    def update_client_table(self):
        """Update the client table with current data"""
        # Filter clients based on search
        search_text = self.search_edit.text().lower()
        filtered_clients = []
        
        for client in self.clients:
            if (search_text in client.name.lower() or
                search_text in (client.location or "").lower() or
                search_text in (client.contact or "").lower()):
                filtered_clients.append(client)
        
        # Set table size
        self.client_table.setRowCount(len(filtered_clients))
        
        # Populate table
        for row, client in enumerate(filtered_clients):
            # Name
            name_item = QTableWidgetItem(client.name)
            name_item.setData(Qt.ItemDataRole.UserRole, client.id)
            self.client_table.setItem(row, 0, name_item)
            
            # Location
            location_item = QTableWidgetItem(client.location or "N/A")
            self.client_table.setItem(row, 1, location_item)
            
            # Contact
            contact_item = QTableWidgetItem(client.contact or "N/A")
            self.client_table.setItem(row, 2, contact_item)
            
            # Frequency
            frequency_item = QTableWidgetItem(client.cleaning_frequency or "N/A")
            self.client_table.setItem(row, 3, frequency_item)
            
            # Status (active/inactive based on recent activity)
            status_item = QTableWidgetItem("Active")  # Simplified for now
            self.client_table.setItem(row, 4, status_item)
    
    def update_client_details(self):
        """Update the client details panel"""
        if not self.selected_client:
            # Reset to default state
            self.detail_name.setText("Not selected")
            self.detail_contact.setText("Not selected")
            self.detail_location.setText("Not selected")
            self.detail_frequency.setText("Not selected")
            self.detail_total_hours.setText("0.0")
            self.detail_weekly_hours.setText("0.0")
            self.detail_assigned_employees.setText("0")
            self.detail_last_service.setText("Never")
            self.detail_notes.setText("No notes available")
            self.detail_recent_services.setText("No recent services")
            return
        
        # Update with selected client data
        client = self.selected_client
        
        self.detail_name.setText(client.name or "N/A")
        self.detail_contact.setText(client.contact or "N/A")
        self.detail_location.setText(client.location or "N/A")
        self.detail_frequency.setText(client.cleaning_frequency or "N/A")
        
        # Calculate total hours for this client
        total_hours = self.db_manager.get_client_hours(client.id)
        self.detail_total_hours.setText(f"{total_hours:.1f} hours")
        
        # Calculate weekly hours (current week)
        from datetime import date, timedelta
        today = date.today()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        weekly_hours = self.db_manager.get_client_hours(client.id, start_of_week, end_of_week)
        self.detail_weekly_hours.setText(f"{weekly_hours:.1f} hours")
        
        # Count assigned employees (from shifts)
        shifts = self.db_manager.get_shifts()
        assigned_employees = len(set(shift.employee_id for shift in shifts if shift.client_id == client.id))
        self.detail_assigned_employees.setText(str(assigned_employees))
        
        # Find last service date
        client_shifts = [shift for shift in shifts if shift.client_id == client.id and shift.status == "completed"]
        if client_shifts:
            last_shift = max(client_shifts, key=lambda x: x.shift_date or date.min)
            self.detail_last_service.setText(last_shift.shift_date.strftime("%B %d, %Y") if last_shift.shift_date else "Unknown")
        else:
            self.detail_last_service.setText("Never")
        
        # Notes
        self.detail_notes.setText(client.notes if client.notes else "No notes available")
        
        # Recent services (last 5 completed shifts)
        recent_shifts = [shift for shift in client_shifts if shift.shift_date]
        recent_shifts.sort(key=lambda x: x.shift_date, reverse=True)
        
        if recent_shifts[:5]:
            employees = {emp.id: emp for emp in self.db_manager.get_employees()}
            recent_text = ""
            for shift in recent_shifts[:5]:
                employee = employees.get(shift.employee_id)
                employee_name = employee.name if employee else "Unknown"
                date_str = shift.shift_date.strftime("%m/%d/%Y") if shift.shift_date else "Unknown"
                recent_text += f"• {date_str} - {employee_name} ({shift.duration_hours:.1f}h)\n"
            
            self.detail_recent_services.setText(recent_text.strip())
        else:
            self.detail_recent_services.setText("No recent services")
    
    def filter_clients(self, search_text: str):
        """Filter clients based on search text"""
        self.update_client_table()
    
    def on_selection_changed(self, selected, deselected):
        """Handle client selection change"""
        selection = self.client_table.selectionModel().selectedRows()
        
        if selection:
            row = selection[0].row()
            item = self.client_table.item(row, 0)
            client_id = item.data(Qt.ItemDataRole.UserRole)
            
            # Find selected client
            self.selected_client = next(
                (client for client in self.clients if client.id == client_id), None
            )
            
            # Enable edit/delete buttons
            self.edit_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
        else:
            self.selected_client = None
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
        
        self.update_client_details()
    
    def add_client(self):
        """Show add client dialog"""
        dialog = ClientDialog(self.db_manager, self.translation_manager)
        if dialog.exec() == dialog.DialogCode.Accepted:
            self.refresh_data()
            self.data_changed.emit()
    
    def edit_client(self):
        """Show edit client dialog"""
        if not self.selected_client:
            return
        
        dialog = ClientDialog(self.db_manager, self.translation_manager, self.selected_client)
        if dialog.exec() == dialog.DialogCode.Accepted:
            self.refresh_data()
            self.data_changed.emit()
    
    def delete_client(self):
        """Delete selected client"""
        if not self.selected_client:
            return
        
        # Confirm deletion
        reply = QMessageBox.question(
            self, "Confirm Deletion",
            f"Are you sure you want to delete client '{self.selected_client.name}'?\n"
            "This will also delete all associated shifts.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if self.db_manager.delete_client(self.selected_client.id):
                    QMessageBox.information(self, "Success", "Client deleted successfully.")
                    self.refresh_data()
                    self.data_changed.emit()
                else:
                    QMessageBox.critical(self, "Error", "Failed to delete client.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error deleting client: {str(e)}")
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update buttons
        self.add_btn.setText(t.get("add_client", "Add Client"))
        self.edit_btn.setText(t.get("edit_client", "Edit Client"))
        self.delete_btn.setText(t.get("delete_client", "Delete Client"))
        
        # Update search placeholder
        self.search_edit.setPlaceholderText(
            t.get("search_clients", "Search clients by name, location, or contact...")
        )
        
        # Update table headers
        headers = [
            t.get("name", "Name"),
            t.get("location", "Location"), 
            t.get("contact", "Contact"),
            t.get("frequency", "Frequency"),
            t.get("status", "Status")
        ]
        self.client_table.setHorizontalHeaderLabels(headers)
        
        # Refresh data to update dynamic content
        self.update_client_table()
        self.update_client_details()
