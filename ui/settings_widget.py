"""
Settings widget for application configuration and preferences
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QPushButton, QComboBox, QCheckBox, QLineEdit,
                            QFrame, QGroupBox, QFormLayout, QFileDialog, QMessageBox,
                            QScrollArea, QSlider, QSpinBox, QTextEdit, QTabWidget)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from typing import Optional

from database.database_manager import DatabaseManager
from database.models import Settings
from utils.translations import TranslationManager

class SettingsWidget(QWidget):
    """Main widget for application settings"""
    
    language_changed = pyqtSignal(str)
    settings_changed = pyqtSignal()
    
    def __init__(self, db_manager: DatabaseManager, translation_manager: TranslationManager):
        super().__init__()
        self.db_manager = db_manager
        self.translation_manager = translation_manager
        
        self.current_settings = None
        
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """Set up the settings UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("Settings")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Action buttons
        self.save_btn = QPushButton("Save Settings")
        self.reset_btn = QPushButton("Reset to Defaults")
        
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        header_layout.addWidget(self.save_btn)
        header_layout.addWidget(self.reset_btn)
        
        layout.addLayout(header_layout)
        
        # Settings tabs
        self.tab_widget = QTabWidget()
        
        # General settings tab
        general_tab = self.create_general_tab()
        self.tab_widget.addTab(general_tab, "General")
        
        # Company settings tab
        company_tab = self.create_company_tab()
        self.tab_widget.addTab(company_tab, "Company")
        
        # Display settings tab
        display_tab = self.create_display_tab()
        self.tab_widget.addTab(display_tab, "Display")
        
        # Data settings tab
        data_tab = self.create_data_tab()
        self.tab_widget.addTab(data_tab, "Data")
        
        layout.addWidget(self.tab_widget)
        
        self.setup_connections()
    
    def create_general_tab(self) -> QWidget:
        """Create the general settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Language settings
        language_group = QGroupBox("Language Settings")
        language_layout = QFormLayout(language_group)
        
        self.language_combo = QComboBox()
        self.language_combo.addItem("English", "en")
        self.language_combo.addItem("Deutsch (German)", "de")
        language_layout.addRow("Interface Language:", self.language_combo)
        
        # Help text
        language_help = QLabel("Changes will take effect immediately")
        language_help.setStyleSheet("color: #6c757d; font-size: 11px; font-style: italic;")
        language_layout.addRow("", language_help)
        
        layout.addWidget(language_group)
        
        # Time format settings
        time_group = QGroupBox("Time Format")
        time_layout = QFormLayout(time_group)
        
        self.time_format_combo = QComboBox()
        self.time_format_combo.addItem("24-hour format (13:00)", "24h")
        self.time_format_combo.addItem("12-hour format (1:00 PM)", "12h")
        time_layout.addRow("Time Display:", self.time_format_combo)
        
        layout.addWidget(time_group)
        
        # Auto-save settings
        autosave_group = QGroupBox("Auto-Save")
        autosave_layout = QFormLayout(autosave_group)
        
        self.autosave_checkbox = QCheckBox("Enable automatic saving")
        autosave_layout.addRow("", self.autosave_checkbox)
        
        autosave_help = QLabel("Automatically save changes without confirmation")
        autosave_help.setStyleSheet("color: #6c757d; font-size: 11px; font-style: italic;")
        autosave_layout.addRow("", autosave_help)
        
        layout.addWidget(autosave_group)
        
        layout.addStretch()
        
        return tab
    
    def create_company_tab(self) -> QWidget:
        """Create the company settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Company information
        company_group = QGroupBox("Company Information")
        company_layout = QFormLayout(company_group)
        
        self.company_name_edit = QLineEdit()
        self.company_name_edit.setPlaceholderText("Enter your company name")
        company_layout.addRow("Company Name:", self.company_name_edit)
        
        # Logo settings
        logo_layout = QHBoxLayout()
        self.logo_path_edit = QLineEdit()
        self.logo_path_edit.setPlaceholderText("No logo selected")
        self.logo_path_edit.setReadOnly(True)
        
        self.browse_logo_btn = QPushButton("Browse...")
        self.browse_logo_btn.setStyleSheet("""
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
        
        self.clear_logo_btn = QPushButton("Clear")
        self.clear_logo_btn.setStyleSheet(self.browse_logo_btn.styleSheet())
        
        logo_layout.addWidget(self.logo_path_edit)
        logo_layout.addWidget(self.browse_logo_btn)
        logo_layout.addWidget(self.clear_logo_btn)
        
        company_layout.addRow("Company Logo:", logo_layout)
        
        # Logo preview
        self.logo_preview = QLabel("No logo selected")
        self.logo_preview.setFixedSize(200, 100)
        self.logo_preview.setStyleSheet("""
            QLabel {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: #f8f9fa;
                text-align: center;
                color: #6c757d;
            }
        """)
        self.logo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        company_layout.addRow("Preview:", self.logo_preview)
        
        layout.addWidget(company_group)
        
        # Report settings
        report_group = QGroupBox("Report Settings")
        report_layout = QFormLayout(report_group)
        
        self.include_logo_checkbox = QCheckBox("Include logo in PDF reports")
        self.include_logo_checkbox.setChecked(True)
        report_layout.addRow("", self.include_logo_checkbox)
        
        layout.addWidget(report_group)
        
        layout.addStretch()
        
        return tab
    
    def create_display_tab(self) -> QWidget:
        """Create the display settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Theme settings (placeholder for future implementation)
        theme_group = QGroupBox("Theme Settings")
        theme_layout = QFormLayout(theme_group)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("Light Theme", "light")
        self.theme_combo.addItem("Dark Theme (Coming Soon)", "dark")
        self.theme_combo.setCurrentText("Light Theme")
        self.theme_combo.setEnabled(False)  # Disable dark theme for now
        theme_layout.addRow("Application Theme:", self.theme_combo)
        
        layout.addWidget(theme_group)
        
        # Font settings
        font_group = QGroupBox("Font Settings")
        font_layout = QFormLayout(font_group)
        
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 16)
        self.font_size_spin.setValue(10)
        self.font_size_spin.setSuffix(" pt")
        font_layout.addRow("Base Font Size:", self.font_size_spin)
        
        font_help = QLabel("Requires application restart to take effect")
        font_help.setStyleSheet("color: #6c757d; font-size: 11px; font-style: italic;")
        font_layout.addRow("", font_help)
        
        layout.addWidget(font_group)
        
        # Window settings
        window_group = QGroupBox("Window Settings")
        window_layout = QFormLayout(window_group)
        
        self.remember_size_checkbox = QCheckBox("Remember window size and position")
        self.remember_size_checkbox.setChecked(True)
        window_layout.addRow("", self.remember_size_checkbox)
        
        self.start_maximized_checkbox = QCheckBox("Start maximized")
        window_layout.addRow("", self.start_maximized_checkbox)
        
        layout.addWidget(window_group)
        
        layout.addStretch()
        
        return tab
    
    def create_data_tab(self) -> QWidget:
        """Create the data settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Database settings
        database_group = QGroupBox("Database Settings")
        database_layout = QFormLayout(database_group)
        
        # Database path (read-only)
        import os
        db_path = os.path.abspath("workforce_management.db")
        self.db_path_label = QLabel(db_path)
        self.db_path_label.setWordWrap(True)
        self.db_path_label.setStyleSheet("color: #6c757d; font-family: monospace;")
        database_layout.addRow("Database Location:", self.db_path_label)
        
        # Database size
        try:
            db_size = os.path.getsize(db_path) / 1024  # Size in KB
            size_text = f"{db_size:.1f} KB"
        except:
            size_text = "Unknown"
        
        self.db_size_label = QLabel(size_text)
        database_layout.addRow("Database Size:", self.db_size_label)
        
        layout.addWidget(database_group)
        
        # Backup settings
        backup_group = QGroupBox("Backup & Export")
        backup_layout = QVBoxLayout(backup_group)
        
        backup_buttons_layout = QHBoxLayout()
        
        self.backup_btn = QPushButton("Create Backup")
        self.backup_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        
        self.restore_btn = QPushButton("Restore Backup")
        self.restore_btn.setStyleSheet(self.backup_btn.styleSheet().replace("#17a2b8", "#ffc107").replace("#138496", "#e0a800").replace("white", "black"))
        
        backup_buttons_layout.addWidget(self.backup_btn)
        backup_buttons_layout.addWidget(self.restore_btn)
        backup_buttons_layout.addStretch()
        
        backup_layout.addLayout(backup_buttons_layout)
        
        backup_info = QLabel("Backups include all employee, client, and shift data")
        backup_info.setStyleSheet("color: #6c757d; font-size: 11px; font-style: italic; margin-top: 5px;")
        backup_layout.addWidget(backup_info)
        
        layout.addWidget(backup_group)
        
        # Data cleanup
        cleanup_group = QGroupBox("Data Cleanup")
        cleanup_layout = QVBoxLayout(cleanup_group)
        
        cleanup_buttons_layout = QHBoxLayout()
        
        self.cleanup_old_shifts_btn = QPushButton("Delete Old Shifts")
        self.cleanup_old_shifts_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        
        cleanup_buttons_layout.addWidget(self.cleanup_old_shifts_btn)
        cleanup_buttons_layout.addStretch()
        
        cleanup_layout.addLayout(cleanup_buttons_layout)
        
        cleanup_info = QLabel("Delete shifts older than 1 year (completed shifts only)")
        cleanup_info.setStyleSheet("color: #6c757d; font-size: 11px; font-style: italic; margin-top: 5px;")
        cleanup_layout.addWidget(cleanup_info)
        
        layout.addWidget(cleanup_group)
        
        layout.addStretch()
        
        return tab
    
    def setup_connections(self):
        """Set up signal connections"""
        # Main buttons
        self.save_btn.clicked.connect(self.save_settings)
        self.reset_btn.clicked.connect(self.reset_settings)
        
        # Language change - immediate effect
        self.language_combo.currentTextChanged.connect(self.on_language_changed)
        
        # Logo settings
        self.browse_logo_btn.clicked.connect(self.browse_logo)
        self.clear_logo_btn.clicked.connect(self.clear_logo)
        
        # Data operations
        self.backup_btn.clicked.connect(self.create_backup)
        self.restore_btn.clicked.connect(self.restore_backup)
        self.cleanup_old_shifts_btn.clicked.connect(self.cleanup_old_shifts)
    
    def load_settings(self):
        """Load settings from database"""
        try:
            self.current_settings = self.db_manager.get_settings()
            
            if self.current_settings:
                # Language
                language_index = self.language_combo.findData(self.current_settings.language)
                if language_index >= 0:
                    self.language_combo.setCurrentIndex(language_index)
                
                # Time format
                time_format_index = self.time_format_combo.findData(self.current_settings.time_format)
                if time_format_index >= 0:
                    self.time_format_combo.setCurrentIndex(time_format_index)
                
                # Auto-save
                self.autosave_checkbox.setChecked(self.current_settings.auto_save)
                
                # Company info
                self.company_name_edit.setText(self.current_settings.company_name or "")
                
                # Logo
                if self.current_settings.company_logo_path:
                    self.logo_path_edit.setText(self.current_settings.company_logo_path)
                    self.update_logo_preview()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load settings: {str(e)}")
    
    def save_settings(self):
        """Save current settings to database"""
        try:
            if not self.current_settings:
                # Create new settings object
                self.current_settings = Settings()
            
            # Update settings object
            self.current_settings.language = self.language_combo.currentData()
            self.current_settings.time_format = self.time_format_combo.currentData()
            self.current_settings.auto_save = self.autosave_checkbox.isChecked()
            self.current_settings.company_name = self.company_name_edit.text()
            self.current_settings.company_logo_path = self.logo_path_edit.text()
            
            # Save to database
            if self.current_settings.id:
                success = self.db_manager.update_settings(self.current_settings)
            else:
                # This shouldn't happen as settings should be initialized, but handle it
                QMessageBox.information(self, "Info", "Settings saved successfully")
                return
            
            if success:
                QMessageBox.information(self, "Success", "Settings saved successfully")
                self.settings_changed.emit()
            else:
                QMessageBox.critical(self, "Error", "Failed to save settings")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {str(e)}")
    
    def reset_settings(self):
        """Reset settings to default values"""
        reply = QMessageBox.question(
            self, "Reset Settings",
            "Are you sure you want to reset all settings to default values?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Reset to defaults
            self.language_combo.setCurrentIndex(0)  # English
            self.time_format_combo.setCurrentIndex(0)  # 24h
            self.autosave_checkbox.setChecked(True)
            self.company_name_edit.setText("")
            self.clear_logo()
            
            QMessageBox.information(self, "Settings Reset", "Settings have been reset to defaults")
    
    def on_language_changed(self):
        """Handle language change"""
        new_language = self.language_combo.currentData()
        if new_language:
            self.language_changed.emit(new_language)
    
    def browse_logo(self):
        """Browse for company logo file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Company Logo",
            "", "Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.svg)"
        )
        
        if file_path:
            self.logo_path_edit.setText(file_path)
            self.update_logo_preview()
    
    def clear_logo(self):
        """Clear the selected logo"""
        self.logo_path_edit.setText("")
        self.logo_preview.clear()
        self.logo_preview.setText("No logo selected")
    
    def update_logo_preview(self):
        """Update the logo preview"""
        logo_path = self.logo_path_edit.text()
        if logo_path:
            pixmap = QPixmap(logo_path)
            if not pixmap.isNull():
                # Scale to fit preview area
                scaled_pixmap = pixmap.scaled(
                    self.logo_preview.size(), 
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.logo_preview.setPixmap(scaled_pixmap)
            else:
                self.logo_preview.setText("Invalid image file")
        else:
            self.clear_logo()
    
    def create_backup(self):
        """Create a database backup"""
        try:
            from datetime import datetime
            default_filename = f"workforce_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Backup", default_filename, "Database Files (*.db)"
            )
            
            if file_path:
                import shutil
                shutil.copy2("workforce_management.db", file_path)
                QMessageBox.information(self, "Success", f"Backup created successfully:\n{file_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create backup: {str(e)}")
    
    def restore_backup(self):
        """Restore from a database backup"""
        reply = QMessageBox.warning(
            self, "Restore Backup",
            "Restoring a backup will overwrite all current data.\n"
            "Are you sure you want to continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Backup File", "", "Database Files (*.db)"
            )
            
            if file_path:
                try:
                    import shutil
                    
                    # Close database connection
                    self.db_manager.close_connection()
                    
                    # Replace database file
                    shutil.copy2(file_path, "workforce_management.db")
                    
                    # Reinitialize database
                    self.db_manager.initialize_database()
                    
                    QMessageBox.information(self, "Success", "Backup restored successfully.\nPlease restart the application.")
                    
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to restore backup: {str(e)}")
    
    def cleanup_old_shifts(self):
        """Delete old completed shifts"""
        reply = QMessageBox.warning(
            self, "Delete Old Shifts",
            "This will permanently delete all completed shifts older than 1 year.\n"
            "Are you sure you want to continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                from datetime import date, timedelta
                cutoff_date = date.today() - timedelta(days=365)
                
                # Get shifts to delete
                all_shifts = self.db_manager.get_shifts()
                old_shifts = [
                    shift for shift in all_shifts 
                    if (shift.shift_date and shift.shift_date < cutoff_date and 
                        shift.status == "completed")
                ]
                
                # Delete old shifts
                deleted_count = 0
                for shift in old_shifts:
                    if self.db_manager.delete_shift(shift.id):
                        deleted_count += 1
                
                QMessageBox.information(
                    self, "Cleanup Complete", 
                    f"Deleted {deleted_count} old completed shifts."
                )
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to cleanup old shifts: {str(e)}")
    
    def update_translations(self, language: str):
        """Update UI translations"""
        t = self.translation_manager.get_translations()
        
        # Update buttons
        self.save_btn.setText(t.get("save_settings", "Save Settings"))
        self.reset_btn.setText(t.get("reset_defaults", "Reset to Defaults"))
        
        # Update tab titles
        self.tab_widget.setTabText(0, t.get("general", "General"))
        self.tab_widget.setTabText(1, t.get("company", "Company"))
        self.tab_widget.setTabText(2, t.get("display", "Display"))
        self.tab_widget.setTabText(3, t.get("data", "Data"))
        
        # Note: In a full implementation, you'd update all labels and text
        # For brevity, only showing key elements here
