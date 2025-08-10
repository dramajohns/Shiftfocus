"""
Database models for the workforce management application
Defines the structure for employees, clients, shifts, and settings
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime, date, time

@dataclass
class Employee:
    """Employee model with all required fields"""
    id: Optional[int] = None
    name: str = ""
    contact: str = ""
    position: str = ""
    availability: str = ""  # JSON string for availability hours
    total_hours: float = 0.0
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database operations"""
        return {
            'id': self.id,
            'name': self.name,
            'contact': self.contact,
            'position': self.position,
            'availability': self.availability,
            'total_hours': self.total_hours,
            'notes': self.notes,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

@dataclass
class Client:
    """Client model with all required fields"""
    id: Optional[int] = None
    name: str = ""
    location: str = ""
    contact: str = ""
    cleaning_frequency: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database operations"""
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'contact': self.contact,
            'cleaning_frequency': self.cleaning_frequency,
            'notes': self.notes,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

@dataclass
class Shift:
    """Shift model representing work assignments"""
    id: Optional[int] = None
    employee_id: int = 0
    client_id: int = 0
    shift_date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    duration_hours: float = 0.0
    notes: str = ""
    status: str = "scheduled"  # scheduled, completed, cancelled
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database operations"""
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'client_id': self.client_id,
            'shift_date': self.shift_date,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_hours': self.duration_hours,
            'notes': self.notes,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

@dataclass
class Settings:
    """Application settings model"""
    id: Optional[int] = None
    language: str = "en"  # en or de
    time_format: str = "24h"  # 12h or 24h
    company_name: str = ""
    company_logo_path: str = ""
    auto_save: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database operations"""
        return {
            'id': self.id,
            'language': self.language,
            'time_format': self.time_format,
            'company_name': self.company_name,
            'company_logo_path': self.company_logo_path,
            'auto_save': self.auto_save,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

@dataclass
class EmployeeClientAssignment:
    """Many-to-many relationship between employees and clients"""
    id: Optional[int] = None
    employee_id: int = 0
    client_id: int = 0
    assigned_date: Optional[date] = None
    notes: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database operations"""
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'client_id': self.client_id,
            'assigned_date': self.assigned_date,
            'notes': self.notes
        }
