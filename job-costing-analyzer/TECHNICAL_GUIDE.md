# Technical Guide - Job Costing Analyzer

## 🏗️ System Architecture

### High-Level Overview
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Layer    │    │  Engine Layer   │    │Interface Layer  │
│                 │    │                 │    │                 │
│ • Database      │◄──►│ • Cost Engine   │◄──►│ • CLI Interface │
│ • ORM Managers  │    │ • Calculations  │    │ • Reports       │
│ • Schema        │    │ • Analysis      │    │ • Visualizations│
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Core Components

#### 1. Database Layer (`database.py`)
- **DatabaseManager**: SQLite connection and query management
- **ProjectManager**: Project CRUD operations and cost summaries
- **EmployeeManager**: Employee management and rate tracking
- **LaborCostManager**: Time tracking and labor cost calculations
- **MaterialCostManager**: Material purchase tracking
- **BudgetManager**: Budget setting and variance tracking

#### 2. Cost Engine (`cost_engine.py`)
- **CostCalculationEngine**: Primary cost calculation orchestration
- **Cost Analysis Methods**: Project cost breakdowns by category
- **Variance Analysis**: Budget vs actual comparisons
- **Profitability Analysis**: Margin and markup calculations
- **Comparative Analysis**: Multi-project cost comparisons

#### 3. Reporting System (`reporting_system.py`)
- **ReportingSystem**: Report generation in multiple formats
- **DataExporter**: CSV and bulk data export capabilities
- **Visualization**: Cost breakdown charts and trend analysis

#### 4. Sample Data Generator (`sample_data_generator.py`)
- **SampleDataGenerator**: Realistic test data creation
- **Business Patterns**: Industry-specific cost behaviors
- **Temporal Data**: Time-based cost entries and trends

## 🔧 Database Schema Details

### Core Tables

#### Projects Table
```sql
projects (
    project_id INTEGER PRIMARY KEY,
    project_name VARCHAR(255),
    project_code VARCHAR(50) UNIQUE,
    client_name VARCHAR(255),
    project_manager VARCHAR(100),
    start_date DATE,
    end_date DATE,
    project_status VARCHAR(20),
    project_type VARCHAR(50),
    budget_amount DECIMAL(15,2),
    contract_value DECIMAL(15,2),
    billing_method VARCHAR(20),
    description TEXT
);
```

#### Labor Costs Table
```sql
labor_costs (
    labor_id INTEGER PRIMARY KEY,
    project_id INTEGER,
    employee_id INTEGER,
    cost_center_id INTEGER,
    work_date DATE,
    hours_worked DECIMAL(5,2),
    hourly_rate DECIMAL(8,2),
    overtime_hours DECIMAL(5,2),
    overtime_rate DECIMAL(8,2),
    total_labor_cost DECIMAL(10,2),
    task_description TEXT,
    is_billable BOOLEAN
);
```

#### Material Costs Table
```sql
material_costs (
    material_id INTEGER PRIMARY KEY,
    project_id INTEGER,
    material_name VARCHAR(255),
    supplier VARCHAR(255),
    purchase_date DATE,
    quantity DECIMAL(10,3),
    unit_of_measure VARCHAR(20),
    unit_cost DECIMAL(10,4),
    total_material_cost DECIMAL(12,2),
    category VARCHAR(50),
    is_billable BOOLEAN
);
```

### Views and Aggregations

#### Project Cost Summary View
```sql
CREATE VIEW project_cost_summary AS
SELECT 
    p.project_id,
    p.project_name,
    COALESCE(labor_costs.total_labor, 0) as total_labor_cost,
    COALESCE(material_costs.total_materials, 0) as total_material_cost,
    COALESCE(equipment_costs.total_equipment, 0) as total_equipment_cost,
    COALESCE(overhead_costs.total_overhead, 0) as total_overhead_cost,
    COALESCE(subcontractor_costs.total_subcontractors, 0) as total_subcontractor_cost,
    -- Calculate total and profit margin
FROM projects p
LEFT JOIN (aggregated cost tables)
```

## 🤖 Cost Calculation Engine

### Cost Breakdown Calculation
```python
def calculate_project_costs(self, project_id: int) -> Dict[str, Any]:
    # Get all cost components
    labor_costs = self._calculate_labor_costs(project_id)
    material_costs = self._calculate_material_costs(project_id)
    equipment_costs = self._calculate_equipment_costs(project_id)
    overhead_costs = self._calculate_overhead_costs(project_id)
    subcontractor_costs = self._calculate_subcontractor_costs(project_id)
    
    # Calculate totals and profitability
    total_direct_costs = sum([labor, material, equipment, subcontractor])
    total_project_cost = total_direct_costs + overhead_costs
    
    return comprehensive_cost_breakdown
```

### Labor Cost Analysis
```python
def _calculate_labor_costs(self, project_id: int) -> Dict[str, Any]:
    # Query aggregated labor data
    query = """
    SELECT 
        SUM(total_labor_cost) as total_cost,
        SUM(hours_worked) as total_hours,
        SUM(overtime_hours) as total_overtime_hours,
        AVG(hourly_rate) as avg_hourly_rate,
        COUNT(DISTINCT employee_id) as unique_employees
    FROM labor_costs
    WHERE project_id = ?
    """
    
    # Include employee breakdown analysis
    # Return comprehensive labor metrics
```

### Overhead Allocation
```python
def _calculate_allocated_overhead(self, project_id: int) -> float:
    # Get labor costs by cost center
    query = """
    SELECT 
        cc.overhead_rate,
        SUM(lc.total_labor_cost) as labor_cost
    FROM labor_costs lc
    JOIN cost_centers cc ON lc.cost_center_id = cc.cost_center_id
    WHERE lc.project_id = ?
    GROUP BY cc.cost_center_code, cc.overhead_rate
    """
    
    # Apply overhead rates to calculate allocated overhead
    allocated_overhead = 0
    for row in cost_center_costs:
        overhead_rate = float(row['overhead_rate']) / 100
        labor_cost = float(row['labor_cost'])
        allocated_overhead += labor_cost * overhead_rate
    
    return allocated_overhead
```

## 📊 Variance Analysis Engine

### Budget vs Actual Comparison
```python
def analyze_cost_variance(self, project_id: int) -> Dict[str, Any]:
    project_costs = self.calculate_project_costs(project_id)
    budget_data = self.budget_manager.get_project_budget(project_id)
    
    # Map categories to actual costs
    actual_costs = {
        'Labor': project_costs['cost_breakdown']['labor']['total'],
        'Materials': project_costs['cost_breakdown']['materials']['total'],
        # ... other categories
    }
    
    # Calculate variance for each category
    variance_analysis = {}
    for category in cost_categories:
        budgeted = budget_lookup.get(category, 0)
        actual = actual_costs.get(category, 0)
        variance = actual - budgeted
        variance_percent = (variance / budgeted * 100) if budgeted > 0 else 0
        
        variance_analysis[category] = {
            'budgeted': budgeted,
            'actual': actual,
            'variance': variance,
            'variance_percent': variance_percent,
            'status': determine_variance_status(variance)
        }
    
    return comprehensive_variance_analysis
```

## 🎨 Reporting Architecture

### Report Generation Pipeline
```python
class ReportingSystem:
    def generate_project_cost_report(self, project_id: int, format: str) -> str:
        # Get comprehensive project data
        project_costs = self.cost_engine.calculate_project_costs(project_id)
        variance_analysis = self.cost_engine.analyze_cost_variance(project_id)
        profitability = self.cost_engine.generate_profitability_analysis(project_id)
        
        # Format based on requested output
        if format == 'console':
            return self._format_console_report(report_data)
        elif format == 'csv':
            return self._export_csv_report(report_data)
        elif format == 'html':
            return self._export_html_report(report_data)
```

### Console Report Formatting
```python
def _format_project_report_console(self, report_data: Dict) -> str:
    report = []
    report.append("=" * 80)
    report.append(f"PROJECT COST REPORT - {project_name}")
    report.append("=" * 80)
    
    # Cost breakdown section
    report.append("COST BREAKDOWN:")
    report.append(f"Labor Costs:        ${labor_total:>12,.2f}")
    report.append(f"  Total Hours:      {total_hours:>12,.1f}")
    report.append(f"  Avg Hourly Rate:  ${avg_rate:>12,.2f}")
    
    # Variance analysis section
    report.append("BUDGET VARIANCE ANALYSIS:")
    for category, analysis in variance_data.items():
        status_symbol = get_variance_symbol(analysis['variance'])
        report.append(f"{category} | Budget: ${budgeted} | Actual: ${actual} | Variance: {symbol}${variance}")
    
    return "\n".join(report)
```

## 📈 Data Visualization

### Cost Breakdown Charts
```python
def create_cost_visualization(self, project_id: int) -> str:
    try:
        import matplotlib.pyplot as plt
        
        project_costs = self.cost_engine.calculate_project_costs(project_id)
        
        # Prepare data for pie chart
        categories = []
        amounts = []
        
        for category, costs in cost_breakdown.items():
            amount = costs['total'] if isinstance(costs, dict) else costs
            if amount > 0:
                categories.append(category.capitalize())
                amounts.append(amount)
        
        # Create and save visualization
        plt.figure(figsize=(10, 8))
        plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
        plt.title(f"Cost Breakdown - {project_name}")
        
        filename = f"reports/cost_breakdown_{project_code}_{timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        
        return filename
    except ImportError:
        return "Matplotlib required for visualizations"
```

## 🔄 Data Flow Architecture

### Cost Entry Workflow
```
User Input → Validation → Database Storage → Calculation Engine → Report Generation
     ↓              ↓              ↓                    ↓                  ↓
CLI Interface → Data Validation → SQLite Tables → Cost Engine → Console/CSV/HTML
```

### Cost Calculation Flow
```
Project ID → Labor Query → Material Query → Equipment Query → Overhead Calculation
     ↓             ↓              ↓               ↓                   ↓
Cost Engine → Aggregation → Categorization → Allocation → Final Cost Summary
```

## ⚡ Performance Optimization

### Query Optimization
```python
# Efficient cost aggregation using single query with joins
query = """
SELECT 
    p.project_id,
    p.project_name,
    COALESCE(SUM(lc.total_labor_cost), 0) as total_labor,
    COALESCE(SUM(mc.total_material_cost), 0) as total_materials,
    COALESCE(SUM(ec.total_equipment_cost), 0) as total_equipment
FROM projects p
LEFT JOIN labor_costs lc ON p.project_id = lc.project_id
LEFT JOIN material_costs mc ON p.project_id = mc.project_id  
LEFT JOIN equipment_costs ec ON p.project_id = ec.project_id
WHERE p.project_id = ?
GROUP BY p.project_id, p.project_name
"""
```

### Caching Strategy
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_project_cost_summary(self, project_id: int) -> Dict:
    # Cache frequently accessed cost summaries
    return self.cost_engine.calculate_project_costs(project_id)
```

### Memory Management
```python
def process_large_datasets(self, project_ids: List[int]):
    # Process projects in batches to manage memory usage
    batch_size = 50
    for i in range(0, len(project_ids), batch_size):
        batch = project_ids[i:i + batch_size]
        process_project_batch(batch)
```

## 🧪 Testing Architecture

### Test Coverage Areas
1. **Database Operations**: Connection, schema, CRUD operations
2. **Cost Calculations**: Accuracy of mathematical operations
3. **Data Validation**: Input validation and error handling
4. **Report Generation**: Output format and content validation
5. **Integration Tests**: End-to-end workflow validation

### Test Data Generation
```python
class SampleDataGenerator:
    def generate_complete_dataset(self) -> Dict[str, int]:
        # Generate employees with realistic rates and roles
        employee_ids = self.generate_sample_employees(15)
        
        # Generate projects with industry-appropriate budgets
        project_ids = self.generate_sample_projects(8)
        
        # Generate time-based cost entries
        for project_id in project_ids:
            self.generate_project_labor_costs(project_id, employee_ids)
            self.generate_project_material_costs(project_id)
            self.generate_project_budget(project_id)
        
        return generation_statistics
```

## 🔐 Security Considerations

### Data Protection
- Input validation for all user data
- SQL injection prevention through parameterized queries
- File path validation for exports and reports
- Database connection security

### Access Control Framework
```python
def validate_project_access(self, user_id: int, project_id: int) -> bool:
    # Implement role-based access control
    user_role = self.get_user_role(user_id)
    project_access = self.check_project_permissions(user_id, project_id)
    return user_role in allowed_roles and project_access
```

## 📚 Extension Guidelines

### Adding New Cost Categories
1. **Database Schema**: Add new cost table following existing patterns
2. **Manager Class**: Create manager class for CRUD operations
3. **Cost Engine**: Add calculation method to CostCalculationEngine
4. **CLI Interface**: Add menu options and input handling
5. **Reports**: Update report templates to include new category

### Custom Calculation Methods
```python
def add_custom_cost_calculation(self, project_id: int, calculation_type: str) -> Dict:
    """Template for adding custom calculation methods"""
    
    # Get base project data
    project = self.project_manager.get_project_by_id(project_id)
    
    # Implement custom calculation logic
    if calculation_type == "custom_metric":
        result = self._calculate_custom_metric(project_id)
    
    # Return standardized result format
    return {
        'project_id': project_id,
        'calculation_type': calculation_type,
        'result': result,
        'calculated_date': datetime.now().isoformat()
    }
```

### Report Format Extensions
```python
def add_custom_report_format(self, report_data: Dict, format_type: str) -> str:
    """Template for adding new report formats"""
    
    if format_type == 'json':
        return json.dumps(report_data, indent=2)
    elif format_type == 'xml':
        return self._convert_to_xml(report_data)
    elif format_type == 'pdf':
        return self._generate_pdf_report(report_data)
    
    raise ValueError(f"Unsupported format: {format_type}")
```

## 🚀 Production Deployment

### Scalability Enhancements
1. **Database Migration**: Move to PostgreSQL or MySQL
2. **Connection Pooling**: Implement database connection pooling
3. **Async Processing**: Add asynchronous processing for large operations
4. **Microservices**: Split into separate services (cost engine, reporting, etc.)
5. **API Layer**: Add REST API for external integrations

### Monitoring and Logging
```python
import logging

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('job_costing.log'),
        logging.StreamHandler()
    ]
)

def log_cost_calculation(self, project_id: int, calculation_time: float):
    logger.info(f"Cost calculation completed for project {project_id} in {calculation_time:.2f}s")
```

---

This technical guide provides deep implementation details for maintaining, extending, and optimizing the Job Costing Analyzer system.