"""
Job Costing Analyzer - Database Management
SQLite database operations and ORM-style classes for job costing system
"""

import sqlite3
import os
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Tuple
from decimal import Decimal


class DatabaseManager:
    """Main database connection and query manager"""
    
    def __init__(self, db_path: str = "job_costing.db"):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self.connect()
        self.initialize_database()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = sqlite3.connect(self.db_path, timeout=30.0)
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            print(f"Database connected: {self.db_path}")
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            raise
    
    def initialize_database(self):
        """Initialize database with schema if it doesn't exist"""
        try:
            schema_path = os.path.join(os.path.dirname(__file__), "database_schema.sql")
            
            if os.path.exists(schema_path):
                with open(schema_path, 'r') as f:
                    schema_sql = f.read()
                
                # Split and execute each statement
                statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
                for statement in statements:
                    self.connection.execute(statement)
                
                self.connection.commit()
                print("Database schema initialized successfully")
            else:
                print("Warning: database_schema.sql not found")
                
        except sqlite3.Error as e:
            print(f"Schema initialization error: {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """
        Execute SELECT query and return results
        
        Args:
            query: SQL query string
            params: Query parameters tuple
            
        Returns:
            List of dictionaries representing rows
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Query execution error: {e}")
            print(f"Query: {query}")
            raise
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Execute INSERT, UPDATE, or DELETE query
        
        Args:
            query: SQL query string
            params: Query parameters tuple
            
        Returns:
            Number of affected rows
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            self.last_cursor = cursor  # Store cursor for lastrowid access
            return cursor.rowcount
        except sqlite3.Error as e:
            print(f"Update execution error: {e}")
            print(f"Query: {query}")
            raise
    
    def get_last_insert_id(self) -> int:
        """Get the last inserted row ID"""
        if hasattr(self, 'last_cursor') and self.last_cursor:
            return self.last_cursor.lastrowid
        else:
            return self.connection.lastrowid
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            print("Database connection closed")


class ProjectManager:
    """Manager class for project operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def create_project(self, project_data: Dict[str, Any]) -> int:
        """
        Create a new project
        
        Args:
            project_data: Dictionary containing project information
            
        Returns:
            New project ID
        """
        query = """
        INSERT INTO projects (
            project_name, project_code, client_name, project_manager,
            start_date, end_date, estimated_end_date, project_status,
            project_type, budget_amount, contract_value, billing_method,
            description
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            project_data.get('project_name'),
            project_data.get('project_code'),
            project_data.get('client_name'),
            project_data.get('project_manager'),
            project_data.get('start_date'),
            project_data.get('end_date'),
            project_data.get('estimated_end_date'),
            project_data.get('project_status', 'Active'),
            project_data.get('project_type'),
            project_data.get('budget_amount', 0),
            project_data.get('contract_value', 0),
            project_data.get('billing_method', 'Fixed'),
            project_data.get('description')
        )
        
        self.db.execute_update(query, params)
        return self.db.get_last_insert_id()
    
    def get_all_projects(self) -> List[Dict]:
        """Get all projects"""
        query = """
        SELECT * FROM projects 
        ORDER BY created_date DESC
        """
        return self.db.execute_query(query)
    
    def get_project_by_id(self, project_id: int) -> Optional[Dict]:
        """Get project by ID"""
        query = "SELECT * FROM projects WHERE project_id = ?"
        results = self.db.execute_query(query, (project_id,))
        return results[0] if results else None
    
    def get_project_by_code(self, project_code: str) -> Optional[Dict]:
        """Get project by code"""
        query = "SELECT * FROM projects WHERE project_code = ?"
        results = self.db.execute_query(query, (project_code,))
        return results[0] if results else None
    
    def update_project(self, project_id: int, updates: Dict[str, Any]) -> bool:
        """Update project information"""
        if not updates:
            return False
        
        set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
        query = f"""
        UPDATE projects 
        SET {set_clause}, updated_date = CURRENT_TIMESTAMP
        WHERE project_id = ?
        """
        
        params = list(updates.values()) + [project_id]
        rows_affected = self.db.execute_update(query, params)
        return rows_affected > 0
    
    def get_project_cost_summary(self, project_id: int) -> Optional[Dict]:
        """Get comprehensive cost summary for a project"""
        query = """
        SELECT * FROM project_cost_summary 
        WHERE project_id = ?
        """
        results = self.db.execute_query(query, (project_id,))
        return results[0] if results else None
    
    def get_all_projects_summary(self) -> List[Dict]:
        """Get cost summary for all projects"""
        query = """
        SELECT * FROM project_cost_summary 
        ORDER BY total_project_cost DESC
        """
        return self.db.execute_query(query)


class EmployeeManager:
    """Manager class for employee operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def create_employee(self, employee_data: Dict[str, Any]) -> int:
        """Create a new employee"""
        query = """
        INSERT INTO employees (
            employee_code, first_name, last_name, job_title,
            department, standard_hourly_rate, overtime_multiplier,
            hire_date, is_active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            employee_data.get('employee_code'),
            employee_data.get('first_name'),
            employee_data.get('last_name'),
            employee_data.get('job_title'),
            employee_data.get('department'),
            employee_data.get('standard_hourly_rate'),
            employee_data.get('overtime_multiplier', 1.5),
            employee_data.get('hire_date'),
            employee_data.get('is_active', True)
        )
        
        self.db.execute_update(query, params)
        return self.db.get_last_insert_id()
    
    def get_all_employees(self, active_only: bool = True) -> List[Dict]:
        """Get all employees"""
        if active_only:
            query = "SELECT * FROM employees WHERE is_active = 1 ORDER BY last_name, first_name"
        else:
            query = "SELECT * FROM employees ORDER BY last_name, first_name"
        return self.db.execute_query(query)
    
    def get_employee_by_id(self, employee_id: int) -> Optional[Dict]:
        """Get employee by ID"""
        query = "SELECT * FROM employees WHERE employee_id = ?"
        results = self.db.execute_query(query, (employee_id,))
        return results[0] if results else None


class LaborCostManager:
    """Manager class for labor cost operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def add_labor_cost(self, labor_data: Dict[str, Any]) -> int:
        """Add labor cost entry"""
        # Calculate total labor cost
        hours_worked = float(labor_data.get('hours_worked', 0))
        hourly_rate = float(labor_data.get('hourly_rate', 0))
        overtime_hours = float(labor_data.get('overtime_hours', 0))
        overtime_rate = float(labor_data.get('overtime_rate', 0))
        
        regular_cost = hours_worked * hourly_rate
        overtime_cost = overtime_hours * overtime_rate
        total_cost = regular_cost + overtime_cost
        
        query = """
        INSERT INTO labor_costs (
            project_id, employee_id, cost_center_id, work_date,
            hours_worked, hourly_rate, overtime_hours, overtime_rate,
            total_labor_cost, task_description, is_billable
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            labor_data.get('project_id'),
            labor_data.get('employee_id'),
            labor_data.get('cost_center_id'),
            labor_data.get('work_date'),
            hours_worked,
            hourly_rate,
            overtime_hours,
            overtime_rate,
            total_cost,
            labor_data.get('task_description'),
            labor_data.get('is_billable', True)
        )
        
        self.db.execute_update(query, params)
        return self.db.get_last_insert_id()
    
    def get_labor_costs_by_project(self, project_id: int) -> List[Dict]:
        """Get all labor costs for a project"""
        query = """
        SELECT lc.*, e.first_name, e.last_name, e.job_title,
               cc.cost_center_name
        FROM labor_costs lc
        JOIN employees e ON lc.employee_id = e.employee_id
        LEFT JOIN cost_centers cc ON lc.cost_center_id = cc.cost_center_id
        WHERE lc.project_id = ?
        ORDER BY lc.work_date DESC
        """
        return self.db.execute_query(query, (project_id,))
    
    def get_labor_summary_by_project(self, project_id: int) -> Dict:
        """Get labor cost summary for a project"""
        query = """
        SELECT 
            COUNT(*) as total_entries,
            SUM(hours_worked) as total_hours,
            SUM(overtime_hours) as total_overtime_hours,
            SUM(total_labor_cost) as total_labor_cost,
            AVG(hourly_rate) as avg_hourly_rate
        FROM labor_costs
        WHERE project_id = ?
        """
        results = self.db.execute_query(query, (project_id,))
        return results[0] if results else {}


class MaterialCostManager:
    """Manager class for material cost operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def add_material_cost(self, material_data: Dict[str, Any]) -> int:
        """Add material cost entry"""
        quantity = float(material_data.get('quantity', 0))
        unit_cost = float(material_data.get('unit_cost', 0))
        total_cost = quantity * unit_cost
        
        query = """
        INSERT INTO material_costs (
            project_id, cost_center_id, material_code, material_name,
            supplier, purchase_date, quantity, unit_of_measure,
            unit_cost, total_material_cost, invoice_number,
            is_billable, category
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            material_data.get('project_id'),
            material_data.get('cost_center_id'),
            material_data.get('material_code'),
            material_data.get('material_name'),
            material_data.get('supplier'),
            material_data.get('purchase_date'),
            quantity,
            material_data.get('unit_of_measure', 'each'),
            unit_cost,
            total_cost,
            material_data.get('invoice_number'),
            material_data.get('is_billable', True),
            material_data.get('category')
        )
        
        self.db.execute_update(query, params)
        return self.db.get_last_insert_id()
    
    def get_material_costs_by_project(self, project_id: int) -> List[Dict]:
        """Get all material costs for a project"""
        query = """
        SELECT mc.*, cc.cost_center_name
        FROM material_costs mc
        LEFT JOIN cost_centers cc ON mc.cost_center_id = cc.cost_center_id
        WHERE mc.project_id = ?
        ORDER BY mc.purchase_date DESC
        """
        return self.db.execute_query(query, (project_id,))
    
    def get_material_summary_by_project(self, project_id: int) -> Dict:
        """Get material cost summary for a project"""
        query = """
        SELECT 
            COUNT(*) as total_entries,
            SUM(quantity) as total_quantity,
            SUM(total_material_cost) as total_material_cost,
            COUNT(DISTINCT supplier) as unique_suppliers
        FROM material_costs
        WHERE project_id = ?
        """
        results = self.db.execute_query(query, (project_id,))
        return results[0] if results else {}


class CostCenterManager:
    """Manager class for cost center operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def get_all_cost_centers(self) -> List[Dict]:
        """Get all cost centers"""
        query = "SELECT * FROM cost_centers ORDER BY cost_center_code"
        return self.db.execute_query(query)
    
    def create_cost_center(self, cost_center_data: Dict[str, Any]) -> int:
        """Create a new cost center"""
        query = """
        INSERT INTO cost_centers (
            cost_center_code, cost_center_name, description, overhead_rate
        ) VALUES (?, ?, ?, ?)
        """
        
        params = (
            cost_center_data.get('cost_center_code'),
            cost_center_data.get('cost_center_name'),
            cost_center_data.get('description'),
            cost_center_data.get('overhead_rate', 0)
        )
        
        self.db.execute_update(query, params)
        return self.db.get_last_insert_id()


class BudgetManager:
    """Manager class for budget operations"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def set_project_budget(self, project_id: int, cost_category: str, budgeted_amount: float) -> bool:
        """Set or update budget for a project cost category"""
        query = """
        INSERT OR REPLACE INTO project_budgets (
            project_id, cost_category, budgeted_amount, updated_date
        ) VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """
        
        params = (project_id, cost_category, budgeted_amount)
        rows_affected = self.db.execute_update(query, params)
        return rows_affected > 0
    
    def get_project_budget(self, project_id: int) -> List[Dict]:
        """Get budget breakdown for a project"""
        query = """
        SELECT * FROM project_budgets 
        WHERE project_id = ?
        ORDER BY cost_category
        """
        return self.db.execute_query(query, (project_id,))
    
    def get_budget_variance_analysis(self, project_id: int = None) -> List[Dict]:
        """Get budget variance analysis"""
        if project_id:
            query = """
            SELECT * FROM budget_variance_analysis 
            WHERE project_id = ?
            ORDER BY cost_category
            """
            return self.db.execute_query(query, (project_id,))
        else:
            query = """
            SELECT * FROM budget_variance_analysis 
            ORDER BY project_id, cost_category
            """
            return self.db.execute_query(query)