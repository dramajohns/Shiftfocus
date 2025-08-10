"""
Database manager for SQLite operations
Handles all database interactions for the workforce management application
"""

import sqlite3
import os
from datetime import datetime, date, time
from typing import List, Optional, Dict, Any
import json

from .models import Employee, Client, Shift, Settings, EmployeeClientAssignment

class DatabaseManager:
    """Manages SQLite database operations"""
    
    def __init__(self, db_path: str = "workforce_management.db"):
        """Initialize database manager"""
        self.db_path = db_path
        self.connection = None
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with proper settings"""
        if not self.connection:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")
        return self.connection
    
    def initialize_database(self) -> bool:
        """Initialize database tables"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Create employees table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    contact TEXT,
                    position TEXT,
                    availability TEXT,
                    total_hours REAL DEFAULT 0.0,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create clients table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    location TEXT,
                    contact TEXT,
                    cleaning_frequency TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create shifts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS shifts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id INTEGER NOT NULL,
                    client_id INTEGER NOT NULL,
                    shift_date DATE NOT NULL,
                    start_time TIME,
                    end_time TIME,
                    duration_hours REAL DEFAULT 0.0,
                    notes TEXT,
                    status TEXT DEFAULT 'scheduled',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (employee_id) REFERENCES employees (id) ON DELETE CASCADE,
                    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
                )
            """)
            
            # Create employee_client_assignments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employee_client_assignments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id INTEGER NOT NULL,
                    client_id INTEGER NOT NULL,
                    assigned_date DATE DEFAULT CURRENT_DATE,
                    notes TEXT,
                    FOREIGN KEY (employee_id) REFERENCES employees (id) ON DELETE CASCADE,
                    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE,
                    UNIQUE(employee_id, client_id)
                )
            """)
            
            # Create settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    language TEXT DEFAULT 'en',
                    time_format TEXT DEFAULT '24h',
                    company_name TEXT,
                    company_logo_path TEXT,
                    auto_save BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_shifts_date ON shifts(shift_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_shifts_employee ON shifts(employee_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_shifts_client ON shifts(client_id)")
            
            # Insert default settings if none exist
            cursor.execute("SELECT COUNT(*) FROM settings")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO settings (language, time_format, company_name, auto_save)
                    VALUES ('en', '24h', 'Cleaning Company', TRUE)
                """)
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"Database initialization error: {e}")
            return False
    
    def close_connection(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    # Employee operations
    def add_employee(self, employee: Employee) -> Optional[int]:
        """Add new employee to database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO employees (name, contact, position, availability, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (employee.name, employee.contact, employee.position, 
                  employee.availability, employee.notes))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding employee: {e}")
            return None
    
    def get_employees(self) -> List[Employee]:
        """Get all employees"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees ORDER BY name")
            rows = cursor.fetchall()
            return [Employee(**dict(row)) for row in rows]
        except Exception as e:
            print(f"Error getting employees: {e}")
            return []
    
    def get_employee(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE id = ?", (employee_id,))
            row = cursor.fetchone()
            return Employee(**dict(row)) if row else None
        except Exception as e:
            print(f"Error getting employee: {e}")
            return None
    
    def update_employee(self, employee: Employee) -> bool:
        """Update existing employee"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE employees 
                SET name = ?, contact = ?, position = ?, availability = ?, 
                    notes = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (employee.name, employee.contact, employee.position,
                  employee.availability, employee.notes, employee.id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating employee: {e}")
            return False
    
    def delete_employee(self, employee_id: int) -> bool:
        """Delete employee by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting employee: {e}")
            return False
    
    # Client operations
    def add_client(self, client: Client) -> Optional[int]:
        """Add new client to database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO clients (name, location, contact, cleaning_frequency, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (client.name, client.location, client.contact, 
                  client.cleaning_frequency, client.notes))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding client: {e}")
            return None
    
    def get_clients(self) -> List[Client]:
        """Get all clients"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clients ORDER BY name")
            rows = cursor.fetchall()
            return [Client(**dict(row)) for row in rows]
        except Exception as e:
            print(f"Error getting clients: {e}")
            return []
    
    def get_client(self, client_id: int) -> Optional[Client]:
        """Get client by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
            row = cursor.fetchone()
            return Client(**dict(row)) if row else None
        except Exception as e:
            print(f"Error getting client: {e}")
            return None
    
    def update_client(self, client: Client) -> bool:
        """Update existing client"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE clients 
                SET name = ?, location = ?, contact = ?, cleaning_frequency = ?, 
                    notes = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (client.name, client.location, client.contact,
                  client.cleaning_frequency, client.notes, client.id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating client: {e}")
            return False
    
    def delete_client(self, client_id: int) -> bool:
        """Delete client by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting client: {e}")
            return False
    
    # Shift operations
    def add_shift(self, shift: Shift) -> Optional[int]:
        """Add new shift to database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO shifts (employee_id, client_id, shift_date, start_time, 
                                  end_time, duration_hours, notes, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (shift.employee_id, shift.client_id, shift.shift_date,
                  shift.start_time, shift.end_time, shift.duration_hours,
                  shift.notes, shift.status))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding shift: {e}")
            return None
    
    def get_shifts(self, start_date: Optional[date] = None, 
                   end_date: Optional[date] = None) -> List[Shift]:
        """Get shifts with optional date filtering"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM shifts"
            params = []
            
            if start_date and end_date:
                query += " WHERE shift_date BETWEEN ? AND ?"
                params = [start_date, end_date]
            elif start_date:
                query += " WHERE shift_date >= ?"
                params = [start_date]
            elif end_date:
                query += " WHERE shift_date <= ?"
                params = [end_date]
            
            query += " ORDER BY shift_date, start_time"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [Shift(**dict(row)) for row in rows]
        except Exception as e:
            print(f"Error getting shifts: {e}")
            return []
    
    def update_shift(self, shift: Shift) -> bool:
        """Update existing shift"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE shifts 
                SET employee_id = ?, client_id = ?, shift_date = ?, start_time = ?,
                    end_time = ?, duration_hours = ?, notes = ?, status = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (shift.employee_id, shift.client_id, shift.shift_date,
                  shift.start_time, shift.end_time, shift.duration_hours,
                  shift.notes, shift.status, shift.id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating shift: {e}")
            return False
    
    def delete_shift(self, shift_id: int) -> bool:
        """Delete shift by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM shifts WHERE id = ?", (shift_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting shift: {e}")
            return False
    
    # Analytics and reporting methods
    def get_employee_hours(self, employee_id: int, start_date: Optional[date] = None, 
                          end_date: Optional[date] = None) -> float:
        """Get total hours worked by employee"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT SUM(duration_hours) FROM shifts WHERE employee_id = ?"
            params = [employee_id]
            
            if start_date and end_date:
                query += " AND shift_date BETWEEN ? AND ?"
                params.extend([start_date, end_date])
            
            cursor.execute(query, params)
            result = cursor.fetchone()[0]
            return float(result) if result else 0.0
        except Exception as e:
            print(f"Error getting employee hours: {e}")
            return 0.0
    
    def get_client_hours(self, client_id: int, start_date: Optional[date] = None,
                        end_date: Optional[date] = None) -> float:
        """Get total hours worked for client"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT SUM(duration_hours) FROM shifts WHERE client_id = ?"
            params = [client_id]
            
            if start_date and end_date:
                query += " AND shift_date BETWEEN ? AND ?"
                params.extend([start_date, end_date])
            
            cursor.execute(query, params)
            result = cursor.fetchone()[0]
            return float(result) if result else 0.0
        except Exception as e:
            print(f"Error getting client hours: {e}")
            return 0.0
    
    def get_settings(self) -> Optional[Settings]:
        """Get application settings"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM settings LIMIT 1")
            row = cursor.fetchone()
            return Settings(**dict(row)) if row else None
        except Exception as e:
            print(f"Error getting settings: {e}")
            return None
    
    def update_settings(self, settings: Settings) -> bool:
        """Update application settings"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE settings 
                SET language = ?, time_format = ?, company_name = ?, 
                    company_logo_path = ?, auto_save = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (settings.language, settings.time_format, settings.company_name,
                  settings.company_logo_path, settings.auto_save, settings.id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating settings: {e}")
            return False
