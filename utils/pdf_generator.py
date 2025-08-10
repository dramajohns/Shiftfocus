"""
PDF generator for creating reports and schedules
Handles PDF export functionality with company branding
"""

import os
from datetime import datetime, date
from typing import List, Dict, Optional
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import black, white, blue, gray, red, green
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.linecharts import HorizontalLineChart

from database.models import Shift, Employee, Client

class PDFGenerator:
    """Generates PDF reports and schedules"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Set up custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=blue
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=gray
        ))
        
        # Section heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=10,
            textColor=blue
        ))
        
        # Summary style
        self.styles.add(ParagraphStyle(
            name='Summary',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=10,
            leftIndent=20
        ))
    
    def generate_report(self, report_type: str, shifts: List[Shift], 
                       employees: Dict[int, Employee], clients: Dict[int, Client],
                       charts: Dict[str, str], start_date: date, end_date: date) -> str:
        """Generate a comprehensive PDF report"""
        
        # Create output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"workforce_report_{report_type}_{timestamp}.pdf"
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(filename, pagesize=A4,
                                  rightMargin=2*cm, leftMargin=2*cm,
                                  topMargin=2*cm, bottomMargin=2*cm)
            
            story = []
            
            # Header with company info and logo
            story.extend(self._create_header())
            
            # Title
            period_str = f"{start_date.strftime('%B %d, %Y')} - {end_date.strftime('%B %d, %Y')}"
            title = f"Workforce Report - {report_type.title()}"
            story.append(Paragraph(title, self.styles['CustomTitle']))
            story.append(Paragraph(f"Period: {period_str}", self.styles['CustomSubtitle']))
            story.append(Spacer(1, 20))
            
            # Executive Summary
            story.extend(self._create_executive_summary(shifts, employees, clients))
            
            # Charts section
            if charts:
                story.extend(self._create_charts_section(charts))
            
            # Detailed data tables
            story.extend(self._create_data_tables(shifts, employees, clients))
            
            # Employee statistics
            story.extend(self._create_employee_statistics(shifts, employees))
            
            # Client statistics  
            story.extend(self._create_client_statistics(shifts, clients))
            
            # Footer
            story.extend(self._create_footer())
            
            # Build PDF
            doc.build(story)
            
            return os.path.abspath(filename)
            
        except Exception as e:
            print(f"Error generating PDF report: {e}")
            return ""
    
    def _create_header(self) -> List:
        """Create PDF header with logo and company info"""
        header_elements = []
        
        # Check for company logo
        logo_path = self._get_company_logo()
        if logo_path and os.path.exists(logo_path):
            try:
                # Create table with logo and company info
                logo_img = Image(logo_path, width=2*inch, height=1*inch)
                
                company_info = Paragraph(
                    "<b>Shifts & Work Hours Management</b><br/>"
                    "Workforce Management System<br/>"
                    f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
                    self.styles['Normal']
                )
                
                header_table = Table([[logo_img, company_info]], colWidths=[2.5*inch, 4*inch])
                header_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                    ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                
                header_elements.append(header_table)
            except:
                # Fallback to text-only header
                header_elements.append(self._create_text_header())
        else:
            header_elements.append(self._create_text_header())
        
        header_elements.append(Spacer(1, 20))
        header_elements.append(HRFlowable(width="100%", thickness=1, color=blue))
        header_elements.append(Spacer(1, 20))
        
        return header_elements
    
    def _create_text_header(self):
        """Create text-only header"""
        return Paragraph(
            "<b>Shifts & Work Hours Management</b><br/>"
            "Workforce Management System<br/>"
            f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['Normal']
        )
    
    def _get_company_logo(self) -> Optional[str]:
        """Get company logo path from settings"""
        # In a real implementation, this would get the logo path from settings
        # For now, return None to use text-only header
        return None
    
    def _create_executive_summary(self, shifts: List[Shift], 
                                employees: Dict[int, Employee], 
                                clients: Dict[int, Client]) -> List:
        """Create executive summary section"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeading']))
        
        # Calculate summary statistics
        total_shifts = len(shifts)
        total_hours = sum(shift.duration_hours for shift in shifts)
        active_employees = len(set(shift.employee_id for shift in shifts))
        active_clients = len(set(shift.client_id for shift in shifts))
        
        # Status breakdown
        completed_shifts = len([s for s in shifts if s.status == 'completed'])
        scheduled_shifts = len([s for s in shifts if s.status == 'scheduled'])
        cancelled_shifts = len([s for s in shifts if s.status == 'cancelled'])
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Shifts', str(total_shifts)],
            ['Total Hours Worked', f"{total_hours:.1f}"],
            ['Active Employees', str(active_employees)],
            ['Active Clients', str(active_clients)],
            ['Completed Shifts', str(completed_shifts)],
            ['Scheduled Shifts', str(scheduled_shifts)],
            ['Cancelled Shifts', str(cancelled_shifts)],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), white),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, gray]),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_charts_section(self, charts: Dict[str, str]) -> List:
        """Create charts section in PDF"""
        elements = []
        
        elements.append(Paragraph("Charts and Visualizations", self.styles['SectionHeading']))
        
        for chart_title, chart_path in charts.items():
            if chart_path and os.path.exists(chart_path):
                try:
                    elements.append(Paragraph(chart_title.replace('_', ' ').title(), self.styles['Heading3']))
                    chart_img = Image(chart_path, width=6*inch, height=4*inch)
                    elements.append(chart_img)
                    elements.append(Spacer(1, 15))
                except Exception as e:
                    print(f"Error adding chart {chart_title}: {e}")
                    elements.append(Paragraph(f"Chart '{chart_title}' could not be loaded", self.styles['Normal']))
                    elements.append(Spacer(1, 10))
        
        return elements
    
    def _create_data_tables(self, shifts: List[Shift],
                           employees: Dict[int, Employee],
                           clients: Dict[int, Client]) -> List:
        """Create detailed data tables"""
        elements = []
        
        elements.append(PageBreak())
        elements.append(Paragraph("Detailed Shift Data", self.styles['SectionHeading']))
        
        # Prepare data for table
        table_data = [['Date', 'Employee', 'Client', 'Start', 'End', 'Hours', 'Status']]
        
        # Sort shifts by date
        sorted_shifts = sorted(shifts, key=lambda x: x.shift_date or date.min)
        
        for shift in sorted_shifts:
            employee = employees.get(shift.employee_id)
            client = clients.get(shift.client_id)
            
            row = [
                shift.shift_date.strftime('%m/%d/%Y') if shift.shift_date else 'N/A',
                employee.name if employee else f'ID: {shift.employee_id}',
                client.name if client else f'ID: {shift.client_id}',
                shift.start_time.strftime('%H:%M') if shift.start_time else 'N/A',
                shift.end_time.strftime('%H:%M') if shift.end_time else 'N/A',
                f'{shift.duration_hours:.1f}',
                shift.status.title()
            ]
            table_data.append(row)
        
        # Create table with styling
        data_table = Table(table_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 0.8*inch, 0.8*inch, 0.8*inch, 1*inch])
        data_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), white),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, gray]),
        ]))
        
        elements.append(data_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_employee_statistics(self, shifts: List[Shift],
                                  employees: Dict[int, Employee]) -> List:
        """Create employee statistics section"""
        elements = []
        
        elements.append(Paragraph("Employee Statistics", self.styles['SectionHeading']))
        
        # Calculate employee hours
        employee_hours = {}
        for shift in shifts:
            if shift.employee_id not in employee_hours:
                employee_hours[shift.employee_id] = 0
            employee_hours[shift.employee_id] += shift.duration_hours
        
        # Create employee table
        emp_data = [['Employee', 'Total Hours', 'Number of Shifts', 'Average Hours/Shift']]
        
        for emp_id, total_hours in sorted(employee_hours.items(), key=lambda x: x[1], reverse=True):
            employee = employees.get(emp_id)
            emp_shifts = [s for s in shifts if s.employee_id == emp_id]
            
            avg_hours = total_hours / len(emp_shifts) if emp_shifts else 0
            
            row = [
                employee.name if employee else f'ID: {emp_id}',
                f'{total_hours:.1f}',
                str(len(emp_shifts)),
                f'{avg_hours:.1f}'
            ]
            emp_data.append(row)
        
        emp_table = Table(emp_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        emp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), white),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, gray]),
        ]))
        
        elements.append(emp_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_client_statistics(self, shifts: List[Shift],
                                clients: Dict[int, Client]) -> List:
        """Create client statistics section"""
        elements = []
        
        elements.append(Paragraph("Client Statistics", self.styles['SectionHeading']))
        
        # Calculate client hours
        client_hours = {}
        for shift in shifts:
            if shift.client_id not in client_hours:
                client_hours[shift.client_id] = 0
            client_hours[shift.client_id] += shift.duration_hours
        
        # Create client table
        client_data = [['Client', 'Total Hours', 'Number of Shifts', 'Average Hours/Shift']]
        
        for client_id, total_hours in sorted(client_hours.items(), key=lambda x: x[1], reverse=True):
            client = clients.get(client_id)
            client_shifts = [s for s in shifts if s.client_id == client_id]
            
            avg_hours = total_hours / len(client_shifts) if client_shifts else 0
            
            row = [
                client.name if client else f'ID: {client_id}',
                f'{total_hours:.1f}',
                str(len(client_shifts)),
                f'{avg_hours:.1f}'
            ]
            client_data.append(row)
        
        client_table = Table(client_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), white),
            ('GRID', (0, 0), (-1, -1), 1, black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, gray]),
        ]))
        
        elements.append(client_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_footer(self) -> List:
        """Create PDF footer"""
        elements = []
        
        elements.append(HRFlowable(width="100%", thickness=1, color=blue))
        elements.append(Spacer(1, 10))
        
        footer_text = Paragraph(
            f"Generated by Shifts & Work Hours Management System on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>"
            "This report contains confidential business information.",
            self.styles['Normal']
        )
        footer_text.alignment = TA_CENTER
        
        elements.append(footer_text)
        
        return elements
    
    def generate_schedule_pdf(self, shifts: List[Shift], employees: Dict[int, Employee],
                            clients: Dict[int, Client], start_date: date, end_date: date) -> str:
        """Generate a schedule-specific PDF"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"schedule_{timestamp}.pdf"
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4,
                                  rightMargin=2*cm, leftMargin=2*cm,
                                  topMargin=2*cm, bottomMargin=2*cm)
            
            story = []
            
            # Header
            story.extend(self._create_header())
            
            # Title
            period_str = f"{start_date.strftime('%B %d, %Y')} - {end_date.strftime('%B %d, %Y')}"
            story.append(Paragraph("Work Schedule", self.styles['CustomTitle']))
            story.append(Paragraph(f"Period: {period_str}", self.styles['CustomSubtitle']))
            story.append(Spacer(1, 30))
            
            # Schedule by day
            story.extend(self._create_daily_schedule(shifts, employees, clients, start_date, end_date))
            
            # Build PDF
            doc.build(story)
            
            return os.path.abspath(filename)
            
        except Exception as e:
            print(f"Error generating schedule PDF: {e}")
            return ""
    
    def _create_daily_schedule(self, shifts: List[Shift], employees: Dict[int, Employee],
                             clients: Dict[int, Client], start_date: date, end_date: date) -> List:
        """Create daily schedule breakdown"""
        elements = []
        
        # Group shifts by date
        shifts_by_date = {}
        for shift in shifts:
            if shift.shift_date:
                if shift.shift_date not in shifts_by_date:
                    shifts_by_date[shift.shift_date] = []
                shifts_by_date[shift.shift_date].append(shift)
        
        # Sort dates
        sorted_dates = sorted(shifts_by_date.keys())
        
        for shift_date in sorted_dates:
            elements.append(Paragraph(f"{shift_date.strftime('%A, %B %d, %Y')}", self.styles['SectionHeading']))
            
            day_shifts = shifts_by_date[shift_date]
            day_shifts.sort(key=lambda x: x.start_time or datetime.min.time())
            
            if day_shifts:
                # Create table for the day
                day_data = [['Time', 'Employee', 'Client', 'Duration', 'Notes']]
                
                for shift in day_shifts:
                    employee = employees.get(shift.employee_id)
                    client = clients.get(shift.client_id)
                    
                    time_str = ""
                    if shift.start_time and shift.end_time:
                        time_str = f"{shift.start_time.strftime('%H:%M')} - {shift.end_time.strftime('%H:%M')}"
                    
                    row = [
                        time_str,
                        employee.name if employee else f'ID: {shift.employee_id}',
                        client.name if client else f'ID: {shift.client_id}',
                        f'{shift.duration_hours:.1f}h',
                        shift.notes[:30] + '...' if shift.notes and len(shift.notes) > 30 else (shift.notes or '')
                    ]
                    day_data.append(row)
                
                day_table = Table(day_data, colWidths=[1.5*inch, 2*inch, 2*inch, 1*inch, 2*inch])
                day_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), blue),
                    ('TEXTCOLOR', (0, 0), (-1, 0), white),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                    ('BACKGROUND', (0, 1), (-1, -1), white),
                    ('GRID', (0, 0), (-1, -1), 1, black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, gray]),
                ]))
                
                elements.append(day_table)
            else:
                elements.append(Paragraph("No shifts scheduled", self.styles['Normal']))
            
            elements.append(Spacer(1, 15))
        
        return elements
