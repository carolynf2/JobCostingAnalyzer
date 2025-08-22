"""
Job Costing Analyzer - Cost Calculation Engine
Comprehensive cost calculation and analysis engine for job costing
"""

from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Optional, Tuple
from decimal import Decimal, ROUND_HALF_UP
import statistics
from database import (
    DatabaseManager, ProjectManager, LaborCostManager, 
    MaterialCostManager, BudgetManager, CostCenterManager
)


class CostCalculationEngine:
    """Main engine for cost calculations and analysis"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.project_manager = ProjectManager(db)
        self.labor_manager = LaborCostManager(db)
        self.material_manager = MaterialCostManager(db)
        self.budget_manager = BudgetManager(db)
        self.cost_center_manager = CostCenterManager(db)
    
    def calculate_project_costs(self, project_id: int) -> Dict[str, Any]:
        """
        Calculate comprehensive costs for a project
        
        Args:
            project_id: ID of the project
            
        Returns:
            Dictionary containing detailed cost breakdown
        """
        project = self.project_manager.get_project_by_id(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        # Get all cost components
        labor_costs = self._calculate_labor_costs(project_id)
        material_costs = self._calculate_material_costs(project_id)
        equipment_costs = self._calculate_equipment_costs(project_id)
        overhead_costs = self._calculate_overhead_costs(project_id)
        subcontractor_costs = self._calculate_subcontractor_costs(project_id)
        
        # Calculate totals
        total_direct_costs = (
            labor_costs['total'] + 
            material_costs['total'] + 
            equipment_costs['total'] + 
            subcontractor_costs['total']
        )
        
        total_project_cost = total_direct_costs + overhead_costs['total']
        
        # Calculate profitability
        contract_value = float(project.get('contract_value', 0))
        estimated_profit = contract_value - total_project_cost
        profit_margin = (estimated_profit / contract_value * 100) if contract_value > 0 else 0
        
        return {
            'project_id': project_id,
            'project_name': project['project_name'],
            'project_code': project['project_code'],
            'contract_value': contract_value,
            'cost_breakdown': {
                'labor': labor_costs,
                'materials': material_costs,
                'equipment': equipment_costs,
                'overhead': overhead_costs,
                'subcontractors': subcontractor_costs
            },
            'cost_summary': {
                'total_direct_costs': total_direct_costs,
                'total_overhead_costs': overhead_costs['total'],
                'total_project_cost': total_project_cost,
                'estimated_profit': estimated_profit,
                'profit_margin_percent': round(profit_margin, 2)
            },
            'calculated_date': datetime.now().isoformat()
        }
    
    def _calculate_labor_costs(self, project_id: int) -> Dict[str, Any]:
        """Calculate detailed labor costs for a project"""
        query = """
        SELECT 
            SUM(total_labor_cost) as total_cost,
            SUM(hours_worked) as total_hours,
            SUM(overtime_hours) as total_overtime_hours,
            AVG(hourly_rate) as avg_hourly_rate,
            COUNT(*) as total_entries,
            COUNT(DISTINCT employee_id) as unique_employees
        FROM labor_costs
        WHERE project_id = ?
        """
        
        result = self.db.execute_query(query, (project_id,))
        summary = result[0] if result else {}
        
        # Handle None values
        for key in ['total_cost', 'total_hours', 'total_overtime_hours', 'avg_hourly_rate', 'unique_employees', 'total_entries']:
            if summary.get(key) is None:
                summary[key] = 0
        
        # Get labor by employee
        employee_query = """
        SELECT 
            e.first_name || ' ' || e.last_name as employee_name,
            e.job_title,
            SUM(lc.total_labor_cost) as employee_total_cost,
            SUM(lc.hours_worked) as employee_total_hours
        FROM labor_costs lc
        JOIN employees e ON lc.employee_id = e.employee_id
        WHERE lc.project_id = ?
        GROUP BY lc.employee_id, e.first_name, e.last_name, e.job_title
        ORDER BY employee_total_cost DESC
        """
        
        employee_breakdown = self.db.execute_query(employee_query, (project_id,))
        
        return {
            'total': float(summary.get('total_cost', 0)),
            'total_hours': float(summary.get('total_hours', 0)),
            'total_overtime_hours': float(summary.get('total_overtime_hours', 0)),
            'average_hourly_rate': round(float(summary.get('avg_hourly_rate', 0)), 2),
            'unique_employees': int(summary.get('unique_employees', 0)),
            'total_entries': int(summary.get('total_entries', 0)),
            'employee_breakdown': employee_breakdown
        }
    
    def _calculate_material_costs(self, project_id: int) -> Dict[str, Any]:
        """Calculate detailed material costs for a project"""
        query = """
        SELECT 
            SUM(total_material_cost) as total_cost,
            COUNT(*) as total_entries,
            COUNT(DISTINCT supplier) as unique_suppliers,
            COUNT(DISTINCT category) as unique_categories
        FROM material_costs
        WHERE project_id = ?
        """
        
        result = self.db.execute_query(query, (project_id,))
        summary = result[0] if result else {}
        
        # Handle None values
        for key in ['total_cost', 'unique_suppliers', 'unique_categories', 'total_entries']:
            if summary.get(key) is None:
                summary[key] = 0
        
        # Get materials by category
        category_query = """
        SELECT 
            COALESCE(category, 'Uncategorized') as category,
            SUM(total_material_cost) as category_total_cost,
            COUNT(*) as category_entries
        FROM material_costs
        WHERE project_id = ?
        GROUP BY category
        ORDER BY category_total_cost DESC
        """
        
        category_breakdown = self.db.execute_query(category_query, (project_id,))
        
        return {
            'total': float(summary.get('total_cost', 0)),
            'unique_suppliers': int(summary.get('unique_suppliers', 0)),
            'unique_categories': int(summary.get('unique_categories', 0)),
            'total_entries': int(summary.get('total_entries', 0)),
            'category_breakdown': category_breakdown
        }
    
    def _calculate_equipment_costs(self, project_id: int) -> Dict[str, Any]:
        """Calculate equipment costs for a project"""
        query = """
        SELECT 
            SUM(total_equipment_cost) as total_cost,
            COUNT(*) as total_entries,
            COUNT(DISTINCT equipment_type) as unique_types
        FROM equipment_costs
        WHERE project_id = ?
        """
        
        result = self.db.execute_query(query, (project_id,))
        summary = result[0] if result else {}
        
        # Handle None values
        for key in ['total_cost', 'unique_types', 'total_entries']:
            if summary.get(key) is None:
                summary[key] = 0
        
        return {
            'total': float(summary.get('total_cost', 0)),
            'unique_types': int(summary.get('unique_types', 0)),
            'total_entries': int(summary.get('total_entries', 0))
        }
    
    def _calculate_overhead_costs(self, project_id: int) -> Dict[str, Any]:
        """Calculate overhead costs for a project"""
        # Direct overhead costs
        direct_query = """
        SELECT 
            SUM(total_overhead_cost) as total_direct_overhead,
            COUNT(*) as total_entries
        FROM overhead_costs
        WHERE project_id = ?
        """
        
        direct_result = self.db.execute_query(direct_query, (project_id,))
        if direct_result and direct_result[0].get('total_direct_overhead') is not None:
            direct_overhead = float(direct_result[0]['total_direct_overhead'])
        else:
            direct_overhead = 0
        
        # Calculate allocated overhead based on cost centers
        allocated_overhead = self._calculate_allocated_overhead(project_id)
        
        total_overhead = direct_overhead + allocated_overhead
        
        return {
            'total': total_overhead,
            'direct_overhead': direct_overhead,
            'allocated_overhead': allocated_overhead,
            'total_entries': int(direct_result[0].get('total_entries', 0)) if direct_result else 0
        }
    
    def _calculate_allocated_overhead(self, project_id: int) -> float:
        """Calculate allocated overhead based on cost center rates and direct costs"""
        # Get labor costs by cost center
        query = """
        SELECT 
            cc.cost_center_code,
            cc.overhead_rate,
            SUM(lc.total_labor_cost) as labor_cost
        FROM labor_costs lc
        JOIN cost_centers cc ON lc.cost_center_id = cc.cost_center_id
        WHERE lc.project_id = ?
        GROUP BY cc.cost_center_code, cc.overhead_rate
        """
        
        cost_center_costs = self.db.execute_query(query, (project_id,))
        
        allocated_overhead = 0
        for row in cost_center_costs:
            overhead_rate = float(row.get('overhead_rate', 0)) / 100  # Convert percentage
            labor_cost = float(row.get('labor_cost', 0))
            allocated_overhead += labor_cost * overhead_rate
        
        return allocated_overhead
    
    def _calculate_subcontractor_costs(self, project_id: int) -> Dict[str, Any]:
        """Calculate subcontractor costs for a project"""
        query = """
        SELECT 
            SUM(contract_amount) as total_cost,
            SUM(amount_paid) as total_paid,
            COUNT(*) as total_entries,
            COUNT(DISTINCT subcontractor_name) as unique_subcontractors
        FROM subcontractor_costs
        WHERE project_id = ?
        """
        
        result = self.db.execute_query(query, (project_id,))
        summary = result[0] if result else {}
        
        # Handle None values
        for key in ['total_cost', 'total_paid', 'unique_subcontractors', 'total_entries']:
            if summary.get(key) is None:
                summary[key] = 0
        
        total_cost = float(summary.get('total_cost', 0))
        total_paid = float(summary.get('total_paid', 0))
        
        return {
            'total': total_cost,
            'total_paid': total_paid,
            'outstanding_amount': total_cost - total_paid,
            'unique_subcontractors': int(summary.get('unique_subcontractors', 0)),
            'total_entries': int(summary.get('total_entries', 0))
        }
    
    def analyze_cost_variance(self, project_id: int) -> Dict[str, Any]:
        """
        Analyze cost variance against budget
        
        Args:
            project_id: ID of the project
            
        Returns:
            Detailed variance analysis
        """
        project_costs = self.calculate_project_costs(project_id)
        budget_data = self.budget_manager.get_project_budget(project_id)
        
        if not budget_data:
            return {
                'error': 'No budget data found for project',
                'project_id': project_id
            }
        
        # Create budget lookup
        budget_lookup = {row['cost_category']: float(row['budgeted_amount']) for row in budget_data}
        
        # Map cost categories to actual costs
        actual_costs = {
            'Labor': project_costs['cost_breakdown']['labor']['total'],
            'Materials': project_costs['cost_breakdown']['materials']['total'],
            'Equipment': project_costs['cost_breakdown']['equipment']['total'],
            'Overhead': project_costs['cost_breakdown']['overhead']['total'],
            'Subcontractors': project_costs['cost_breakdown']['subcontractors']['total']
        }
        
        variance_analysis = {}
        total_budget = 0
        total_actual = 0
        
        for category in ['Labor', 'Materials', 'Equipment', 'Overhead', 'Subcontractors']:
            budgeted = budget_lookup.get(category, 0)
            actual = actual_costs.get(category, 0)
            variance = actual - budgeted
            variance_percent = (variance / budgeted * 100) if budgeted > 0 else 0
            
            variance_analysis[category] = {
                'budgeted': budgeted,
                'actual': actual,
                'variance': variance,
                'variance_percent': round(variance_percent, 2),
                'status': 'Over Budget' if variance > 0 else 'Under Budget' if variance < 0 else 'On Budget'
            }
            
            total_budget += budgeted
            total_actual += actual
        
        total_variance = total_actual - total_budget
        total_variance_percent = (total_variance / total_budget * 100) if total_budget > 0 else 0
        
        return {
            'project_id': project_id,
            'project_name': project_costs['project_name'],
            'category_analysis': variance_analysis,
            'overall_summary': {
                'total_budgeted': total_budget,
                'total_actual': total_actual,
                'total_variance': total_variance,
                'total_variance_percent': round(total_variance_percent, 2),
                'overall_status': 'Over Budget' if total_variance > 0 else 'Under Budget' if total_variance < 0 else 'On Budget'
            },
            'analysis_date': datetime.now().isoformat()
        }
    
    def calculate_cost_per_unit(self, project_id: int, units_produced: float) -> Dict[str, Any]:
        """
        Calculate cost per unit for the project
        
        Args:
            project_id: ID of the project
            units_produced: Number of units produced
            
        Returns:
            Cost per unit breakdown
        """
        if units_produced <= 0:
            raise ValueError("Units produced must be greater than zero")
        
        project_costs = self.calculate_project_costs(project_id)
        
        cost_per_unit = {
            'project_id': project_id,
            'units_produced': units_produced,
            'cost_per_unit_breakdown': {}
        }
        
        # Calculate cost per unit for each category
        for category, costs in project_costs['cost_breakdown'].items():
            total_cost = costs['total'] if isinstance(costs, dict) else costs
            cost_per_unit['cost_per_unit_breakdown'][category] = round(total_cost / units_produced, 4)
        
        # Calculate totals
        total_cost = project_costs['cost_summary']['total_project_cost']
        cost_per_unit['total_cost_per_unit'] = round(total_cost / units_produced, 4)
        
        return cost_per_unit
    
    def generate_profitability_analysis(self, project_id: int) -> Dict[str, Any]:
        """
        Generate comprehensive profitability analysis
        
        Args:
            project_id: ID of the project
            
        Returns:
            Detailed profitability analysis
        """
        project_costs = self.calculate_project_costs(project_id)
        project = self.project_manager.get_project_by_id(project_id)
        
        contract_value = float(project.get('contract_value', 0))
        total_cost = project_costs['cost_summary']['total_project_cost']
        profit = contract_value - total_cost
        
        # Calculate various profitability metrics
        gross_margin = (profit / contract_value * 100) if contract_value > 0 else 0
        markup_percent = (profit / total_cost * 100) if total_cost > 0 else 0
        
        # Break down profitability by cost category
        cost_breakdown_percent = {}
        for category, costs in project_costs['cost_breakdown'].items():
            total_cost_category = costs['total'] if isinstance(costs, dict) else costs
            cost_breakdown_percent[category] = {
                'amount': total_cost_category,
                'percent_of_contract': round((total_cost_category / contract_value * 100), 2) if contract_value > 0 else 0,
                'percent_of_total_cost': round((total_cost_category / total_cost * 100), 2) if total_cost > 0 else 0
            }
        
        return {
            'project_id': project_id,
            'project_name': project['project_name'],
            'financial_summary': {
                'contract_value': contract_value,
                'total_cost': total_cost,
                'gross_profit': profit,
                'gross_margin_percent': round(gross_margin, 2),
                'markup_percent': round(markup_percent, 2)
            },
            'cost_breakdown_analysis': cost_breakdown_percent,
            'profitability_status': self._get_profitability_status(gross_margin),
            'analysis_date': datetime.now().isoformat()
        }
    
    def _get_profitability_status(self, margin_percent: float) -> str:
        """Determine profitability status based on margin"""
        if margin_percent >= 20:
            return "Highly Profitable"
        elif margin_percent >= 10:
            return "Profitable"
        elif margin_percent >= 0:
            return "Marginally Profitable"
        else:
            return "Loss Making"
    
    def compare_project_costs(self, project_ids: List[int]) -> Dict[str, Any]:
        """
        Compare costs across multiple projects
        
        Args:
            project_ids: List of project IDs to compare
            
        Returns:
            Comparative cost analysis
        """
        comparisons = []
        
        for project_id in project_ids:
            try:
                project_costs = self.calculate_project_costs(project_id)
                profitability = self.generate_profitability_analysis(project_id)
                
                comparisons.append({
                    'project_id': project_id,
                    'project_name': project_costs['project_name'],
                    'contract_value': project_costs['contract_value'],
                    'total_cost': project_costs['cost_summary']['total_project_cost'],
                    'profit': project_costs['cost_summary']['estimated_profit'],
                    'margin_percent': project_costs['cost_summary']['profit_margin_percent'],
                    'cost_breakdown': project_costs['cost_breakdown']
                })
            except Exception as e:
                comparisons.append({
                    'project_id': project_id,
                    'error': str(e)
                })
        
        # Calculate averages and totals
        valid_projects = [p for p in comparisons if 'error' not in p]
        
        if valid_projects:
            total_contract_value = sum(p['contract_value'] for p in valid_projects)
            total_cost = sum(p['total_cost'] for p in valid_projects)
            total_profit = sum(p['profit'] for p in valid_projects)
            avg_margin = statistics.mean([p['margin_percent'] for p in valid_projects])
            
            summary = {
                'total_projects': len(valid_projects),
                'total_contract_value': total_contract_value,
                'total_cost': total_cost,
                'total_profit': total_profit,
                'average_margin_percent': round(avg_margin, 2),
                'overall_margin_percent': round((total_profit / total_contract_value * 100), 2) if total_contract_value > 0 else 0
            }
        else:
            summary = {'error': 'No valid projects for comparison'}
        
        return {
            'project_comparisons': comparisons,
            'summary': summary,
            'comparison_date': datetime.now().isoformat()
        }