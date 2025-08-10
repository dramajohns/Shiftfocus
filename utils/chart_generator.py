"""
Chart generator for creating visualizations using matplotlib
Handles creation of bar charts, pie charts, and line charts for reports
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
import numpy as np
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Tuple
import os
import tempfile
from collections import defaultdict, Counter

from database.models import Shift, Employee, Client

class ChartGenerator:
    """Generates charts for workforce management data visualization"""
    
    def __init__(self):
        """Initialize chart generator with styling"""
        # Set up matplotlib styling
        plt.style.use('default')
        
        # Define color palette
        self.colors = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]
        
        # Chart dimensions
        self.fig_size = (12, 8)
        self.dpi = 100
        
        # Create temp directory for chart files
        self.temp_dir = tempfile.gettempdir()
    
    def generate_employee_hours_chart(self, shifts: List[Shift], 
                                    employees: Dict[int, Employee]) -> Optional[str]:
        """Generate bar chart showing hours worked per employee"""
        try:
            # Calculate hours per employee
            employee_hours = defaultdict(float)
            for shift in shifts:
                employee_hours[shift.employee_id] += shift.duration_hours
            
            if not employee_hours:
                return None
            
            # Prepare data for chart
            employee_names = []
            hours = []
            
            # Sort by hours (descending)
            sorted_employees = sorted(employee_hours.items(), 
                                   key=lambda x: x[1], reverse=True)
            
            for emp_id, total_hours in sorted_employees:
                employee = employees.get(emp_id)
                name = employee.name if employee else f"Employee {emp_id}"
                employee_names.append(name)
                hours.append(total_hours)
            
            # Create figure
            fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Create bar chart
            bars = ax.bar(employee_names, hours, color=self.colors[:len(employee_names)])
            
            # Customize chart
            ax.set_title('Hours Worked by Employee', fontsize=16, fontweight='bold', pad=20)
            ax.set_xlabel('Employee', fontsize=12)
            ax.set_ylabel('Hours', fontsize=12)
            
            # Rotate x-axis labels if too many employees
            if len(employee_names) > 5:
                ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, hour in zip(bars, hours):
                height = bar.get_height()
                ax.annotate(f'{hour:.1f}h',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),
                           textcoords="offset points",
                           ha='center', va='bottom',
                           fontsize=10)
            
            # Add grid for better readability
            ax.grid(True, alpha=0.3, axis='y')
            ax.set_axisbelow(True)
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'employee_hours_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating employee hours chart: {e}")
            return None
    
    def generate_client_hours_chart(self, shifts: List[Shift], 
                                   clients: Dict[int, Client]) -> Optional[str]:
        """Generate pie chart showing hours distribution per client"""
        try:
            # Calculate hours per client
            client_hours = defaultdict(float)
            for shift in shifts:
                client_hours[shift.client_id] += shift.duration_hours
            
            if not client_hours:
                return None
            
            # Prepare data for chart
            client_names = []
            hours = []
            
            # Sort by hours (descending)
            sorted_clients = sorted(client_hours.items(), 
                                  key=lambda x: x[1], reverse=True)
            
            # Limit to top 10 clients for readability
            top_clients = sorted_clients[:10]
            other_hours = sum(hours for _, hours in sorted_clients[10:])
            
            for client_id, total_hours in top_clients:
                client = clients.get(client_id)
                name = client.name if client else f"Client {client_id}"
                client_names.append(name)
                hours.append(total_hours)
            
            # Add "Others" category if there are more than 10 clients
            if other_hours > 0:
                client_names.append("Others")
                hours.append(other_hours)
            
            # Create figure
            fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Create pie chart
            wedges, texts, autotexts = ax.pie(hours, labels=client_names, autopct='%1.1f%%',
                                            colors=self.colors[:len(client_names)],
                                            startangle=90, counterclock=False)
            
            # Customize chart
            ax.set_title('Hours Distribution by Client', fontsize=16, fontweight='bold', pad=20)
            
            # Improve text readability
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(10)
            
            # Add legend with hours
            legend_labels = [f"{name}: {hour:.1f}h" for name, hour in zip(client_names, hours)]
            ax.legend(wedges, legend_labels, title="Clients", loc="center left", 
                     bbox_to_anchor=(1, 0, 0.5, 1))
            
            # Equal aspect ratio ensures that pie is drawn as a circle
            ax.axis('equal')
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'client_hours_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating client hours chart: {e}")
            return None
    
    def generate_weekly_trends_chart(self, shifts: List[Shift]) -> Optional[str]:
        """Generate line chart showing weekly trends"""
        try:
            if not shifts:
                return None
            
            # Group shifts by week
            weekly_hours = defaultdict(float)
            weekly_shifts_count = defaultdict(int)
            
            for shift in shifts:
                if shift.shift_date:
                    # Get the start of the week (Monday)
                    week_start = shift.shift_date - timedelta(days=shift.shift_date.weekday())
                    weekly_hours[week_start] += shift.duration_hours
                    weekly_shifts_count[week_start] += 1
            
            if not weekly_hours:
                return None
            
            # Sort weeks
            sorted_weeks = sorted(weekly_hours.keys())
            
            # Prepare data
            weeks = []
            hours = []
            shift_counts = []
            
            for week in sorted_weeks:
                weeks.append(week)
                hours.append(weekly_hours[week])
                shift_counts.append(weekly_shifts_count[week])
            
            # Create figure with dual y-axes
            fig, ax1 = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Plot hours on primary y-axis
            color1 = self.colors[0]
            ax1.set_xlabel('Week Starting', fontsize=12)
            ax1.set_ylabel('Total Hours', color=color1, fontsize=12)
            line1 = ax1.plot(weeks, hours, color=color1, marker='o', linewidth=2, 
                           markersize=6, label='Hours')
            ax1.tick_params(axis='y', labelcolor=color1)
            
            # Create secondary y-axis for shift counts
            ax2 = ax1.twinx()
            color2 = self.colors[1]
            ax2.set_ylabel('Number of Shifts', color=color2, fontsize=12)
            line2 = ax2.plot(weeks, shift_counts, color=color2, marker='s', linewidth=2, 
                           markersize=6, linestyle='--', label='Shifts')
            ax2.tick_params(axis='y', labelcolor=color2)
            
            # Format x-axis dates
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            ax1.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
            
            # Rotate x-axis labels for better readability
            plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
            
            # Add title
            ax1.set_title('Weekly Work Trends', fontsize=16, fontweight='bold', pad=20)
            
            # Add grid
            ax1.grid(True, alpha=0.3)
            ax1.set_axisbelow(True)
            
            # Add legend
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'weekly_trends_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating weekly trends chart: {e}")
            return None
    
    def generate_daily_hours_chart(self, shifts: List[Shift]) -> Optional[str]:
        """Generate bar chart showing daily hours for a specific period"""
        try:
            if not shifts:
                return None
            
            # Group shifts by day
            daily_hours = defaultdict(float)
            for shift in shifts:
                if shift.shift_date:
                    daily_hours[shift.shift_date] += shift.duration_hours
            
            if not daily_hours:
                return None
            
            # Sort days
            sorted_days = sorted(daily_hours.keys())
            
            # Prepare data
            days = []
            hours = []
            
            for day in sorted_days:
                days.append(day)
                hours.append(daily_hours[day])
            
            # Create figure
            fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Create bar chart
            bars = ax.bar(days, hours, color=self.colors[2], alpha=0.7)
            
            # Customize chart
            ax.set_title('Daily Hours Worked', fontsize=16, fontweight='bold', pad=20)
            ax.set_xlabel('Date', fontsize=12)
            ax.set_ylabel('Hours', fontsize=12)
            
            # Format x-axis dates
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            if len(days) > 7:
                ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(days)//7)))
            
            # Rotate x-axis labels
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
            # Add value labels on bars
            for bar, hour in zip(bars, hours):
                height = bar.get_height()
                if height > 0:
                    ax.annotate(f'{hour:.1f}',
                               xy=(bar.get_x() + bar.get_width() / 2, height),
                               xytext=(0, 3),
                               textcoords="offset points",
                               ha='center', va='bottom',
                               fontsize=9)
            
            # Add grid
            ax.grid(True, alpha=0.3, axis='y')
            ax.set_axisbelow(True)
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'daily_hours_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating daily hours chart: {e}")
            return None
    
    def generate_status_distribution_chart(self, shifts: List[Shift]) -> Optional[str]:
        """Generate pie chart showing distribution of shift statuses"""
        try:
            if not shifts:
                return None
            
            # Count shifts by status
            status_counts = Counter(shift.status for shift in shifts)
            
            if not status_counts:
                return None
            
            # Prepare data
            statuses = list(status_counts.keys())
            counts = list(status_counts.values())
            
            # Define colors for different statuses
            status_colors = {
                'completed': '#28a745',    # Green
                'scheduled': '#007bff',    # Blue
                'cancelled': '#dc3545',    # Red
                'in_progress': '#ffc107'   # Yellow
            }
            
            chart_colors = [status_colors.get(status, self.colors[i % len(self.colors)]) 
                          for i, status in enumerate(statuses)]
            
            # Create figure
            fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Create pie chart
            wedges, texts, autotexts = ax.pie(counts, labels=[s.title() for s in statuses], 
                                            autopct='%1.1f%%', colors=chart_colors,
                                            startangle=90, counterclock=False)
            
            # Customize chart
            ax.set_title('Shift Status Distribution', fontsize=16, fontweight='bold', pad=20)
            
            # Improve text readability
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(12)
            
            # Add legend with counts
            legend_labels = [f"{status.title()}: {count}" for status, count in zip(statuses, counts)]
            ax.legend(wedges, legend_labels, title="Status", loc="center left", 
                     bbox_to_anchor=(1, 0, 0.5, 1))
            
            # Equal aspect ratio ensures that pie is drawn as a circle
            ax.axis('equal')
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'status_distribution_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating status distribution chart: {e}")
            return None
    
    def generate_monthly_comparison_chart(self, shifts: List[Shift]) -> Optional[str]:
        """Generate bar chart comparing hours across months"""
        try:
            if not shifts:
                return None
            
            # Group shifts by month
            monthly_hours = defaultdict(float)
            for shift in shifts:
                if shift.shift_date:
                    month_key = (shift.shift_date.year, shift.shift_date.month)
                    monthly_hours[month_key] += shift.duration_hours
            
            if not monthly_hours:
                return None
            
            # Sort months
            sorted_months = sorted(monthly_hours.keys())
            
            # Prepare data
            month_labels = []
            hours = []
            
            for year, month in sorted_months:
                month_date = date(year, month, 1)
                month_labels.append(month_date.strftime('%b %Y'))
                hours.append(monthly_hours[(year, month)])
            
            # Create figure
            fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
            
            # Create bar chart
            bars = ax.bar(month_labels, hours, color=self.colors[3], alpha=0.8)
            
            # Customize chart
            ax.set_title('Monthly Hours Comparison', fontsize=16, fontweight='bold', pad=20)
            ax.set_xlabel('Month', fontsize=12)
            ax.set_ylabel('Total Hours', fontsize=12)
            
            # Rotate x-axis labels if many months
            if len(month_labels) > 6:
                ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, hour in zip(bars, hours):
                height = bar.get_height()
                if height > 0:
                    ax.annotate(f'{hour:.0f}h',
                               xy=(bar.get_x() + bar.get_width() / 2, height),
                               xytext=(0, 3),
                               textcoords="offset points",
                               ha='center', va='bottom',
                               fontsize=10)
            
            # Add grid
            ax.grid(True, alpha=0.3, axis='y')
            ax.set_axisbelow(True)
            
            # Tight layout
            plt.tight_layout()
            
            # Save chart
            filename = os.path.join(self.temp_dir, f'monthly_comparison_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            plt.savefig(filename, dpi=self.dpi, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except Exception as e:
            print(f"Error generating monthly comparison chart: {e}")
            return None
    
    def cleanup_temp_files(self, older_than_hours: int = 24):
        """Clean up temporary chart files older than specified hours"""
        try:
            import glob
            import time
            
            # Find all chart files in temp directory
            pattern = os.path.join(self.temp_dir, '*_hours_*.png')
            pattern2 = os.path.join(self.temp_dir, '*_trends_*.png')
            pattern3 = os.path.join(self.temp_dir, '*_distribution_*.png')
            pattern4 = os.path.join(self.temp_dir, '*_comparison_*.png')
            
            all_patterns = [pattern, pattern2, pattern3, pattern4]
            
            cutoff_time = time.time() - (older_than_hours * 3600)
            
            for pattern in all_patterns:
                for file_path in glob.glob(pattern):
                    try:
                        if os.path.getmtime(file_path) < cutoff_time:
                            os.remove(file_path)
                    except OSError:
                        pass  # File might be in use or already deleted
                        
        except Exception as e:
            print(f"Error cleaning up temp files: {e}")

