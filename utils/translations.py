"""
Translation manager for bilingual support (English/German)
Handles language switching and text translations
"""

from typing import Dict, Optional, List
import json
import os

class TranslationManager:
    """Manages application translations between English and German"""
    
    def __init__(self):
        self.current_language = "en"
        self.translations = {}
        self.load_translations()
    
    def load_translations(self):
        """Load translation dictionaries"""
        # English translations (base)
        self.translations["en"] = {
            # Application
            "app_title": "Shifts & Work Hours Management",
            "ready": "Ready",
            
            # Navigation
            "dashboard": "Dashboard",
            "schedule": "Schedule",
            "employees": "Employees",
            "clients": "Clients",
            "reports": "Reports",
            "settings": "Settings",
            
            # Menu
            "file_menu": "File",
            "help_menu": "Help",
            "about": "About",
            "about_text": "Shifts & Work Hours Management v1.0\nA bilingual workforce management solution\nfor cleaning companies.",
            
            # Dashboard
            "total_employees": "Total Employees",
            "total_clients": "Total Clients",
            "weekly_hours": "Weekly Hours",
            "todays_shifts": "Today's Shifts",
            "quick_actions": "Quick Actions",
            "recent_shifts": "Recent Shifts",
            "add_employee": "Add Employee",
            "add_client": "Add Client",
            "add_shift": "Add Shift",
            "view_reports": "View Reports",
            
            # Schedule
            "previous": "◀ Previous",
            "next": "Next ▶",
            "today": "Today",
            "view": "View",
            "day": "Day",
            "week": "Week",
            "month": "Month",
            
            # Employees
            "employee_management": "Employee Management",
            "edit_employee": "Edit Employee",
            "delete_employee": "Delete Employee",
            "search_employees": "Search employees by name, position, or contact...",
            "name": "Name",
            "position": "Position",
            "contact": "Contact",
            "total_hours": "Total Hours",
            "status": "Status",
            
            # Clients
            "client_management": "Client Management",
            "add_client": "Add Client",
            "edit_client": "Edit Client",
            "delete_client": "Delete Client",
            "search_clients": "Search clients by name, location, or contact...",
            "location": "Location",
            "frequency": "Frequency",
            
            # Reports
            "reports_analytics": "Reports & Analytics",
            "export_pdf": "Export PDF Report",
            "update_charts": "Update Charts",
            "from": "From",
            "to": "To",
            "employee": "Employee",
            "client": "Client",
            "all_employees": "All Employees",
            "all_clients": "All Clients",
            "report_type": "Report Type",
            "summary": "Summary",
            "employee_hours": "Employee Hours",
            "client_hours": "Client Hours",
            "weekly_trends": "Weekly Trends",
            "all_charts": "All Charts",
            "date": "Date",
            "start_time": "Start Time",
            "end_time": "End Time",
            "duration": "Duration",
            
            # Settings
            "save_settings": "Save Settings",
            "reset_defaults": "Reset to Defaults",
            "general": "General",
            "company": "Company",
            "display": "Display",
            "data": "Data",
            "language_settings": "Language Settings",
            "interface_language": "Interface Language",
            "time_format": "Time Format",
            "auto_save": "Auto-Save",
            
            # Common
            "save": "Save",
            "cancel": "Cancel",
            "delete": "Delete",
            "edit": "Edit",
            "add": "Add",
            "yes": "Yes",
            "no": "No",
            "ok": "OK",
            "error": "Error",
            "success": "Success",
            "warning": "Warning",
            "information": "Information"
        }
        
        # German translations
        self.translations["de"] = {
            # Application
            "app_title": "Schichten & Arbeitszeiten Verwaltung",
            "ready": "Bereit",
            
            # Navigation
            "dashboard": "Dashboard",
            "schedule": "Dienstplan",
            "employees": "Mitarbeiter",
            "clients": "Kunden",
            "reports": "Berichte",
            "settings": "Einstellungen",
            
            # Menu
            "file_menu": "Datei",
            "help_menu": "Hilfe",
            "about": "Über",
            "about_text": "Schichten & Arbeitszeiten Verwaltung v1.0\nEine zweisprachige Personalverwaltungslösung\nfür Reinigungsunternehmen.",
            
            # Dashboard
            "total_employees": "Mitarbeiter Gesamt",
            "total_clients": "Kunden Gesamt",
            "weekly_hours": "Wochenstunden",
            "todays_shifts": "Heutige Schichten",
            "quick_actions": "Schnellaktionen",
            "recent_shifts": "Letzte Schichten",
            "add_employee": "Mitarbeiter Hinzufügen",
            "add_client": "Kunde Hinzufügen",
            "add_shift": "Schicht Hinzufügen",
            "view_reports": "Berichte Anzeigen",
            
            # Schedule
            "previous": "◀ Zurück",
            "next": "Weiter ▶",
            "today": "Heute",
            "view": "Ansicht",
            "day": "Tag",
            "week": "Woche",
            "month": "Monat",
            
            # Employees
            "employee_management": "Mitarbeiterverwaltung",
            "edit_employee": "Mitarbeiter Bearbeiten",
            "delete_employee": "Mitarbeiter Löschen",
            "search_employees": "Mitarbeiter nach Name, Position oder Kontakt suchen...",
            "name": "Name",
            "position": "Position",
            "contact": "Kontakt",
            "total_hours": "Gesamtstunden",
            "status": "Status",
            
            # Clients
            "client_management": "Kundenverwaltung",
            "add_client": "Kunde Hinzufügen",
            "edit_client": "Kunde Bearbeiten",
            "delete_client": "Kunde Löschen",
            "search_clients": "Kunden nach Name, Standort oder Kontakt suchen...",
            "location": "Standort",
            "frequency": "Häufigkeit",
            
            # Reports
            "reports_analytics": "Berichte & Analysen",
            "export_pdf": "PDF Bericht Exportieren",
            "update_charts": "Diagramme Aktualisieren",
            "from": "Von",
            "to": "Bis",
            "employee": "Mitarbeiter",
            "client": "Kunde",
            "all_employees": "Alle Mitarbeiter",
            "all_clients": "Alle Kunden",
            "report_type": "Berichtstyp",
            "summary": "Zusammenfassung",
            "employee_hours": "Mitarbeiterstunden",
            "client_hours": "Kundenstunden",
            "weekly_trends": "Wöchentliche Trends",
            "all_charts": "Alle Diagramme",
            "date": "Datum",
            "start_time": "Startzeit",
            "end_time": "Endzeit",
            "duration": "Dauer",
            
            # Settings
            "save_settings": "Einstellungen Speichern",
            "reset_defaults": "Auf Standard Zurücksetzen",
            "general": "Allgemein",
            "company": "Unternehmen",
            "display": "Anzeige",
            "data": "Daten",
            "language_settings": "Spracheinstellungen",
            "interface_language": "Oberflächensprache",
            "time_format": "Zeitformat",
            "auto_save": "Auto-Speichern",
            
            # Common
            "save": "Speichern",
            "cancel": "Abbrechen",
            "delete": "Löschen",
            "edit": "Bearbeiten",
            "add": "Hinzufügen",
            "yes": "Ja",
            "no": "Nein",
            "ok": "OK",
            "error": "Fehler",
            "success": "Erfolg",
            "warning": "Warnung",
            "information": "Information"
        }
    
    def set_language(self, language_code: str):
        """Set the current language"""
        if language_code in self.translations:
            self.current_language = language_code
        else:
            print(f"Warning: Language '{language_code}' not supported, using English")
            self.current_language = "en"
    
    def get_current_language(self) -> str:
        """Get the current language code"""
        return self.current_language
    
    def get_translations(self) -> Dict[str, str]:
        """Get all translations for the current language"""
        return self.translations.get(self.current_language, self.translations["en"])
    
    def translate(self, key: str, default: Optional[str] = None) -> str:
        """Get translation for a specific key"""
        current_translations = self.get_translations()
        
        if key in current_translations:
            return current_translations[key]
        
        # Fallback to English if not found in current language
        if self.current_language != "en" and key in self.translations["en"]:
            return self.translations["en"][key]
        
        # Return default or key if no translation found
        return default or key
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get list of available languages"""
        return {
            "en": "English",
            "de": "Deutsch"
        }
    
    def format_date(self, date_obj, format_type: str = "short") -> str:
        """Format date according to current language"""
        if not date_obj:
            return ""
        
        if self.current_language == "de":
            if format_type == "short":
                return date_obj.strftime("%d.%m.%Y")
            elif format_type == "long":
                # German month names
                months = [
                    "Januar", "Februar", "März", "April", "Mai", "Juni",
                    "Juli", "August", "September", "Oktober", "November", "Dezember"
                ]
                return f"{date_obj.day}. {months[date_obj.month - 1]} {date_obj.year}"
        else:  # English
            if format_type == "short":
                return date_obj.strftime("%m/%d/%Y")
            elif format_type == "long":
                return date_obj.strftime("%B %d, %Y")
        
        return str(date_obj)
    
    def format_time(self, time_obj, format_24h: bool = True) -> str:
        """Format time according to current language and format preference"""
        if not time_obj:
            return ""
        
        if format_24h:
            return time_obj.strftime("%H:%M")
        else:
            return time_obj.strftime("%I:%M %p")
    
    def format_number(self, number: float, decimal_places: int = 1) -> str:
        """Format number according to current language"""
        if self.current_language == "de":
            # German uses comma as decimal separator
            formatted = f"{number:.{decimal_places}f}".replace(".", ",")
            return formatted
        else:
            # English uses period as decimal separator
            return f"{number:.{decimal_places}f}"
    
    def get_weekday_names(self, short: bool = False) -> List[str]:
        """Get weekday names in current language"""
        if self.current_language == "de":
            if short:
                return ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
            else:
                return ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        else:  # English
            if short:
                return ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            else:
                return ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    def get_month_names(self, short: bool = False) -> List[str]:
        """Get month names in current language"""
        if self.current_language == "de":
            if short:
                return ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]
            else:
                return ["Januar", "Februar", "März", "April", "Mai", "Juni",
                       "Juli", "August", "September", "Oktober", "November", "Dezember"]
        else:  # English
            if short:
                return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            else:
                return ["January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October", "November", "December"]
