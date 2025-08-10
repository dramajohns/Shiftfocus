#!/usr/bin/env python3
"""
Shifts & Work Hours Management Desktop Application
Main entry point for the bilingual workforce management system
"""

import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QTranslator, QLocale
from PyQt6.QtGui import QIcon

from database.database_manager import DatabaseManager
from ui.main_window import MainWindow
from utils.translations import TranslationManager

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Shifts & Work Hours Management")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Cleaning Company Solutions")
    
    # Set application icon (using a simple placeholder)
    app.setWindowIcon(QIcon())
    
    try:
        # Initialize database
        db_manager = DatabaseManager()
        if not db_manager.initialize_database():
            QMessageBox.critical(None, "Database Error", 
                               "Failed to initialize database. Application will exit.")
            return 1
        
        # Initialize translation manager
        translation_manager = TranslationManager()
        
        # Create and show main window
        main_window = MainWindow(db_manager, translation_manager)
        main_window.show()
        
        # Start application event loop
        return app.exec()
        
    except Exception as e:
        QMessageBox.critical(None, "Application Error", 
                           f"An unexpected error occurred: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
