"""
Job Costing Analyzer - Sample Data Generator
Generates realistic sample data for testing the job costing system
"""

import random
from datetime import datetime, date, timedelta
from typing import Dict, List, Any
from database import (
    DatabaseManager, ProjectManager, EmployeeManager, 
    LaborCostManager, MaterialCostManager, BudgetManager
)


class SampleDataGenerator:
    """Generates realistic sample data for job costing system"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.project_manager = ProjectManager(db)
        self.employee_manager = EmployeeManager(db)
        self.labor_manager = LaborCostManager(db)
        self.material_manager = MaterialCostManager(db)
        self.budget_manager = BudgetManager(db)
        
        # Sample data templates
        self.project_templates = [
            {
                'name': 'Office Building Construction',
                'type': 'Construction',
                'client_types': ['ABC Corporation', 'Smith & Associates', 'Downtown Properties'],
                'budget_range': (400000, 800000),
                'duration_months': (8, 18)
            },
            {
                'name': 'Software Development Project',
                'type': 'Software',
                'client_types': ['Tech Solutions Inc', 'Digital Innovations', 'StartupCo'],
                'budget_range': (100000, 400000),
                'duration_months': (3, 12)
            },
            {
                'name': 'Marketing Campaign',
                'type': 'Marketing',
                'client_types': ['Brand Masters', 'Global Marketing', 'Creative Agency'],
                'budget_range': (50000, 200000),
                'duration_months': (2, 8)
            },
            {
                'name': 'Manufacturing Setup',
                'type': 'Manufacturing',
                'client_types': ['Industrial Corp', 'Manufacturing Plus', 'Production Systems'],
                'budget_range': (300000, 1000000),
                'duration_months': (6, 24)
            }
        ]
        
        self.employee_templates = [
            {'title': 'Project Manager', 'dept': 'Management', 'rate_range': (65, 85)},
            {'title': 'Senior Developer', 'dept': 'Engineering', 'rate_range': (55, 75)},
            {'title': 'Junior Developer', 'dept': 'Engineering', 'rate_range': (35, 50)},
            {'title': 'Construction Worker', 'dept': 'Labor', 'rate_range': (25, 45)},
            {'title': 'Supervisor', 'dept': 'Management', 'rate_range': (45, 65)},
            {'title': 'Designer', 'dept': 'Creative', 'rate_range': (40, 60)},
            {'title': 'Quality Analyst', 'dept': 'Quality', 'rate_range': (35, 55)},
            {'title': 'Account Manager', 'dept': 'Sales', 'rate_range': (50, 70)}
        ]
        
        self.first_names = [
            'John', 'Jane', 'Mike', 'Sarah', 'David', 'Lisa', 'Chris', 'Amy',
            'Robert', 'Jennifer', 'Michael', 'Jessica', 'William', 'Ashley',
            'James', 'Emily', 'Daniel', 'Rachel', 'Matthew', 'Lauren'
        ]
        
        self.last_names = [
            'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia',
            'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez',
            'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore',
            'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson', 'White'
        ]
        
        self.material_categories = [
            {'name': 'Raw Materials', 'items': [
                'Steel Beams', 'Concrete', 'Lumber', 'Aluminum Sheets', 'Plastic Components'
            ]},
            {'name': 'Tools', 'items': [
                'Power Drill', 'Circular Saw', 'Hammer', 'Measuring Tape', 'Safety Equipment'
            ]},
            {'name': 'Software', 'items': [
                'Development License', 'Design Software', 'Project Management Tool', 'Database License'
            ]},
            {'name': 'Office Supplies', 'items': [
                'Paper', 'Pens', 'Folders', 'Computer Equipment', 'Furniture'
            ]}
        ]
    
    def generate_complete_dataset(self) -> Dict[str, int]:
        """Generate a complete sample dataset"""
        stats = {
            'projects_created': 0,
            'employees_created': 0,
            'labor_entries_created': 0,
            'material_entries_created': 0,
            'budget_entries_created': 0
        }
        
        # Generate employees first
        employee_ids = self.generate_sample_employees(15)
        stats['employees_created'] = len(employee_ids)
        
        # Generate projects
        project_ids = self.generate_sample_projects(8)
        stats['projects_created'] = len(project_ids)
        
        # Generate costs for each project
        for project_id in project_ids:
            # Generate budgets
            budget_count = self.generate_project_budget(project_id)
            stats['budget_entries_created'] += budget_count
            
            # Generate labor costs
            labor_count = self.generate_project_labor_costs(project_id, employee_ids)
            stats['labor_entries_created'] += labor_count
            
            # Generate material costs
            material_count = self.generate_project_material_costs(project_id)
            stats['material_entries_created'] += material_count
        
        return stats
    
    def generate_sample_employees(self, count: int = 15) -> List[int]:
        """Generate sample employees"""
        employee_ids = []
        
        for i in range(count):
            template = random.choice(self.employee_templates)
            
            employee_data = {
                'employee_code': f'EMP{i+1:03d}',
                'first_name': random.choice(self.first_names),
                'last_name': random.choice(self.last_names),
                'job_title': template['title'],
                'department': template['dept'],
                'standard_hourly_rate': random.uniform(*template['rate_range']),
                'overtime_multiplier': random.choice([1.5, 1.75, 2.0]),
                'hire_date': self._random_date_in_past(365).isoformat()
            }
            
            try:
                employee_id = self.employee_manager.create_employee(employee_data)
                employee_ids.append(employee_id)
            except Exception as e:
                print(f"Error creating employee {employee_data['employee_code']}: {e}")
        
        return employee_ids
    
    def generate_sample_projects(self, count: int = 8) -> List[int]:
        """Generate sample projects"""
        project_ids = []
        
        for i in range(count):
            template = random.choice(self.project_templates)
            
            start_date = self._random_date_in_past(180)
            duration_months = random.randint(*template['duration_months'])
            
            budget = random.uniform(*template['budget_range'])
            contract_value = budget * random.uniform(1.15, 1.35)  # 15-35% markup
            
            project_data = {
                'project_name': f"{template['name']} - Phase {i+1}",
                'project_code': f'PROJ{i+1:03d}',
                'client_name': random.choice(template['client_types']),
                'project_manager': f"{random.choice(self.first_names)} {random.choice(self.last_names)}",
                'project_type': template['type'],
                'start_date': start_date.isoformat(),
                'estimated_end_date': (start_date + timedelta(days=duration_months*30)).isoformat(),
                'project_status': random.choice(['Active', 'Active', 'Active', 'Completed', 'On Hold']),
                'budget_amount': budget,
                'contract_value': contract_value,
                'billing_method': random.choice(['Fixed', 'Time & Materials', 'Cost Plus']),
                'description': f"Sample {template['type'].lower()} project for testing and demonstration purposes."
            }
            
            try:
                project_id = self.project_manager.create_project(project_data)
                project_ids.append(project_id)
            except Exception as e:
                print(f"Error creating project {project_data['project_code']}: {e}")
        
        return project_ids
    
    def generate_project_budget(self, project_id: int) -> int:
        """Generate budget entries for a project"""
        project = self.project_manager.get_project_by_id(project_id)
        if not project:
            return 0
        
        total_budget = float(project.get('budget_amount', 0))
        if total_budget <= 0:
            return 0
        
        # Budget allocation percentages
        budget_categories = {
            'Labor': random.uniform(0.35, 0.50),      # 35-50%
            'Materials': random.uniform(0.20, 0.35),  # 20-35%
            'Equipment': random.uniform(0.05, 0.15),  # 5-15%
            'Overhead': random.uniform(0.10, 0.20),   # 10-20%
            'Subcontractors': random.uniform(0.05, 0.15)  # 5-15%
        }
        
        # Normalize percentages to sum to 1.0
        total_percent = sum(budget_categories.values())
        budget_categories = {k: v/total_percent for k, v in budget_categories.items()}
        
        count = 0
        for category, percentage in budget_categories.items():
            budget_amount = total_budget * percentage
            try:
                self.budget_manager.set_project_budget(project_id, category, budget_amount)
                count += 1
            except Exception as e:
                print(f"Error setting budget for {category}: {e}")
        
        return count
    
    def generate_project_labor_costs(self, project_id: int, employee_ids: List[int]) -> int:
        """Generate labor cost entries for a project"""
        if not employee_ids:
            return 0
        
        project = self.project_manager.get_project_by_id(project_id)
        if not project:
            return 0
        
        start_date = datetime.strptime(project['start_date'], '%Y-%m-%d').date()
        
        # Generate labor entries over time
        current_date = start_date
        end_date = min(date.today(), start_date + timedelta(days=180))
        
        count = 0
        
        # Select subset of employees for this project
        project_employees = random.sample(employee_ids, min(len(employee_ids), random.randint(3, 8)))
        
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() < 5:  # Monday = 0, Friday = 4
                
                # Each employee has a chance to work each day
                for employee_id in project_employees:
                    if random.random() < 0.7:  # 70% chance employee works this day
                        
                        employee = self.employee_manager.get_employee_by_id(employee_id)
                        if not employee:
                            continue
                        
                        # Generate work hours
                        hours_worked = random.uniform(6, 10)  # 6-10 hours per day
                        overtime_hours = max(0, hours_worked - 8)  # Overtime after 8 hours
                        regular_hours = hours_worked - overtime_hours
                        
                        base_rate = float(employee['standard_hourly_rate'])
                        # Add some variability to rates
                        hourly_rate = base_rate * random.uniform(0.95, 1.15)
                        overtime_rate = hourly_rate * float(employee['overtime_multiplier'])
                        
                        labor_data = {
                            'project_id': project_id,
                            'employee_id': employee_id,
                            'work_date': current_date.isoformat(),
                            'hours_worked': regular_hours,
                            'hourly_rate': hourly_rate,
                            'overtime_hours': overtime_hours,
                            'overtime_rate': overtime_rate,
                            'task_description': self._generate_task_description(project['project_type']),
                            'is_billable': random.choice([True, True, True, False])  # 75% billable
                        }
                        
                        try:
                            self.labor_manager.add_labor_cost(labor_data)
                            count += 1
                        except Exception as e:
                            print(f"Error adding labor cost: {e}")
            
            current_date += timedelta(days=1)
        
        return count
    
    def generate_project_material_costs(self, project_id: int) -> int:
        """Generate material cost entries for a project"""
        project = self.project_manager.get_project_by_id(project_id)
        if not project:
            return 0
        
        start_date = datetime.strptime(project['start_date'], '%Y-%m-%d').date()
        
        count = 0
        num_materials = random.randint(10, 25)  # 10-25 material purchases per project
        
        for _ in range(num_materials):
            category = random.choice(self.material_categories)
            material_name = random.choice(category['items'])
            
            # Random purchase date during project
            days_offset = random.randint(0, min(120, (date.today() - start_date).days))
            purchase_date = start_date + timedelta(days=days_offset)
            
            # Generate cost data
            quantity = random.uniform(1, 50)
            unit_cost = random.uniform(10, 500)
            
            material_data = {
                'project_id': project_id,
                'material_code': f'MAT{random.randint(1000, 9999)}',
                'material_name': material_name,
                'supplier': self._generate_supplier_name(),
                'purchase_date': purchase_date.isoformat(),
                'quantity': quantity,
                'unit_of_measure': random.choice(['each', 'lb', 'ft', 'sq ft', 'gallon', 'box']),
                'unit_cost': unit_cost,
                'invoice_number': f'INV{random.randint(10000, 99999)}',
                'is_billable': random.choice([True, True, False]),  # 67% billable
                'category': category['name']
            }
            
            try:
                self.material_manager.add_material_cost(material_data)
                count += 1
            except Exception as e:
                print(f"Error adding material cost: {e}")
        
        return count
    
    def _random_date_in_past(self, max_days: int) -> date:
        """Generate a random date in the past"""
        days_back = random.randint(1, max_days)
        return date.today() - timedelta(days=days_back)
    
    def _generate_task_description(self, project_type: str) -> str:
        """Generate realistic task descriptions based on project type"""
        descriptions = {
            'Construction': [
                'Foundation work', 'Framing installation', 'Electrical wiring',
                'Plumbing installation', 'Drywall hanging', 'Painting',
                'Flooring installation', 'Site cleanup', 'Safety inspection'
            ],
            'Software': [
                'Requirements analysis', 'Database design', 'API development',
                'Frontend coding', 'Testing and debugging', 'Code review',
                'Documentation', 'Deployment setup', 'User training'
            ],
            'Marketing': [
                'Campaign strategy', 'Content creation', 'Social media management',
                'Ad design', 'Market research', 'Analytics review',
                'Client meetings', 'Campaign optimization', 'Reporting'
            ],
            'Manufacturing': [
                'Equipment setup', 'Process optimization', 'Quality control',
                'Production planning', 'Inventory management', 'Maintenance',
                'Training programs', 'Safety protocols', 'Documentation'
            ]
        }
        
        project_descriptions = descriptions.get(project_type, [
            'General project work', 'Planning and coordination', 'Implementation tasks',
            'Quality assurance', 'Client communication', 'Documentation'
        ])
        
        return random.choice(project_descriptions)
    
    def _generate_supplier_name(self) -> str:
        """Generate realistic supplier names"""
        suppliers = [
            'ABC Supply Co', 'Global Materials Inc', 'Industrial Solutions',
            'ProBuild Supply', 'Quality Materials LLC', 'Metro Supply Chain',
            'Superior Products Inc', 'Reliable Suppliers', 'Express Materials',
            'Premier Supply Co', 'Unity Industrial', 'Advanced Materials'
        ]
        return random.choice(suppliers)