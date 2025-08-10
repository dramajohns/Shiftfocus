"""
Schedule widget with drag-and-drop functionality for managing shifts
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QPushButton, QComboBox, QTableWidget,
                            QTableWidgetItem, QFrame, QScrollArea, QSplitter,
                            QCalendarWidget, QTimeEdit, QSpinBox, QTextEdit,
                            QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt, pyqtSignal, QTime, QDate
from PyQt6.QtGui import QFont, QColor, QPalette, QDragEnterEvent, QDropEvent
from datetime import datetime, date, time, timedelta
from typing import List, Dict, Optional

from database.database_manager import DatabaseManager
from database.models import Shift, Employee, Client
from utils.translations import TranslationManager
from .dialogs import ShiftDialog

class ScheduleTableWidget(QTableWidget):
    """Custom table widget with drag-and-drop support"""
    
    shift_dropped = pyqtSignal(int, int, int, int)  # employee_id, client_id, day, hour
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DropOnly)
        self.employees = {}
        self.clients = {}
        
    def set_data(self, employees: Dict[int, Employee], clients: Dict[int, Client]):
        """Set employee and client data for drag-and-drop operations"""
        self.employees = employees
        self.clients = clients
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event"""
        if event.mimeData().hasText():
            event.accept()
        else:
            event.ignore()
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event"""
        if event.mimeData().hasText():
            # Parse dropped data (format: "type:id")
            data = event.mimeData().text()
            if ":" in data:
                data_type, data_id = data.split(":", 1)
                try:
                    item_id = int(data_id)
                    
                    # Get drop position
                    item = self.itemAt(event.position().toPoint())
                    if item:
                        row = item.row()
                        col = item.column()
                        
                        # Emit signal with appropriate IDs
                        if data_type == "employee":
                            # For employee drops, use row as client index
                            if row < len(self.clients):
                                client_id = list(self.clients.keys())[row]
                                self.shift_dropped.emit(item_id, client_id, col, 9)  # Default 9 AM
                        elif data_type == "client":
                            # For client drops, use row as employee index
                            if row < len(self.employees):
                                employee_id = list(self.employees.keys())[row]
                                self.shift_dropped.emit(employee_id, item_id, col, 9)  # Default 9 AM
                        
                except ValueError:
                    pass
            
            event.accept()
        else:
            event.ignore()

class DraggableCard(QFrame):
    """Draggable card widget for employees and clients"""
    
    def __init__(self, item_type: str, item_id: int, name: str, details: str = ""):
        super().__init__()
        self.item_type = item_type
        self.item_id = item_id
        self.name = name
        self.details = details
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the card UI"""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 8px;
                margin: 2px;
            }
            QFrame:hover {
                background-color: #f0f0f0;
                border: 1px solid #007bff;
            }
        """)
        self.setMaximumHeight(60)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)
        
        # Name label
        name_label = QLabel(self.name)
        name_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        layout.addWidget(name_label)
        
        # Details label
        if self.details:
            details_label = QLabel(self.details)
            details_label.setStyleSheet("color: #666; font-size: 10px;")
            layout.addWidget(details_label)
    
    def mousePressEvent(self, event):
        """Handle mouse press for drag initiation"""
        if event.button() == Qt.MouseButton.LeftButton:
            from PyQt6.QtGui import QDrag
            from PyQt6.QtCore import QMimeData
            
            drag = QDrag(self)
            mimeData = QMimeData()
            mimeData.setText(f"{self.item_type}:{self.item_id}")
            drag.setMimeData(mimeData)
            drag.exec(Qt.DropAction.CopyAction)

class ScheduleWidget(QWidget):
    """Main schedule widget with drag-and-drop scheduling"""
    
    data_changed = pyqtSignal()
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        
        self.current_date = date.today()
        self.view_mode = "week"  # week, day, month
        self.employees = {}
        self.clients = {}
        self.shifts = []
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Set up the schedule UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header with controls
        header_layout = QHBoxLayout()
        
        # Title
        title_label = QLabel("Schedule")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # View mode selector
        view_label = QLabel("View:")
        header_layout.addWidget(view_label)
        
        self.view_combo = QComboBox()
        self.view_combo.addItems(["Day", "Week", "Month"])
        self.view_combo.setCurrentText("Week")
        self.view_combo.currentTextChanged.connect(self.change_view_mode)
        header_layout.addWidget(self.view_combo)
        
        # Navigation buttons
        self.prev_btn = QPushButton("◀ Previous")
        self.next_btn = QPushButton("Next ▶")
        self.today_btn = QPushButton("Today")
        
        for btn in [self.prev_btn, self.next_btn, self.today_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    padding: 6px 12px;
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    background-color: white;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
            """)
        
        header_layout.addWidget(self.prev_btn)
        header_layout.addWidget(self.today_btn)
        header_layout.addWidget(self.next_btn)
        
        layout.addLayout(header_layout)
        
        # Main content area with splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel with draggable items
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel with schedule table
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 0)  # Fixed width for left panel
        splitter.setStretchFactor(1, 1)  # Expandable right panel
        splitter.setSizes([250, 950])
        
        layout.addWidget(splitter)
        
        self.setup_connections()
    
    def create_left_panel(self) -> QWidget:
        """Create the left panel with draggable employee and client cards"""
        panel = QFrame()
        panel.setFrameStyle(QFrame.Shape.StyledPanel)
        panel.setMaximumWidth(280)
        panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Employees section
        employees_label = QLabel("Employees")
        employees_label.setStyleSheet("font-weight: bold; font-size: 14px; margin: 5px 0;")
        layout.addWidget(employees_label)
        
        # Scrollable area for employees
        employees_scroll = QScrollArea()
        employees_scroll.setWidgetResizable(True)
        employees_scroll.setMaximumHeight(200)
        
        self.employees_widget = QWidget()
        self.employees_layout = QVBoxLayout(self.employees_widget)
        employees_scroll.setWidget(self.employees_widget)
        layout.addWidget(employees_scroll)
        
        # Clients section
        clients_label = QLabel("Clients")
        clients_label.setStyleSheet("font-weight: bold; font-size: 14px; margin: 15px 0 5px 0;")
        layout.addWidget(clients_label)
        
        # Scrollable area for clients
        clients_scroll = QScrollArea()
        clients_scroll.setWidgetResizable(True)
        clients_scroll.setMaximumHeight(200)
        
        self.clients_widget = QWidget()
        self.clients_layout = QVBoxLayout(self.clients_widget)
        clients_scroll.setWidget(self.clients_widget)
        layout.addWidget(clients_scroll)
        
        layout.addStretch()
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with schedule table"""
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
        
        # Current period label
        self.period_label = QLabel()
        self.period_label.setStyleSheet("font-weight: bold; font-size: 14px; margin-bottom: 10px;")
        layout.addWidget(self.period_label)
        
        # Schedule table
        self.schedule_table = ScheduleTableWidget()
        self.schedule_table.setAlternatingRowColors(True)
        self.schedule_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.schedule_table.horizontalHeader().setStretchLastSection(True)
        self.schedule_table.verticalHeader().setDefaultSectionSize(40)
        
        layout.addWidget(self.schedule_table)
        
        return panel
    
    def setup_connections(self):
        """Set up signal connections"""
        self.prev_btn.clicked.connect(self.navigate_previous)
        self.next_btn.clicked.connect(self.navigate_next)
        self.today_btn.clicked.connect(self.navigate_today)
        
        self.schedule_table.shift_dropped.connect(self.handle_shift_drop)
        self.schedule_table.cellDoubleClicked.connect(self.edit_shift)
    
    def refresh_data(self):
        """Refresh all data from database"""
        try:
            # Load employees and clients
            employees_list = self.db_manager.get_employees()
            clients_list = self.db_manager.get_clients()
            
            self.employees = {emp.id: emp for emp in employees_list}
            self.clients = {client.id: client for client in clients_list}
            
            # Update draggable cards
            self.update_draggable_cards()
            
            # Update schedule table
            self.update_schedule_table()
            
            # Update period label
            self.update_period_label()
            
        except Exception as e:
            print(f"Error refreshing schedule data: {e}")
    
    def update_draggable_cards(self):
        """Update the draggable employee and client cards"""
        # Clear existing cards
        self.clear_layout(self.employees_layout)
        self.clear_layout(self.clients_layout)
        
        # Add employee cards
        for employee in self.employees.values():
            card = DraggableCard("employee", employee.id, employee.name, employee.position)
            self.employees_layout.addWidget(card)
        
        # Add client cards
        for client in self.clients.values():
            card = DraggableCard("client", client.id, client.name, client.location)
            self.clients_layout.addWidget(card)
        
        # Update table data
        self.schedule_table.set_data(self.employees, self.clients)
    
    def clear_layout(self, layout):
        """Clear all widgets from a layout"""
        for i in reversed(range(layout.count())):
            child = layout.itemAt(i).widget()
            if child:
                child.setParent(None)
    
    def update_schedule_table(self):
        """Update the schedule table based on current view mode"""
        if self.view_mode == "week":
            self.update_week_view()
        elif self.view_mode == "day":
            self.update_day_view()
        else:  # month
            self.update_month_view()
    
    def update_week_view(self):
        """Update table for week view"""
        # Calculate week start (Monday)
        days_since_monday = self.current_date.weekday()
        week_start = self.current_date - timedelta(days=days_since_monday)
        week_end = week_start + timedelta(days=6)
        
        # Set up table structure
        self.schedule_table.setRowCount(len(self.clients))
        self.schedule_table.setColumnCount(7)  # 7 days
        
        # Set headers
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        self.schedule_table.setHorizontalHeaderLabels(days)
        
        # Set row headers (clients)
        client_names = [client.name for client in self.clients.values()]
        self.schedule_table.setVerticalHeaderLabels(client_names)
        
        # Load shifts for the week
        shifts = self.db_manager.get_shifts(week_start, week_end)
        
        # Clear table
        for row in range(self.schedule_table.rowCount()):
            for col in range(self.schedule_table.columnCount()):
                self.schedule_table.setItem(row, col, QTableWidgetItem(""))
        
        # Populate shifts
        client_id_to_row = {client_id: i for i, client_id in enumerate(self.clients.keys())}
        
        for shift in shifts:
            if shift.client_id in client_id_to_row and shift.shift_date:
                row = client_id_to_row[shift.client_id]
                col = shift.shift_date.weekday()
                
                employee = self.employees.get(shift.employee_id)
                if employee:
                    # Create shift display text
                    time_text = ""
                    if shift.start_time and shift.end_time:
                        time_text = f"{shift.start_time.strftime('%H:%M')}-{shift.end_time.strftime('%H:%M')}"
                    
                    shift_text = f"{employee.name}\n{time_text}"
                    
                    item = QTableWidgetItem(shift_text)
                    item.setData(Qt.ItemDataRole.UserRole, shift.id)  # Store shift ID
                    
                    # Color based on status
                    if shift.status == "completed":
                        item.setBackground(QColor(200, 255, 200))
                    elif shift.status == "cancelled":
                        item.setBackground(QColor(255, 200, 200))
                    else:  # scheduled
                        item.setBackground(QColor(200, 220, 255))
                    
                    self.schedule_table.setItem(row, col, item)
        
        # Resize columns
        self.schedule_table.resizeColumnsToContents()
    
    def update_day_view(self):
        """Update table for day view"""
        # Set up table structure (hourly slots)
        self.schedule_table.setRowCount(len(self.employees))
        self.schedule_table.setColumnCount(12)  # 8 AM to 8 PM
        
        # Set headers (hours)
        hours = [f"{i}:00" for i in range(8, 20)]
        self.schedule_table.setHorizontalHeaderLabels(hours)
        
        # Set row headers (employees)
        employee_names = [emp.name for emp in self.employees.values()]
        self.schedule_table.setVerticalHeaderLabels(employee_names)
        
        # Load shifts for the day
        shifts = self.db_manager.get_shifts(self.current_date, self.current_date)
        
        # Clear and populate similar to week view but with hourly granularity
        # Implementation would be similar but more complex due to time slots
        
    def update_month_view(self):
        """Update table for month view"""
        # Similar to week view but with more days
        # Implementation would show a monthly calendar layout
        pass
    
    def update_period_label(self):
        """Update the current period label"""
        if self.view_mode == "week":
            days_since_monday = self.current_date.weekday()
            week_start = self.current_date - timedelta(days=days_since_monday)
            week_end = week_start + timedelta(days=6)
            self.period_label.setText(f"Week of {week_start.strftime('%B %d')} - {week_end.strftime('%B %d, %Y')}")
        elif self.view_mode == "day":
            self.period_label.setText(f"{self.current_date.strftime('%A, %B %d, %Y')}")
        else:  # month
            self.period_label.setText(f"{self.current_date.strftime('%B %Y')}")
    
    def change_view_mode(self, mode: str):
        """Change the schedule view mode"""
        self.view_mode = mode.lower()
        self.update_schedule_table()
        self.update_period_label()
    
    def navigate_previous(self):
        """Navigate to previous period"""
        if self.view_mode == "week":
            self.current_date -= timedelta(weeks=1)
        elif self.view_mode == "day":
            self.current_date -= timedelta(days=1)
        else:  # month
            # Go to previous month
            if self.current_date.month == 1:
                self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        
        self.update_schedule_table()
        self.update_period_label()
    
    def navigate_next(self):
        """Navigate to next period"""
        if self.view_mode == "week":
            self.current_date += timedelta(weeks=1)
        elif self.view_mode == "day":
            self.current_date += timedelta(days=1)
        else:  # month
            # Go to next month
            if self.current_date.month == 12:
                self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
            else:
                self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        
        self.update_schedule_table()
        self.update_period_label()
    
    def navigate_today(self):
        """Navigate to today"""
        self.current_date = date.today()
        self.update_schedule_table()
        self.update_period_label()
    
    def handle_shift_drop(self, employee_id: int, client_id: int, day: int, hour: int):
        """Handle dropping an employee/client to create a shift"""
        try:
            # Calculate the target date
            if self.view_mode == "week":
                days_since_monday = self.current_date.weekday()
                week_start = self.current_date - timedelta(days=days_since_monday)
                target_date = week_start + timedelta(days=day)
            else:
                target_date = self.current_date
            
            # Show shift dialog
            dialog = ShiftDialog(self.db_manager, self.translation_manager, 
                               employee_id, client_id, target_date)
            if dialog.exec() == dialog.DialogCode.Accepted:
                self.refresh_data()
                self.data_changed.emit()
                
        except Exception as e:
            print(f"Error handling shift drop: {e}")
    
    def edit_shift(self, row: int, col: int):
        """Edit an existing shift by double-clicking"""
        item = self.schedule_table.item(row, col)
        if item and item.data(Qt.ItemDataRole.UserRole):
            shift_id = item.data(Qt.ItemDataRole.UserRole)
            
            # Get shift from database
            shifts = self.db_manager.get_shifts()
            shift = next((s for s in shifts if s.id == shift_id), None)
            
            if shift:
                dialog = ShiftDialog(self.db_manager, self.translation_manager, 
                                   shift.employee_id, shift.client_id, 
                                   shift.shift_date, shift)
                if dialog.exec() == dialog.DialogCode.Accepted:
                    self.refresh_data()
                    self.data_changed.emit()
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update buttons and labels
        self.prev_btn.setText(t.get("previous", "◀ Previous"))
        self.next_btn.setText(t.get("next", "Next ▶"))
        self.today_btn.setText(t.get("today", "Today"))
        
        # Refresh to update dynamic content
        self.refresh_data()
