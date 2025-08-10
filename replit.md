# Shifts & Work Hours Management Desktop Application

## Overview

This is a bilingual (English/German) desktop application for managing employee schedules, shifts, and work hours in cleaning companies. Built with PyQt6 and SQLite, it provides an intuitive interface for non-technical users including managers, supervisors, and administrators. The application features drag-and-drop scheduling, comprehensive reporting with charts and PDF exports, and complete employee/client management capabilities.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: PyQt6 for cross-platform desktop GUI
- **UI Structure**: Tab-based main window with dedicated widgets for each functional area
- **Navigation**: QTabWidget providing access to Dashboard, Schedule, Employees, Clients, Reports, and Settings
- **Custom Components**: 
  - Drag-and-drop schedule table for visual shift management
  - Reusable dialog windows for data entry
  - Statistics cards for dashboard metrics
  - Interactive chart displays

### Backend Architecture
- **Database**: SQLite with custom DatabaseManager class handling all data operations
- **Data Models**: Dataclass-based models for Employee, Client, Shift, and Settings
- **Threading**: Background threads for report generation to maintain UI responsiveness
- **Translation System**: Custom TranslationManager for bilingual support

### Core Design Patterns
- **MVC Pattern**: Clear separation between UI widgets, data models, and database logic
- **Signal-Slot Architecture**: PyQt6 signals for loose coupling between components
- **Factory Pattern**: Centralized dialog creation and chart generation
- **Repository Pattern**: DatabaseManager abstracts all SQL operations

### Data Storage
- **Primary Database**: SQLite with foreign key constraints enabled
- **Schema Design**: Normalized tables for employees, clients, shifts, assignments, and settings
- **Data Relationships**: Many-to-many relationships between employees and clients through assignments
- **File Storage**: Temporary files for chart images and PDF reports

### Key Features Implementation
- **Drag-and-Drop Scheduling**: Custom QTableWidget with MIME data handling
- **Report Generation**: Matplotlib for chart creation, ReportLab for PDF export
- **Bilingual Support**: JSON-based translation system with runtime language switching
- **Data Validation**: Form validation in dialog classes with user feedback

## External Dependencies

### Core GUI Framework
- **PyQt6**: Main desktop application framework for cross-platform GUI development

### Data Visualization
- **matplotlib**: Chart generation for employee hours, client distribution, and trend analysis
- **numpy**: Numerical operations supporting chart calculations

### Report Generation
- **ReportLab**: PDF creation for schedules, timesheets, and analytical reports
- **reportlab.graphics**: Chart integration within PDF documents

### Database
- **sqlite3**: Built-in Python SQLite interface for local data storage (no external database server required)

### Development Tools
- **dataclasses**: Python built-in for clean data model definitions
- **typing**: Type hints for better code maintainability
- **json**: Translation file parsing and settings storage
- **tempfile**: Temporary file management for chart and report generation