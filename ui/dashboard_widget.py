"""
Dashboard widget showing overview statistics and quick access
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QPushButton, QFrame, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime, date, timedelta
from typing import Dict, Any

from database.database_manager import DatabaseManager
from utils.translations import TranslationManager
from utils.chart_generator import ChartGenerator

class StatCard(QFrame):
    """Reusable statistics card widget"""
    
    def __init__(self, title: str, value: str, icon: str = ""):
        super().__init__()
        self.setup_ui(title, value, icon)
    
    def setup_ui(self, title: str, value: str, icon: str):
        """Set up the statistics card UI"""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 16px;
            }
            QFrame:hover {
                border: 1px solid #d0d0d0;
                background-color: #fafafa;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #666; font-size: 12px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # Value
        self.value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(24)
        value_font.setBold(True)
        self.value_label.setFont(value_font)
        self.value_label.setStyleSheet("color: #333;")
        layout.addWidget(self.value_label)
        
        # Icon placeholder
        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("color: #999; font-size: 14px;")
            layout.addWidget(icon_label)
    
    def update_value(self, value: str):
        """Update the card value"""
        self.value_label.setText(value)

class DashboardWidget(QWidget):
    """Main dashboard widget with statistics and overview"""
    
    data_changed = pyqtSignal()
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        self.chart_generator = ChartGenerator()
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Set up the dashboard UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("Dashboard")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Statistics cards row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self.total_employees_card = StatCard("Total Employees", "0", "👥")
        self.total_clients_card = StatCard("Total Clients", "0", "🏢")
        self.weekly_hours_card = StatCard("Weekly Hours", "0.0", "⏰")
        self.upcoming_shifts_card = StatCard("Today's Shifts", "0", "📅")
        
        stats_layout.addWidget(self.total_employees_card)
        stats_layout.addWidget(self.total_clients_card)
        stats_layout.addWidget(self.weekly_hours_card)
        stats_layout.addWidget(self.upcoming_shifts_card)
        
        layout.addLayout(stats_layout)
        
        # Quick actions section
        actions_frame = QFrame()
        actions_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        actions_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        
        actions_layout = QVBoxLayout(actions_frame)
        
        actions_title = QLabel("Quick Actions")
        actions_title.setStyleSheet("font-weight: bold; font-size: 14px; margin-bottom: 10px;")
        actions_layout.addWidget(actions_title)
        
        buttons_layout = QHBoxLayout()
        
        self.add_employee_btn = QPushButton("Add Employee")
        self.add_client_btn = QPushButton("Add Client")
        self.add_shift_btn = QPushButton("Add Shift")
        self.view_reports_btn = QPushButton("View Reports")
        
        # Style buttons
        button_style = """
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
        """
        
        for btn in [self.add_employee_btn, self.add_client_btn, 
                   self.add_shift_btn, self.view_reports_btn]:
            btn.setStyleSheet(button_style)
            buttons_layout.addWidget(btn)
        
        actions_layout.addLayout(buttons_layout)
        layout.addWidget(actions_frame)
        
        # Recent activity section
        activity_frame = QFrame()
        activity_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        activity_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        
        activity_layout = QVBoxLayout(activity_frame)
        
        activity_title = QLabel("Recent Shifts")
        activity_title.setStyleSheet("font-weight: bold; font-size: 14px; margin-bottom: 10px;")
        activity_layout.addWidget(activity_title)
        
        # Scrollable area for recent shifts
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMaximumHeight(200)
        
        self.recent_shifts_widget = QWidget()
        self.recent_shifts_layout = QVBoxLayout(self.recent_shifts_widget)
        scroll_area.setWidget(self.recent_shifts_widget)
        
        activity_layout.addWidget(scroll_area)
        layout.addWidget(activity_frame)
        
        # Add stretch to push everything to the top
        layout.addStretch()
        
        self.setup_connections()
    
    def setup_connections(self):
        """Set up signal connections"""
        # Connect quick action buttons (these would emit signals to other widgets)
        self.add_employee_btn.clicked.connect(self.show_add_employee)
        self.add_client_btn.clicked.connect(self.show_add_client)
        self.add_shift_btn.clicked.connect(self.show_add_shift)
        self.view_reports_btn.clicked.connect(self.show_reports)
    
    def refresh_data(self):
        """Refresh dashboard data from database"""
        try:
            # Get basic counts
            employees = self.db_manager.get_employees()
            clients = self.db_manager.get_clients()
            
            self.total_employees_card.update_value(str(len(employees)))
            self.total_clients_card.update_value(str(len(clients)))
            
            # Calculate weekly hours (current week)
            today = date.today()
            start_of_week = today - timedelta(days=today.weekday())
            end_of_week = start_of_week + timedelta(days=6)
            
            weekly_shifts = self.db_manager.get_shifts(start_of_week, end_of_week)
            total_weekly_hours = sum(shift.duration_hours for shift in weekly_shifts)
            self.weekly_hours_card.update_value(f"{total_weekly_hours:.1f}")
            
            # Count today's shifts
            today_shifts = self.db_manager.get_shifts(today, today)
            self.upcoming_shifts_card.update_value(str(len(today_shifts)))
            
            # Update recent shifts
            self.update_recent_shifts()
            
        except Exception as e:
            print(f"Error refreshing dashboard data: {e}")
    
    def update_recent_shifts(self):
        """Update the recent shifts display"""
        try:
            # Clear existing widgets
            for i in reversed(range(self.recent_shifts_layout.count())):
                child = self.recent_shifts_layout.itemAt(i).widget()
                if child:
                    child.setParent(None)
            
            # Get recent shifts (last 5 days)
            end_date = date.today()
            start_date = end_date - timedelta(days=5)
            recent_shifts = self.db_manager.get_shifts(start_date, end_date)
            
            # Sort by date descending
            recent_shifts.sort(key=lambda x: (x.shift_date, x.start_time), reverse=True)
            
            if not recent_shifts:
                no_shifts_label = QLabel("No recent shifts")
                no_shifts_label.setStyleSheet("color: #666; font-style: italic;")
                self.recent_shifts_layout.addWidget(no_shifts_label)
                return
            
            # Display up to 5 most recent shifts
            employees = {emp.id: emp for emp in self.db_manager.get_employees()}
            clients = {client.id: client for client in self.db_manager.get_clients()}
            
            for shift in recent_shifts[:5]:
                employee = employees.get(shift.employee_id)
                client = clients.get(shift.client_id)
                
                if employee and client:
                    shift_item = self.create_shift_item(shift, employee.name, client.name)
                    self.recent_shifts_layout.addWidget(shift_item)
            
            # Add stretch
            self.recent_shifts_layout.addStretch()
            
        except Exception as e:
            print(f"Error updating recent shifts: {e}")
    
    def create_shift_item(self, shift, employee_name: str, client_name: str) -> QWidget:
        """Create a widget for displaying shift information"""
        item_widget = QFrame()
        item_widget.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 4px;
                padding: 8px;
                margin: 2px 0;
            }
        """)
        
        layout = QHBoxLayout(item_widget)
        layout.setContentsMargins(8, 4, 8, 4)
        
        # Date and time
        date_str = shift.shift_date.strftime("%m/%d") if shift.shift_date else "N/A"
        time_str = ""
        if shift.start_time and shift.end_time:
            time_str = f"{shift.start_time.strftime('%H:%M')}-{shift.end_time.strftime('%H:%M')}"
        
        date_time_label = QLabel(f"{date_str} {time_str}")
        date_time_label.setStyleSheet("font-weight: bold; color: #495057;")
        date_time_label.setFixedWidth(100)
        layout.addWidget(date_time_label)
        
        # Employee and client
        details_label = QLabel(f"{employee_name} → {client_name}")
        details_label.setStyleSheet("color: #495057;")
        layout.addWidget(details_label)
        
        # Duration
        duration_label = QLabel(f"{shift.duration_hours:.1f}h")
        duration_label.setStyleSheet("color: #6c757d; font-weight: bold;")
        duration_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(duration_label)
        
        return item_widget
    
    def show_add_employee(self):
        """Show add employee dialog/tab"""
        # This would typically switch to employee tab and open add dialog
        print("Show add employee")
    
    def show_add_client(self):
        """Show add client dialog/tab"""
        # This would typically switch to client tab and open add dialog
        print("Show add client")
    
    def show_add_shift(self):
        """Show add shift dialog/tab"""
        # This would typically switch to schedule tab
        print("Show add shift")
    
    def show_reports(self):
        """Show reports tab"""
        # This would typically switch to reports tab
        print("Show reports")
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update statistics card titles
        # Note: In a real implementation, you'd need to store references
        # to update the StatCard titles dynamically
        
        # Update button texts
        self.add_employee_btn.setText(t.get("add_employee", "Add Employee"))
        self.add_client_btn.setText(t.get("add_client", "Add Client"))
        self.add_shift_btn.setText(t.get("add_shift", "Add Shift"))
        self.view_reports_btn.setText(t.get("view_reports", "View Reports"))
        
        # Refresh data to update any dynamic content
        self.refresh_data()
