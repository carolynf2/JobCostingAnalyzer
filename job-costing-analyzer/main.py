"""
Job Costing Analyzer - Main CLI Application
Interactive command-line interface for job costing management
"""

import os
import sys
from datetime import datetime, date
from typing import Optional, Dict, Any

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import (
    DatabaseManager, ProjectManager, EmployeeManager, 
    LaborCostManager, MaterialCostManager, BudgetManager
)
from cost_engine import CostCalculationEngine
from reporting_system import ReportingSystem, DataExporter


class JobCostingApp:
    """Main application class for job costing analyzer"""
    
    def __init__(self):
        self.db = None
        self.project_manager = None
        self.employee_manager = None
        self.labor_manager = None
        self.material_manager = None
        self.budget_manager = None
        self.cost_engine = None
        self.reporting = None
        self.data_exporter = None
        
        self.initialize_system()
    
    def initialize_system(self):
        """Initialize database and managers"""
        try:
            self.db = DatabaseManager("job_costing.db")
            self.project_manager = ProjectManager(self.db)
            self.employee_manager = EmployeeManager(self.db)
            self.labor_manager = LaborCostManager(self.db)
            self.material_manager = MaterialCostManager(self.db)
            self.budget_manager = BudgetManager(self.db)
            self.cost_engine = CostCalculationEngine(self.db)
            self.reporting = ReportingSystem(self.db)
            self.data_exporter = DataExporter(self.db)
            
            print("Job Costing Analyzer initialized successfully!")
            
        except Exception as e:
            print(f"Error initializing system: {e}")
            sys.exit(1)
    
    def run(self):
        """Main application loop"""
        print("\n" + "="*60)
        print("🏗️  JOB COSTING ANALYZER")
        print("="*60)
        print("Welcome to the comprehensive job costing management system!")
        print("")
        
        while True:
            try:
                self.show_main_menu()
                choice = input("\nEnter your choice (1-9, Q to quit): ").strip().upper()
                
                if choice == 'Q':
                    self.quit_application()
                    break
                elif choice == '1':
                    self.project_management_menu()
                elif choice == '2':
                    self.employee_management_menu()
                elif choice == '3':
                    self.cost_tracking_menu()
                elif choice == '4':
                    self.budget_management_menu()
                elif choice == '5':
                    self.cost_analysis_menu()
                elif choice == '6':
                    self.reporting_menu()
                elif choice == '7':
                    self.data_export_menu()
                elif choice == '8':
                    self.sample_data_menu()
                elif choice == '9':
                    self.system_utilities_menu()
                else:
                    print("Invalid choice. Please try again.")
                    
            except KeyboardInterrupt:
                print("\n\nExiting...")
                self.quit_application()
                break
            except Exception as e:
                print(f"An error occurred: {e}")
                input("Press Enter to continue...")
    
    def show_main_menu(self):
        """Display the main menu"""
        print("\n" + "="*50)
        print("MAIN MENU")
        print("="*50)
        print("1. Project Management")
        print("2. Employee Management") 
        print("3. Cost Tracking")
        print("4. Budget Management")
        print("5. Cost Analysis")
        print("6. Reports & Analytics")
        print("7. Data Export")
        print("8. Sample Data Generation")
        print("9. System Utilities")
        print("Q. Quit")
    
    def project_management_menu(self):
        """Project management submenu"""
        while True:
            print("\n" + "="*40)
            print("PROJECT MANAGEMENT")
            print("="*40)
            print("1. Create New Project")
            print("2. List All Projects")
            print("3. View Project Details")
            print("4. Update Project")
            print("5. Project Cost Summary")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.create_project()
            elif choice == '2':
                self.list_all_projects()
            elif choice == '3':
                self.view_project_details()
            elif choice == '4':
                self.update_project()
            elif choice == '5':
                self.show_project_cost_summary()
            else:
                print("Invalid choice. Please try again.")
    
    def create_project(self):
        """Create a new project"""
        print("\n--- Create New Project ---")
        try:
            project_data = {}
            
            project_data['project_name'] = input("Project Name: ").strip()
            if not project_data['project_name']:
                print("Project name is required!")
                return
            
            project_data['project_code'] = input("Project Code (unique): ").strip().upper()
            if not project_data['project_code']:
                print("Project code is required!")
                return
            
            # Check if project code already exists
            existing = self.project_manager.get_project_by_code(project_data['project_code'])
            if existing:
                print(f"Project code '{project_data['project_code']}' already exists!")
                return
            
            project_data['client_name'] = input("Client Name: ").strip()
            project_data['project_manager'] = input("Project Manager: ").strip()
            project_data['project_type'] = input("Project Type (Construction/Software/Consulting/etc.): ").strip()
            
            start_date_str = input("Start Date (YYYY-MM-DD): ").strip()
            try:
                project_data['start_date'] = datetime.strptime(start_date_str, '%Y-%m-%d').date().isoformat()
            except ValueError:
                print("Invalid date format. Using today's date.")
                project_data['start_date'] = date.today().isoformat()
            
            end_date_str = input("End Date (YYYY-MM-DD, optional): ").strip()
            if end_date_str:
                try:
                    project_data['end_date'] = datetime.strptime(end_date_str, '%Y-%m-%d').date().isoformat()
                except ValueError:
                    print("Invalid end date format. Leaving blank.")
            
            try:
                budget_str = input("Budget Amount ($): ").strip()
                project_data['budget_amount'] = float(budget_str) if budget_str else 0
            except ValueError:
                project_data['budget_amount'] = 0
            
            try:
                contract_str = input("Contract Value ($): ").strip()
                project_data['contract_value'] = float(contract_str) if contract_str else 0
            except ValueError:
                project_data['contract_value'] = 0
            
            project_data['billing_method'] = input("Billing Method (Fixed/Time & Materials/Cost Plus): ").strip() or "Fixed"
            project_data['description'] = input("Description (optional): ").strip()
            
            project_id = self.project_manager.create_project(project_data)
            print(f"\nProject created successfully! ID: {project_id}")
            
            # Ask if user wants to set up budgets
            setup_budget = input("Set up budget categories now? (y/n): ").strip().lower()
            if setup_budget == 'y':
                self.setup_project_budget(project_id)
            
        except Exception as e:
            print(f"Error creating project: {e}")
    
    def list_all_projects(self):
        """List all projects"""
        print("\n--- All Projects ---")
        try:
            projects = self.project_manager.get_all_projects()
            
            if not projects:
                print("No projects found.")
                return
            
            print(f"\n{'ID':<4} {'Code':<10} {'Name':<25} {'Client':<20} {'Status':<12} {'Contract':<12}")
            print("-" * 95)
            
            for project in projects:
                print(f"{project['project_id']:<4} "
                      f"{project['project_code']:<10} "
                      f"{project['project_name'][:24]:<25} "
                      f"{project['client_name'][:19]:<20} "
                      f"{project['project_status']:<12} "
                      f"${project['contract_value']:>10,.0f}")
            
            print(f"\nTotal projects: {len(projects)}")
            
        except Exception as e:
            print(f"Error listing projects: {e}")
    
    def view_project_details(self):
        """View detailed information about a project"""
        print("\n--- Project Details ---")
        try:
            project_id = self.get_project_id_input()
            if not project_id:
                return
            
            project = self.project_manager.get_project_by_id(project_id)
            if not project:
                print("Project not found!")
                return
            
            print(f"\nProject Information:")
            print("-" * 40)
            print(f"ID: {project['project_id']}")
            print(f"Name: {project['project_name']}")
            print(f"Code: {project['project_code']}")
            print(f"Client: {project['client_name']}")
            print(f"Project Manager: {project.get('project_manager', 'Not set')}")
            print(f"Type: {project.get('project_type', 'Not set')}")
            print(f"Status: {project['project_status']}")
            print(f"Start Date: {project['start_date']}")
            print(f"End Date: {project.get('end_date', 'Not set')}")
            print(f"Budget: ${project['budget_amount']:,.2f}")
            print(f"Contract Value: ${project['contract_value']:,.2f}")
            print(f"Billing Method: {project['billing_method']}")
            print(f"Description: {project.get('description', 'None')}")
            
            # Show cost summary if available
            cost_summary = self.project_manager.get_project_cost_summary(project_id)
            if cost_summary and cost_summary['total_project_cost'] > 0:
                print(f"\nCost Summary:")
                print("-" * 20)
                print(f"Labor: ${cost_summary['total_labor_cost']:,.2f}")
                print(f"Materials: ${cost_summary['total_material_cost']:,.2f}")
                print(f"Equipment: ${cost_summary['total_equipment_cost']:,.2f}")
                print(f"Overhead: ${cost_summary['total_overhead_cost']:,.2f}")
                print(f"Subcontractors: ${cost_summary['total_subcontractor_cost']:,.2f}")
                print(f"Total Cost: ${cost_summary['total_project_cost']:,.2f}")
                print(f"Estimated Profit: ${cost_summary['estimated_profit']:,.2f}")
                print(f"Margin: {cost_summary['profit_margin_percent']:.1f}%")
            
        except Exception as e:
            print(f"Error viewing project details: {e}")
    
    def employee_management_menu(self):
        """Employee management submenu"""
        while True:
            print("\n" + "="*40)
            print("EMPLOYEE MANAGEMENT")
            print("="*40)
            print("1. Add New Employee")
            print("2. List All Employees")
            print("3. View Employee Details")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.add_employee()
            elif choice == '2':
                self.list_employees()
            elif choice == '3':
                self.view_employee_details()
            else:
                print("Invalid choice. Please try again.")
    
    def add_employee(self):
        """Add a new employee"""
        print("\n--- Add New Employee ---")
        try:
            employee_data = {}
            
            employee_data['employee_code'] = input("Employee Code (unique): ").strip().upper()
            if not employee_data['employee_code']:
                print("Employee code is required!")
                return
            
            employee_data['first_name'] = input("First Name: ").strip()
            employee_data['last_name'] = input("Last Name: ").strip()
            
            if not employee_data['first_name'] or not employee_data['last_name']:
                print("First and last name are required!")
                return
            
            employee_data['job_title'] = input("Job Title: ").strip()
            employee_data['department'] = input("Department: ").strip()
            
            try:
                rate_str = input("Standard Hourly Rate ($): ").strip()
                employee_data['standard_hourly_rate'] = float(rate_str)
            except ValueError:
                print("Invalid hourly rate. Using $0.00")
                employee_data['standard_hourly_rate'] = 0.0
            
            try:
                ot_str = input("Overtime Multiplier (default 1.5): ").strip()
                employee_data['overtime_multiplier'] = float(ot_str) if ot_str else 1.5
            except ValueError:
                employee_data['overtime_multiplier'] = 1.5
            
            hire_date_str = input("Hire Date (YYYY-MM-DD, optional): ").strip()
            if hire_date_str:
                try:
                    employee_data['hire_date'] = datetime.strptime(hire_date_str, '%Y-%m-%d').date().isoformat()
                except ValueError:
                    print("Invalid date format. Leaving blank.")
            
            employee_id = self.employee_manager.create_employee(employee_data)
            print(f"\nEmployee created successfully! ID: {employee_id}")
            
        except Exception as e:
            print(f"Error adding employee: {e}")
    
    def cost_tracking_menu(self):
        """Cost tracking submenu"""
        while True:
            print("\n" + "="*40)
            print("COST TRACKING")
            print("="*40)
            print("1. Add Labor Cost Entry")
            print("2. Add Material Cost Entry")
            print("3. View Project Labor Costs")
            print("4. View Project Material Costs")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.add_labor_cost()
            elif choice == '2':
                self.add_material_cost()
            elif choice == '3':
                self.view_project_labor_costs()
            elif choice == '4':
                self.view_project_material_costs()
            else:
                print("Invalid choice. Please try again.")
    
    def add_labor_cost(self):
        """Add labor cost entry"""
        print("\n--- Add Labor Cost Entry ---")
        try:
            # Get project
            project_id = self.get_project_id_input()
            if not project_id:
                return
            
            # Get employee
            employees = self.employee_manager.get_all_employees()
            if not employees:
                print("No employees found. Please add employees first.")
                return
            
            print("\nAvailable Employees:")
            for emp in employees[:10]:  # Show first 10
                print(f"{emp['employee_id']}: {emp['first_name']} {emp['last_name']} - {emp['job_title']}")
            
            try:
                employee_id = int(input("Enter Employee ID: ").strip())
            except ValueError:
                print("Invalid employee ID.")
                return
            
            labor_data = {'project_id': project_id, 'employee_id': employee_id}
            
            # Get work details
            work_date_str = input("Work Date (YYYY-MM-DD, default today): ").strip()
            if work_date_str:
                try:
                    labor_data['work_date'] = datetime.strptime(work_date_str, '%Y-%m-%d').date().isoformat()
                except ValueError:
                    print("Invalid date format. Using today.")
                    labor_data['work_date'] = date.today().isoformat()
            else:
                labor_data['work_date'] = date.today().isoformat()
            
            try:
                hours_str = input("Hours Worked: ").strip()
                labor_data['hours_worked'] = float(hours_str)
            except ValueError:
                print("Invalid hours worked.")
                return
            
            try:
                rate_str = input("Hourly Rate ($): ").strip()
                labor_data['hourly_rate'] = float(rate_str)
            except ValueError:
                print("Invalid hourly rate.")
                return
            
            try:
                ot_hours_str = input("Overtime Hours (default 0): ").strip()
                labor_data['overtime_hours'] = float(ot_hours_str) if ot_hours_str else 0
            except ValueError:
                labor_data['overtime_hours'] = 0
            
            if labor_data['overtime_hours'] > 0:
                try:
                    ot_rate_str = input("Overtime Rate ($): ").strip()
                    labor_data['overtime_rate'] = float(ot_rate_str)
                except ValueError:
                    labor_data['overtime_rate'] = labor_data['hourly_rate'] * 1.5
            else:
                labor_data['overtime_rate'] = 0
            
            labor_data['task_description'] = input("Task Description (optional): ").strip()
            
            billable = input("Is Billable? (y/n, default y): ").strip().lower()
            labor_data['is_billable'] = billable != 'n'
            
            labor_id = self.labor_manager.add_labor_cost(labor_data)
            total_cost = (labor_data['hours_worked'] * labor_data['hourly_rate'] + 
                         labor_data['overtime_hours'] * labor_data['overtime_rate'])
            print(f"\nLabor cost entry created successfully! ID: {labor_id}")
            print(f"Total Cost: ${total_cost:.2f}")
            
        except Exception as e:
            print(f"Error adding labor cost: {e}")
    
    def cost_analysis_menu(self):
        """Cost analysis submenu"""
        while True:
            print("\n" + "="*40)
            print("COST ANALYSIS")
            print("="*40)
            print("1. Project Cost Breakdown")
            print("2. Budget Variance Analysis")
            print("3. Profitability Analysis")
            print("4. Compare Multiple Projects")
            print("5. Cost per Unit Analysis")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.project_cost_breakdown()
            elif choice == '2':
                self.budget_variance_analysis()
            elif choice == '3':
                self.profitability_analysis()
            elif choice == '4':
                self.compare_projects()
            elif choice == '5':
                self.cost_per_unit_analysis()
            else:
                print("Invalid choice. Please try again.")
    
    def project_cost_breakdown(self):
        """Show detailed project cost breakdown"""
        print("\n--- Project Cost Breakdown ---")
        try:
            project_id = self.get_project_id_input()
            if not project_id:
                return
            
            project_costs = self.cost_engine.calculate_project_costs(project_id)
            
            print(f"\nCost Breakdown for: {project_costs['project_name']}")
            print("=" * 60)
            
            cost_breakdown = project_costs['cost_breakdown']
            
            # Labor costs
            labor = cost_breakdown['labor']
            print(f"LABOR COSTS: ${labor['total']:,.2f}")
            print(f"  Total Hours: {labor['total_hours']:,.1f}")
            print(f"  Average Rate: ${labor['average_hourly_rate']:.2f}/hour")
            print(f"  Employees: {labor['unique_employees']}")
            
            if labor['employee_breakdown']:
                print("  Top Contributors:")
                for emp in labor['employee_breakdown'][:3]:
                    print(f"    {emp['employee_name']}: ${emp['employee_total_cost']:,.2f} ({emp['employee_total_hours']:.1f}h)")
            print()
            
            # Material costs
            materials = cost_breakdown['materials']
            print(f"MATERIAL COSTS: ${materials['total']:,.2f}")
            print(f"  Suppliers: {materials['unique_suppliers']}")
            print(f"  Categories: {materials['unique_categories']}")
            print()
            
            # Other costs
            equipment = cost_breakdown['equipment']
            overhead = cost_breakdown['overhead']
            subcontractors = cost_breakdown['subcontractors']
            
            print(f"EQUIPMENT COSTS: ${equipment['total']:,.2f}")
            print(f"OVERHEAD COSTS: ${overhead['total']:,.2f}")
            print(f"  Direct: ${overhead['direct_overhead']:,.2f}")
            print(f"  Allocated: ${overhead['allocated_overhead']:,.2f}")
            print(f"SUBCONTRACTOR COSTS: ${subcontractors['total']:,.2f}")
            print()
            
            # Summary
            summary = project_costs['cost_summary']
            print("COST SUMMARY:")
            print("-" * 30)
            print(f"Total Direct Costs: ${summary['total_direct_costs']:,.2f}")
            print(f"Total Overhead: ${summary['total_overhead_costs']:,.2f}")
            print(f"TOTAL PROJECT COST: ${summary['total_project_cost']:,.2f}")
            print()
            print(f"Contract Value: ${project_costs['contract_value']:,.2f}")
            print(f"Estimated Profit: ${summary['estimated_profit']:,.2f}")
            print(f"Profit Margin: {summary['profit_margin_percent']:.2f}%")
            
        except Exception as e:
            print(f"Error in cost breakdown analysis: {e}")
    
    def reporting_menu(self):
        """Reporting submenu"""
        while True:
            print("\n" + "="*40)
            print("REPORTS & ANALYTICS")
            print("="*40)
            print("1. Project Cost Report")
            print("2. All Projects Summary")
            print("3. Employee Productivity Report")
            print("4. Cost Trend Analysis")
            print("5. Generate Cost Visualization")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.generate_project_cost_report()
            elif choice == '2':
                self.all_projects_summary_report()
            elif choice == '3':
                self.employee_productivity_report()
            elif choice == '4':
                self.cost_trend_analysis()
            elif choice == '5':
                self.generate_cost_visualization()
            else:
                print("Invalid choice. Please try again.")
    
    def generate_project_cost_report(self):
        """Generate detailed project cost report"""
        print("\n--- Project Cost Report ---")
        try:
            project_id = self.get_project_id_input()
            if not project_id:
                return
            
            export_format = input("Export format (console/csv/html, default console): ").strip().lower()
            if export_format not in ['console', 'csv', 'html']:
                export_format = 'console'
            
            result = self.reporting.generate_project_cost_report(project_id, export_format)
            
            if export_format == 'console':
                print(result)
            else:
                print(f"Report exported to: {result}")
            
        except Exception as e:
            print(f"Error generating project cost report: {e}")
    
    def sample_data_menu(self):
        """Sample data generation menu"""
        while True:
            print("\n" + "="*40)
            print("SAMPLE DATA GENERATION")
            print("="*40)
            print("1. Generate Sample Projects")
            print("2. Generate Sample Employees")
            print("3. Generate Sample Costs (for existing projects)")
            print("4. Generate Complete Sample Dataset")
            print("B. Back to Main Menu")
            
            choice = input("\nEnter your choice: ").strip().upper()
            
            if choice == 'B':
                break
            elif choice == '1':
                self.generate_sample_projects()
            elif choice == '2':
                self.generate_sample_employees()
            elif choice == '3':
                self.generate_sample_costs()
            elif choice == '4':
                self.generate_complete_sample_data()
            else:
                print("Invalid choice. Please try again.")
    
    def generate_complete_sample_data(self):
        """Generate a complete sample dataset"""
        print("\n--- Generate Complete Sample Dataset ---")
        print("This will create sample projects, employees, and cost data for testing.")
        
        confirm = input("Continue? (y/n): ").strip().lower()
        if confirm != 'y':
            return
        
        try:
            from sample_data_generator import SampleDataGenerator
            generator = SampleDataGenerator(self.db)
            
            print("Generating sample data...")
            result = generator.generate_complete_dataset()
            
            print(f"\nSample data generated successfully!")
            print(f"Projects created: {result['projects_created']}")
            print(f"Employees created: {result['employees_created']}")
            print(f"Labor entries created: {result['labor_entries_created']}")
            print(f"Material entries created: {result['material_entries_created']}")
            print(f"Budget entries created: {result['budget_entries_created']}")
            
        except ImportError:
            print("Sample data generator not found. Creating basic sample data...")
            self.create_basic_sample_data()
        except Exception as e:
            print(f"Error generating sample data: {e}")
    
    def create_basic_sample_data(self):
        """Create basic sample data"""
        try:
            # Create sample employees
            employees_data = [
                {'employee_code': 'EMP001', 'first_name': 'John', 'last_name': 'Smith', 
                 'job_title': 'Project Manager', 'department': 'Management', 'standard_hourly_rate': 75.00},
                {'employee_code': 'EMP002', 'first_name': 'Jane', 'last_name': 'Doe', 
                 'job_title': 'Senior Developer', 'department': 'Engineering', 'standard_hourly_rate': 65.00},
                {'employee_code': 'EMP003', 'first_name': 'Mike', 'last_name': 'Wilson', 
                 'job_title': 'Construction Worker', 'department': 'Labor', 'standard_hourly_rate': 35.00}
            ]
            
            for emp_data in employees_data:
                try:
                    self.employee_manager.create_employee(emp_data)
                except:
                    pass  # Employee might already exist
            
            # Create sample projects
            projects_data = [
                {'project_name': 'Office Building Construction', 'project_code': 'PROJ001',
                 'client_name': 'ABC Corporation', 'project_type': 'Construction',
                 'start_date': '2024-01-15', 'budget_amount': 500000, 'contract_value': 600000},
                {'project_name': 'Software Development Project', 'project_code': 'PROJ002',
                 'client_name': 'Tech Solutions Inc', 'project_type': 'Software',
                 'start_date': '2024-02-01', 'budget_amount': 200000, 'contract_value': 250000}
            ]
            
            for proj_data in projects_data:
                try:
                    project_id = self.project_manager.create_project(proj_data)
                    # Set up basic budgets
                    for category in ['Labor', 'Materials', 'Equipment', 'Overhead']:
                        budget_amount = proj_data['budget_amount'] * (0.4 if category == 'Labor' else 0.2)
                        self.budget_manager.set_project_budget(project_id, category, budget_amount)
                except:
                    pass  # Project might already exist
            
            print("Basic sample data created successfully!")
            
        except Exception as e:
            print(f"Error creating basic sample data: {e}")
    
    # Utility methods
    def get_project_id_input(self) -> Optional[int]:
        """Get project ID from user input"""
        try:
            # Show recent projects for reference
            projects = self.project_manager.get_all_projects()
            if not projects:
                print("No projects found. Please create a project first.")
                return None
            
            print("\nRecent Projects:")
            for project in projects[:5]:  # Show first 5
                print(f"{project['project_id']}: {project['project_name']} ({project['project_code']})")
            
            project_id = int(input("Enter Project ID: ").strip())
            return project_id
            
        except ValueError:
            print("Invalid project ID.")
            return None
    
    def quit_application(self):
        """Clean shutdown of the application"""
        print("\nShutting down Job Costing Analyzer...")
        if self.db:
            self.db.close()
        print("Thank you for using Job Costing Analyzer!")


def main():
    """Main entry point"""
    try:
        app = JobCostingApp()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()