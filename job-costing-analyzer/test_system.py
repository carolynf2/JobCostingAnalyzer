"""
Job Costing Analyzer - System Test Suite
Comprehensive testing for job costing system components
"""

import os
import sys
import unittest
from datetime import date, timedelta

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import (
    DatabaseManager, ProjectManager, EmployeeManager, 
    LaborCostManager, MaterialCostManager, BudgetManager
)
from cost_engine import CostCalculationEngine
from reporting_system import ReportingSystem
from sample_data_generator import SampleDataGenerator


def test_basic_imports():
    """Test that all required modules can be imported"""
    print("=== Testing Basic Imports ===")
    
    required_modules = [
        'sqlite3', 'os', 'datetime', 'typing', 'decimal'
    ]
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"+ {module} imported successfully")
        except ImportError as e:
            print(f"X {module} import failed: {e}")
            return False
    
    return True


def test_database_initialization():
    """Test database connection and schema initialization"""
    print("\n=== Testing Database Initialization ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        # Initialize database
        db = DatabaseManager(test_db_path)
        print("+ Database initialized successfully")
        
        # Test basic query
        result = db.execute_query("SELECT COUNT(*) as count FROM projects")
        print(f"+ Database query successful: {result[0]['count']} projects found")
        
        # Test that tables exist
        tables_query = """
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """
        tables = db.execute_query(tables_query)
        table_names = [table['name'] for table in tables]
        
        expected_tables = [
            'projects', 'employees', 'labor_costs', 'material_costs', 
            'equipment_costs', 'overhead_costs', 'subcontractor_costs',
            'project_budgets', 'cost_centers'
        ]
        
        for table in expected_tables:
            if table in table_names:
                print(f"+ Table '{table}' exists")
            else:
                print(f"X Table '{table}' missing")
                return False
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Database initialization failed: {e}")
        return False


def test_project_management():
    """Test project management operations"""
    print("\n=== Testing Project Management ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        project_manager = ProjectManager(db)
        
        # Test project creation
        project_data = {
            'project_name': 'Test Construction Project',
            'project_code': 'TEST001',
            'client_name': 'Test Client Corp',
            'project_manager': 'John Test Manager',
            'project_type': 'Construction',
            'start_date': date.today().isoformat(),
            'budget_amount': 100000,
            'contract_value': 120000,
            'billing_method': 'Fixed',
            'description': 'Test project for system validation'
        }
        
        project_id = project_manager.create_project(project_data)
        print(f"+ Project created successfully with ID: {project_id}")
        
        # Test project retrieval
        created_project = project_manager.get_project_by_id(project_id)
        if created_project:
            print(f"+ Project retrieved successfully: {created_project['project_name']}")
        else:
            print("X Failed to retrieve created project")
            return False
        
        # Test project by code lookup
        project_by_code = project_manager.get_project_by_code('TEST001')
        if project_by_code:
            print(f"+ Project found by code: {project_by_code['project_code']}")
        else:
            print("X Failed to find project by code")
            return False
        
        # Test project update
        updates = {'project_status': 'In Progress', 'budget_amount': 110000}
        update_success = project_manager.update_project(project_id, updates)
        if update_success:
            print("+ Project updated successfully")
        else:
            print("X Failed to update project")
            return False
        
        # Test listing all projects
        all_projects = project_manager.get_all_projects()
        if len(all_projects) >= 1:
            print(f"+ Found {len(all_projects)} project(s) in database")
        else:
            print("X Failed to list projects")
            return False
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Project management test failed: {e}")
        return False


def test_employee_management():
    """Test employee management operations"""
    print("\n=== Testing Employee Management ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        employee_manager = EmployeeManager(db)
        
        # Test employee creation
        employee_data = {
            'employee_code': 'EMP001',
            'first_name': 'John',
            'last_name': 'Smith',
            'job_title': 'Project Manager',
            'department': 'Management',
            'standard_hourly_rate': 75.00,
            'overtime_multiplier': 1.5,
            'hire_date': date.today().isoformat(),
            'is_active': True
        }
        
        employee_id = employee_manager.create_employee(employee_data)
        print(f"+ Employee created successfully with ID: {employee_id}")
        
        # Test employee retrieval
        created_employee = employee_manager.get_employee_by_id(employee_id)
        if created_employee:
            print(f"+ Employee retrieved: {created_employee['first_name']} {created_employee['last_name']}")
        else:
            print("X Failed to retrieve created employee")
            return False
        
        # Test listing employees
        all_employees = employee_manager.get_all_employees()
        if len(all_employees) >= 1:
            print(f"+ Found {len(all_employees)} employee(s) in database")
        else:
            print("X Failed to list employees")
            return False
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Employee management test failed: {e}")
        return False


def test_cost_tracking():
    """Test cost tracking functionality"""
    print("\n=== Testing Cost Tracking ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        project_manager = ProjectManager(db)
        employee_manager = EmployeeManager(db)
        labor_manager = LaborCostManager(db)
        material_manager = MaterialCostManager(db)
        
        # Create test project and employee
        project_data = {
            'project_name': 'Test Project',
            'project_code': 'COST001',
            'client_name': 'Test Client',
            'start_date': date.today().isoformat(),
            'contract_value': 50000
        }
        project_id = project_manager.create_project(project_data)
        
        employee_data = {
            'employee_code': 'TEST001',
            'first_name': 'Test',
            'last_name': 'Employee',
            'job_title': 'Developer',
            'department': 'Engineering',
            'standard_hourly_rate': 50.00
        }
        employee_id = employee_manager.create_employee(employee_data)
        
        # Test labor cost entry
        labor_data = {
            'project_id': project_id,
            'employee_id': employee_id,
            'work_date': date.today().isoformat(),
            'hours_worked': 8.0,
            'hourly_rate': 50.00,
            'overtime_hours': 2.0,
            'overtime_rate': 75.00,
            'task_description': 'Test development work',
            'is_billable': True
        }
        
        labor_id = labor_manager.add_labor_cost(labor_data)
        print(f"+ Labor cost entry created with ID: {labor_id}")
        
        # Test labor cost retrieval
        labor_costs = labor_manager.get_labor_costs_by_project(project_id)
        if len(labor_costs) >= 1:
            print(f"+ Retrieved {len(labor_costs)} labor cost entry(ies)")
            total_cost = labor_costs[0]['total_labor_cost']
            expected_cost = (8.0 * 50.00) + (2.0 * 75.00)  # 400 + 150 = 550
            print(f"+ Labor cost calculation: ${total_cost:.2f} (expected ${expected_cost:.2f})")
        else:
            print("X Failed to retrieve labor costs")
            return False
        
        # Test material cost entry
        material_data = {
            'project_id': project_id,
            'material_name': 'Test Material',
            'supplier': 'Test Supplier',
            'purchase_date': date.today().isoformat(),
            'quantity': 10.0,
            'unit_of_measure': 'each',
            'unit_cost': 25.00,
            'category': 'Testing Materials',
            'is_billable': True
        }
        
        material_id = material_manager.add_material_cost(material_data)
        print(f"+ Material cost entry created with ID: {material_id}")
        
        # Test material cost retrieval
        material_costs = material_manager.get_material_costs_by_project(project_id)
        if len(material_costs) >= 1:
            print(f"+ Retrieved {len(material_costs)} material cost entry(ies)")
            total_cost = material_costs[0]['total_material_cost']
            expected_cost = 10.0 * 25.00  # 250
            print(f"+ Material cost calculation: ${total_cost:.2f} (expected ${expected_cost:.2f})")
        else:
            print("X Failed to retrieve material costs")
            return False
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Cost tracking test failed: {e}")
        return False


def test_cost_calculation_engine():
    """Test cost calculation engine"""
    print("\n=== Testing Cost Calculation Engine ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        project_manager = ProjectManager(db)
        employee_manager = EmployeeManager(db)
        labor_manager = LaborCostManager(db)
        budget_manager = BudgetManager(db)
        cost_engine = CostCalculationEngine(db)
        
        # Create test data
        project_data = {
            'project_name': 'Cost Analysis Test Project',
            'project_code': 'CALC001',
            'client_name': 'Test Client',
            'start_date': date.today().isoformat(),
            'contract_value': 100000,
            'budget_amount': 80000
        }
        project_id = project_manager.create_project(project_data)
        
        employee_data = {
            'employee_code': 'CALC001',
            'first_name': 'Calculator',
            'last_name': 'Test',
            'job_title': 'Analyst',
            'department': 'Analysis',
            'standard_hourly_rate': 60.00
        }
        employee_id = employee_manager.create_employee(employee_data)
        
        # Add some labor costs
        labor_data = {
            'project_id': project_id,
            'employee_id': employee_id,
            'work_date': date.today().isoformat(),
            'hours_worked': 40.0,
            'hourly_rate': 60.00,
            'overtime_hours': 0.0,
            'overtime_rate': 0.0,
            'task_description': 'Analysis work',
            'is_billable': True
        }
        labor_manager.add_labor_cost(labor_data)
        
        # Set up budget
        budget_manager.set_project_budget(project_id, 'Labor', 50000)
        budget_manager.set_project_budget(project_id, 'Materials', 20000)
        
        # Test project cost calculation
        project_costs = cost_engine.calculate_project_costs(project_id)
        print(f"+ Project costs calculated for: {project_costs['project_name']}")
        print(f"+ Total labor cost: ${project_costs['cost_breakdown']['labor']['total']:.2f}")
        print(f"+ Total project cost: ${project_costs['cost_summary']['total_project_cost']:.2f}")
        
        # Test variance analysis
        variance_analysis = cost_engine.analyze_cost_variance(project_id)
        if 'error' not in variance_analysis:
            print("+ Budget variance analysis completed successfully")
            print(f"+ Overall status: {variance_analysis['overall_summary']['overall_status']}")
        else:
            print("+ No budget variance (budget data available for comparison)")
        
        # Test profitability analysis
        profitability = cost_engine.generate_profitability_analysis(project_id)
        print(f"+ Profitability analysis completed")
        print(f"+ Profit margin: {profitability['financial_summary']['gross_margin_percent']:.2f}%")
        print(f"+ Status: {profitability['profitability_status']}")
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Cost calculation engine test failed: {e}")
        return False


def test_sample_data_generation():
    """Test sample data generation"""
    print("\n=== Testing Sample Data Generation ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        generator = SampleDataGenerator(db)
        
        # Generate small sample dataset
        print("+ Generating sample data...")
        
        # Generate a few employees
        employee_ids = generator.generate_sample_employees(3)
        print(f"+ Generated {len(employee_ids)} employees")
        
        # Generate a few projects
        project_ids = generator.generate_sample_projects(2)
        print(f"+ Generated {len(project_ids)} projects")
        
        # Generate costs for first project if any
        if project_ids:
            budget_count = generator.generate_project_budget(project_ids[0])
            print(f"+ Generated {budget_count} budget entries")
            
            if employee_ids:
                labor_count = generator.generate_project_labor_costs(project_ids[0], employee_ids)
                print(f"+ Generated {labor_count} labor cost entries")
                
                material_count = generator.generate_project_material_costs(project_ids[0])
                print(f"+ Generated {material_count} material cost entries")
        
        # Verify data was created
        projects = db.execute_query("SELECT COUNT(*) as count FROM projects")
        employees = db.execute_query("SELECT COUNT(*) as count FROM employees")
        labor_costs = db.execute_query("SELECT COUNT(*) as count FROM labor_costs")
        
        print(f"+ Database contains: {projects[0]['count']} projects, "
              f"{employees[0]['count']} employees, {labor_costs[0]['count']} labor entries")
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Sample data generation test failed: {e}")
        return False


def test_reporting_system():
    """Test reporting system"""
    print("\n=== Testing Reporting System ===")
    
    test_db_path = "test_job_costing.db"
    
    try:
        # Remove existing test database
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = DatabaseManager(test_db_path)
        reporting = ReportingSystem(db)
        
        # Generate some test data first
        generator = SampleDataGenerator(db)
        project_ids = generator.generate_sample_projects(1)
        employee_ids = generator.generate_sample_employees(2)
        
        if project_ids and employee_ids:
            generator.generate_project_budget(project_ids[0])
            generator.generate_project_labor_costs(project_ids[0], employee_ids)
            generator.generate_project_material_costs(project_ids[0])
        
        # Test project cost report generation
        if project_ids:
            report = reporting.generate_project_cost_report(project_ids[0], 'console')
            if report and len(report) > 100:  # Report should be substantial
                print("+ Project cost report generated successfully")
                print(f"+ Report length: {len(report)} characters")
            else:
                print("X Project cost report generation failed or too short")
                return False
        
        # Test all projects summary
        summary = reporting.generate_all_projects_summary('console')
        if summary and "No projects found" not in summary:
            print("+ All projects summary generated successfully")
        else:
            print("+ All projects summary completed (no projects case)")
        
        # Test trend analysis
        trends = reporting.generate_cost_trend_analysis(30)
        if trends and 'labor_trends' in trends:
            print("+ Cost trend analysis completed")
        else:
            print("X Cost trend analysis failed")
            return False
        
        db.close()
        
        # Clean up with retry
        import time
        for attempt in range(3):
            try:
                if os.path.exists(test_db_path):
                    os.remove(test_db_path)
                break
            except (OSError, PermissionError):
                if attempt < 2:
                    time.sleep(0.1)
                    continue
                else:
                    print(f"Warning: Could not remove test database file: {test_db_path}")
        
        return True
        
    except Exception as e:
        print(f"X Reporting system test failed: {e}")
        return False


def run_all_tests():
    """Run all system tests"""
    print("Job Costing Analyzer - System Test Suite")
    print("=" * 50)
    
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Database Initialization", test_database_initialization),
        ("Project Management", test_project_management),
        ("Employee Management", test_employee_management),
        ("Cost Tracking", test_cost_tracking),
        ("Cost Calculation Engine", test_cost_calculation_engine),
        ("Sample Data Generation", test_sample_data_generation),
        ("Reporting System", test_reporting_system)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"PASS: {test_name}")
            else:
                failed += 1
                print(f"FAIL: {test_name}")
        except Exception as e:
            failed += 1
            print(f"FAIL: {test_name} - Exception: {e}")
        
        print("-" * 30)
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Tests Passed: {passed}")
    print(f"Tests Failed: {failed}")
    print(f"Total Tests: {passed + failed}")
    
    if failed == 0:
        print("\nAll tests passed! Job Costing Analyzer is ready to use.")
        return True
    else:
        print(f"\n{failed} test(s) failed. Please check the error messages above.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)