"""
Main window for the workforce management application
Contains the navigation and main layout
"""

from PyQt6.QtWidgets import (QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, 
                            QStackedWidget, QTabWidget, QMenuBar, QStatusBar,
                            QToolBar, QPushButton, QLabel, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction, QIcon

from database.database_manager import DatabaseManager
from utils.translations import TranslationManager
from .dashboard_widget import DashboardWidget
from .schedule_widget import ScheduleWidget
from .employee_widget import EmployeeWidget
from .client_widget import ClientWidget
from .reports_widget import ReportsWidget
from .settings_widget import SettingsWidget

class MainWindow(QMainWindow):
    """Main application window with navigation and content areas"""
    
    language_changed = pyqtSignal(str)
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        
        self.setWindowTitle("Shifts & Work Hours Management")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self.setup_ui()
        self.setup_connections()
        self.update_translations()
    
    def setup_ui(self):
        """Set up the user interface"""
        # Central widget with tab layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create tab widget for main navigation
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.TabPosition.North)
        self.tab_widget.setDocumentMode(True)
        
        # Create widgets for each tab
        self.dashboard_widget = DashboardWidget(self.db_manager, self.translation_manager)
        self.schedule_widget = ScheduleWidget(self.db_manager, self.translation_manager)
        self.employee_widget = EmployeeWidget(self.db_manager, self.translation_manager)
        self.client_widget = ClientWidget(self.db_manager, self.translation_manager)
        self.reports_widget = ReportsWidget(self.db_manager, self.translation_manager)
        self.settings_widget = SettingsWidget(self.db_manager, self.translation_manager)
        
        # Add tabs
        self.tab_widget.addTab(self.dashboard_widget, "Dashboard")
        self.tab_widget.addTab(self.schedule_widget, "Schedule")
        self.tab_widget.addTab(self.employee_widget, "Employees")
        self.tab_widget.addTab(self.client_widget, "Clients")
        self.tab_widget.addTab(self.reports_widget, "Reports")
        self.tab_widget.addTab(self.settings_widget, "Settings")
        
        layout.addWidget(self.tab_widget)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Create menu bar
        self.setup_menu_bar()
        
        # Apply styles
        self.apply_styles()
    
    def setup_menu_bar(self):
        """Set up the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        # Language submenu
        language_menu = file_menu.addMenu("Language")
        
        english_action = QAction("English", self)
        english_action.triggered.connect(lambda: self.change_language("en"))
        language_menu.addAction(english_action)
        
        german_action = QAction("Deutsch", self)
        german_action.triggered.connect(lambda: self.change_language("de"))
        language_menu.addAction(german_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_connections(self):
        """Set up signal connections"""
        # Connect language change signal to all widgets
        self.language_changed.connect(self.dashboard_widget.update_translations)
        self.language_changed.connect(self.schedule_widget.update_translations)
        self.language_changed.connect(self.employee_widget.update_translations)
        self.language_changed.connect(self.client_widget.update_translations)
        self.language_changed.connect(self.reports_widget.update_translations)
        self.language_changed.connect(self.settings_widget.update_translations)
        
        # Connect settings widget language change
        self.settings_widget.language_changed.connect(self.change_language)
        
        # Connect data refresh signals between widgets
        self.employee_widget.data_changed.connect(self.dashboard_widget.refresh_data)
        self.client_widget.data_changed.connect(self.dashboard_widget.refresh_data)
        self.schedule_widget.data_changed.connect(self.dashboard_widget.refresh_data)
        
        self.employee_widget.data_changed.connect(self.schedule_widget.refresh_data)
        self.client_widget.data_changed.connect(self.schedule_widget.refresh_data)
    
    def change_language(self, language: str):
        """Change application language"""
        self.translation_manager.set_language(language)
        
        # Update settings in database
        settings = self.db_manager.get_settings()
        if settings:
            settings.language = language
            self.db_manager.update_settings(settings)
        
        # Emit signal to update all translations
        self.language_changed.emit(language)
        self.update_translations()
    
    def update_translations(self):
        """Update translations for main window elements"""
        t = self.translation_manager.get_translations()
        
        # Update window title
        self.setWindowTitle(t.get("app_title", "Shifts & Work Hours Management"))
        
        # Update tab titles
        self.tab_widget.setTabText(0, t.get("dashboard", "Dashboard"))
        self.tab_widget.setTabText(1, t.get("schedule", "Schedule"))
        self.tab_widget.setTabText(2, t.get("employees", "Employees"))
        self.tab_widget.setTabText(3, t.get("clients", "Clients"))
        self.tab_widget.setTabText(4, t.get("reports", "Reports"))
        self.tab_widget.setTabText(5, t.get("settings", "Settings"))
        
        # Update menu bar
        menus = self.menuBar().findChildren(object)
        for menu in menus:
            if hasattr(menu, 'title'):
                if menu.title() == "File":
                    menu.setTitle(t.get("file_menu", "File"))
                elif menu.title() == "Help":
                    menu.setTitle(t.get("help_menu", "Help"))
        
        # Update status bar
        self.status_bar.showMessage(t.get("ready", "Ready"))
    
    def show_about(self):
        """Show about dialog"""
        from PyQt6.QtWidgets import QMessageBox
        t = self.translation_manager.get_translations()
        
        QMessageBox.about(self, t.get("about", "About"),
                         t.get("about_text", 
                               "Shifts & Work Hours Management v1.0\n"
                               "A bilingual workforce management solution\n"
                               "for cleaning companies."))
    
    def apply_styles(self):
        """Apply custom styles to the main window"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QTabWidget::pane {
                border: 1px solid #c0c0c0;
                background-color: white;
            }
            QTabWidget::tab-bar {
                alignment: left;
            }
            QTabBar::tab {
                background-color: #e1e1e1;
                border: 1px solid #c0c0c0;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 1px solid white;
            }
            QTabBar::tab:hover {
                background-color: #f0f0f0;
            }
            QStatusBar {
                border-top: 1px solid #c0c0c0;
                background-color: #f0f0f0;
            }
        """)
    
    def closeEvent(self, event):
        """Handle application close event"""
        # Close database connection
        self.db_manager.close_connection()
        event.accept()
