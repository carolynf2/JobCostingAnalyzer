"""
Job Costing Analyzer - Reporting System
Advanced reporting and analysis capabilities for job costing data
"""

import os
import csv
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Optional
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from io import StringIO
from database import DatabaseManager
from cost_engine import CostCalculationEngine


class ReportingSystem:
    """Comprehensive reporting system for job costing analysis"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.cost_engine = CostCalculationEngine(db)
        self.reports_dir = "reports"
        self._ensure_reports_directory()
    
    def _ensure_reports_directory(self):
        """Ensure reports directory exists"""
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_project_cost_report(self, project_id: int, export_format: str = 'console') -> str:
        """
        Generate comprehensive project cost report
        
        Args:
            project_id: ID of the project
            export_format: 'console', 'csv', or 'html'
            
        Returns:
            Report content or filename if exported
        """
        try:
            project_costs = self.cost_engine.calculate_project_costs(project_id)
            variance_analysis = self.cost_engine.analyze_cost_variance(project_id)
            profitability = self.cost_engine.generate_profitability_analysis(project_id)
            
            report_data = {
                'project_costs': project_costs,
                'variance_analysis': variance_analysis,
                'profitability': profitability,
                'generated_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            if export_format == 'console':
                return self._format_project_report_console(report_data)
            elif export_format == 'csv':
                return self._export_project_report_csv(report_data)
            elif export_format == 'html':
                return self._export_project_report_html(report_data)
            else:
                raise ValueError(f"Unsupported export format: {export_format}")
                
        except Exception as e:
            return f"Error generating project cost report: {str(e)}"
    
    def _format_project_report_console(self, report_data: Dict) -> str:
        """Format project report for console display"""
        project_costs = report_data['project_costs']
        variance_analysis = report_data['variance_analysis']
        profitability = report_data['profitability']
        
        report = []
        report.append("=" * 80)
        report.append(f"PROJECT COST REPORT - {project_costs['project_name'].upper()}")
        report.append("=" * 80)
        report.append(f"Project Code: {project_costs['project_code']}")
        report.append(f"Contract Value: ${project_costs['contract_value']:,.2f}")
        report.append(f"Generated: {report_data['generated_date']}")
        report.append("")
        
        # Cost Breakdown
        report.append("COST BREAKDOWN:")
        report.append("-" * 40)
        cost_breakdown = project_costs['cost_breakdown']
        
        report.append(f"Labor Costs:        ${cost_breakdown['labor']['total']:>12,.2f}")
        report.append(f"  Total Hours:      {cost_breakdown['labor']['total_hours']:>12,.1f}")
        report.append(f"  Avg Hourly Rate:  ${cost_breakdown['labor']['average_hourly_rate']:>12,.2f}")
        report.append("")
        
        report.append(f"Material Costs:     ${cost_breakdown['materials']['total']:>12,.2f}")
        report.append(f"  Suppliers:        {cost_breakdown['materials']['unique_suppliers']:>12}")
        report.append(f"  Categories:       {cost_breakdown['materials']['unique_categories']:>12}")
        report.append("")
        
        report.append(f"Equipment Costs:    ${cost_breakdown['equipment']['total']:>12,.2f}")
        report.append(f"Overhead Costs:     ${cost_breakdown['overhead']['total']:>12,.2f}")
        report.append(f"Subcontractor:      ${cost_breakdown['subcontractors']['total']:>12,.2f}")
        report.append("-" * 40)
        
        # Cost Summary
        cost_summary = project_costs['cost_summary']
        report.append(f"Total Project Cost: ${cost_summary['total_project_cost']:>12,.2f}")
        report.append(f"Estimated Profit:   ${cost_summary['estimated_profit']:>12,.2f}")
        report.append(f"Profit Margin:      {cost_summary['profit_margin_percent']:>12.2f}%")
        report.append("")
        
        # Variance Analysis
        if 'error' not in variance_analysis:
            report.append("BUDGET VARIANCE ANALYSIS:")
            report.append("-" * 50)
            for category, analysis in variance_analysis['category_analysis'].items():
                status_symbol = "⚠" if analysis['variance'] > 0 else "✓" if analysis['variance'] < 0 else "="
                report.append(f"{category:<12} | Budget: ${analysis['budgeted']:>10,.2f} | "
                            f"Actual: ${analysis['actual']:>10,.2f} | "
                            f"Variance: {status_symbol}${analysis['variance']:>8,.2f} ({analysis['variance_percent']:>6.1f}%)")
            
            overall = variance_analysis['overall_summary']
            report.append("-" * 50)
            report.append(f"OVERALL STATUS: {overall['overall_status']}")
            report.append(f"Total Variance: ${overall['total_variance']:,.2f} ({overall['total_variance_percent']:.1f}%)")
        
        report.append("")
        
        # Profitability Analysis
        financial = profitability['financial_summary']
        report.append("PROFITABILITY ANALYSIS:")
        report.append("-" * 30)
        report.append(f"Gross Margin:       {financial['gross_margin_percent']:>6.2f}%")
        report.append(f"Markup:             {financial['markup_percent']:>6.2f}%")
        report.append(f"Status:             {profitability['profitability_status']}")
        
        return "\n".join(report)
    
    def _export_project_report_csv(self, report_data: Dict) -> str:
        """Export project report to CSV format"""
        project_costs = report_data['project_costs']
        filename = f"{self.reports_dir}/project_cost_report_{project_costs['project_code']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header information
            writer.writerow(['Project Cost Report'])
            writer.writerow(['Project Name', project_costs['project_name']])
            writer.writerow(['Project Code', project_costs['project_code']])
            writer.writerow(['Contract Value', project_costs['contract_value']])
            writer.writerow(['Generated Date', report_data['generated_date']])
            writer.writerow([])
            
            # Cost breakdown
            writer.writerow(['Cost Category', 'Amount', 'Details'])
            cost_breakdown = project_costs['cost_breakdown']
            
            writer.writerow(['Labor', cost_breakdown['labor']['total'], 
                           f"Hours: {cost_breakdown['labor']['total_hours']}, Avg Rate: ${cost_breakdown['labor']['average_hourly_rate']}"])
            writer.writerow(['Materials', cost_breakdown['materials']['total'],
                           f"Suppliers: {cost_breakdown['materials']['unique_suppliers']}, Categories: {cost_breakdown['materials']['unique_categories']}"])
            writer.writerow(['Equipment', cost_breakdown['equipment']['total'], ''])
            writer.writerow(['Overhead', cost_breakdown['overhead']['total'], ''])
            writer.writerow(['Subcontractors', cost_breakdown['subcontractors']['total'], ''])
            
            writer.writerow([])
            
            # Summary
            cost_summary = project_costs['cost_summary']
            writer.writerow(['Summary'])
            writer.writerow(['Total Project Cost', cost_summary['total_project_cost']])
            writer.writerow(['Estimated Profit', cost_summary['estimated_profit']])
            writer.writerow(['Profit Margin %', cost_summary['profit_margin_percent']])
        
        return filename
    
    def generate_all_projects_summary(self, export_format: str = 'console') -> str:
        """Generate summary report for all projects"""
        try:
            projects = self.db.execute_query("SELECT * FROM project_cost_summary ORDER BY total_project_cost DESC")
            
            if export_format == 'console':
                return self._format_all_projects_console(projects)
            elif export_format == 'csv':
                return self._export_all_projects_csv(projects)
            else:
                raise ValueError(f"Unsupported export format: {export_format}")
                
        except Exception as e:
            return f"Error generating projects summary: {str(e)}"
    
    def _format_all_projects_console(self, projects: List[Dict]) -> str:
        """Format all projects summary for console"""
        if not projects:
            return "No projects found in the system."
        
        report = []
        report.append("=" * 120)
        report.append("ALL PROJECTS COST SUMMARY")
        report.append("=" * 120)
        report.append(f"{'Project':<20} {'Code':<12} {'Status':<12} {'Contract':<12} {'Total Cost':<12} {'Profit':<12} {'Margin %':<10}")
        report.append("-" * 120)
        
        total_contract = 0
        total_cost = 0
        total_profit = 0
        
        for project in projects:
            contract_value = float(project.get('contract_value', 0))
            project_cost = float(project.get('total_project_cost', 0))
            profit = float(project.get('estimated_profit', 0))
            margin = float(project.get('profit_margin_percent', 0))
            
            total_contract += contract_value
            total_cost += project_cost
            total_profit += profit
            
            report.append(f"{project['project_name'][:19]:<20} "
                         f"{project['project_code']:<12} "
                         f"{project['project_status']:<12} "
                         f"${contract_value:>10,.0f} "
                         f"${project_cost:>10,.0f} "
                         f"${profit:>10,.0f} "
                         f"{margin:>8.1f}%")
        
        report.append("-" * 120)
        overall_margin = (total_profit / total_contract * 100) if total_contract > 0 else 0
        report.append(f"{'TOTALS':<20} {'':<12} {'':<12} "
                     f"${total_contract:>10,.0f} "
                     f"${total_cost:>10,.0f} "
                     f"${total_profit:>10,.0f} "
                     f"{overall_margin:>8.1f}%")
        
        report.append("")
        report.append(f"Total Projects: {len(projects)}")
        report.append(f"Average Margin: {overall_margin:.1f}%")
        
        return "\n".join(report)
    
    def _export_all_projects_csv(self, projects: List[Dict]) -> str:
        """Export all projects summary to CSV"""
        filename = f"{self.reports_dir}/all_projects_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            if not projects:
                csvfile.write("No projects found")
                return filename
            
            # Write header
            fieldnames = ['project_name', 'project_code', 'client_name', 'project_status', 
                         'contract_value', 'total_project_cost', 'estimated_profit', 'profit_margin_percent']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # Write project data
            for project in projects:
                writer.writerow({
                    'project_name': project.get('project_name', ''),
                    'project_code': project.get('project_code', ''),
                    'client_name': project.get('client_name', ''),
                    'project_status': project.get('project_status', ''),
                    'contract_value': project.get('contract_value', 0),
                    'total_project_cost': project.get('total_project_cost', 0),
                    'estimated_profit': project.get('estimated_profit', 0),
                    'profit_margin_percent': project.get('profit_margin_percent', 0)
                })
        
        return filename
    
    def generate_cost_trend_analysis(self, days_back: int = 30) -> Dict[str, Any]:
        """Generate cost trend analysis over time"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days_back)
        
        # Labor cost trends
        labor_query = """
        SELECT 
            DATE(work_date) as date,
            SUM(total_labor_cost) as daily_labor_cost,
            SUM(hours_worked) as daily_hours
        FROM labor_costs
        WHERE work_date BETWEEN ? AND ?
        GROUP BY DATE(work_date)
        ORDER BY date
        """
        
        labor_trends = self.db.execute_query(labor_query, (start_date.isoformat(), end_date.isoformat()))
        
        # Material cost trends
        material_query = """
        SELECT 
            DATE(purchase_date) as date,
            SUM(total_material_cost) as daily_material_cost,
            COUNT(*) as daily_purchases
        FROM material_costs
        WHERE purchase_date BETWEEN ? AND ?
        GROUP BY DATE(purchase_date)
        ORDER BY date
        """
        
        material_trends = self.db.execute_query(material_query, (start_date.isoformat(), end_date.isoformat()))
        
        return {
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'days': days_back
            },
            'labor_trends': labor_trends,
            'material_trends': material_trends,
            'generated_date': datetime.now().isoformat()
        }
    
    def generate_employee_productivity_report(self, days_back: int = 30) -> str:
        """Generate employee productivity report"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days_back)
        
        query = """
        SELECT 
            e.first_name || ' ' || e.last_name as employee_name,
            e.job_title,
            COUNT(DISTINCT lc.project_id) as projects_worked,
            SUM(lc.hours_worked) as total_hours,
            SUM(lc.total_labor_cost) as total_cost_generated,
            AVG(lc.hourly_rate) as avg_hourly_rate,
            SUM(lc.total_labor_cost) / NULLIF(SUM(lc.hours_worked), 0) as productivity_rate
        FROM employees e
        JOIN labor_costs lc ON e.employee_id = lc.employee_id
        WHERE lc.work_date BETWEEN ? AND ?
        GROUP BY e.employee_id, e.first_name, e.last_name, e.job_title
        ORDER BY total_cost_generated DESC
        """
        
        productivity_data = self.db.execute_query(query, (start_date.isoformat(), end_date.isoformat()))
        
        if not productivity_data:
            return f"No employee productivity data found for the period {start_date} to {end_date}"
        
        report = []
        report.append("=" * 100)
        report.append(f"EMPLOYEE PRODUCTIVITY REPORT ({start_date} to {end_date})")
        report.append("=" * 100)
        report.append(f"{'Employee':<25} {'Title':<20} {'Projects':<9} {'Hours':<8} {'Cost Gen.':<12} {'Avg Rate':<10}")
        report.append("-" * 100)
        
        total_hours = 0
        total_cost = 0
        
        for emp in productivity_data:
            total_hours += float(emp.get('total_hours', 0))
            total_cost += float(emp.get('total_cost_generated', 0))
            
            report.append(f"{emp['employee_name'][:24]:<25} "
                         f"{emp['job_title'][:19]:<20} "
                         f"{emp['projects_worked']:>8} "
                         f"{emp['total_hours']:>7.1f} "
                         f"${emp['total_cost_generated']:>10,.0f} "
                         f"${emp['avg_hourly_rate']:>8.2f}")
        
        report.append("-" * 100)
        report.append(f"{'TOTALS':<25} {'':<20} {'':<9} {total_hours:>7.1f} ${total_cost:>10,.0f}")
        report.append(f"Average productivity rate: ${total_cost/total_hours:.2f} per hour" if total_hours > 0 else "")
        
        return "\n".join(report)
    
    def create_cost_visualization(self, project_id: int) -> str:
        """Create cost breakdown visualization for a project"""
        try:
            import matplotlib.pyplot as plt
            
            project_costs = self.cost_engine.calculate_project_costs(project_id)
            
            # Prepare data for pie chart
            categories = []
            amounts = []
            
            cost_breakdown = project_costs['cost_breakdown']
            for category, costs in cost_breakdown.items():
                amount = costs['total'] if isinstance(costs, dict) else costs
                if amount > 0:  # Only include non-zero costs
                    categories.append(category.capitalize())
                    amounts.append(amount)
            
            if not amounts:
                return "No cost data available for visualization"
            
            # Create pie chart
            plt.figure(figsize=(10, 8))
            colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
            
            plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90, colors=colors)
            plt.title(f"Cost Breakdown - {project_costs['project_name']}\nTotal Cost: ${sum(amounts):,.2f}")
            
            # Save chart
            filename = f"{self.reports_dir}/cost_breakdown_{project_costs['project_code']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            
            return filename
            
        except ImportError:
            return "Matplotlib not available - install with: pip install matplotlib"
        except Exception as e:
            return f"Error creating visualization: {str(e)}"


class DataExporter:
    """Utility class for exporting data in various formats"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.exports_dir = "exports"
        self._ensure_exports_directory()
    
    def _ensure_exports_directory(self):
        """Ensure exports directory exists"""
        if not os.path.exists(self.exports_dir):
            os.makedirs(self.exports_dir)
    
    def export_all_labor_costs(self) -> str:
        """Export all labor costs to CSV"""
        query = """
        SELECT 
            lc.*,
            p.project_name,
            p.project_code,
            e.first_name || ' ' || e.last_name as employee_name,
            cc.cost_center_name
        FROM labor_costs lc
        JOIN projects p ON lc.project_id = p.project_id
        JOIN employees e ON lc.employee_id = e.employee_id
        LEFT JOIN cost_centers cc ON lc.cost_center_id = cc.cost_center_id
        ORDER BY lc.work_date DESC
        """
        
        labor_data = self.db.execute_query(query)
        filename = f"{self.exports_dir}/all_labor_costs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        if labor_data:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = labor_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for row in labor_data:
                    writer.writerow(row)
        
        return filename
    
    def export_all_material_costs(self) -> str:
        """Export all material costs to CSV"""
        query = """
        SELECT 
            mc.*,
            p.project_name,
            p.project_code,
            cc.cost_center_name
        FROM material_costs mc
        JOIN projects p ON mc.project_id = p.project_id
        LEFT JOIN cost_centers cc ON mc.cost_center_id = cc.cost_center_id
        ORDER BY mc.purchase_date DESC
        """
        
        material_data = self.db.execute_query(query)
        filename = f"{self.exports_dir}/all_material_costs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        if material_data:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = material_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for row in material_data:
                    writer.writerow(row)
        
        return filename