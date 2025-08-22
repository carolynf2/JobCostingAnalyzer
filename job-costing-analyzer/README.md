# Job Costing Analyzer

A comprehensive Python-based system for tracking, analyzing, and reporting job costs across multiple projects. This system provides detailed cost breakdowns, budget variance analysis, profitability tracking, and advanced reporting capabilities.

## 🎯 Overview

The Job Costing Analyzer is designed for businesses that need to track costs across multiple projects, analyze profitability, and make data-driven decisions. It supports various cost types including labor, materials, equipment, overhead, and subcontractor costs.

## 🚀 Features

### Core Capabilities
- **Multi-Project Cost Tracking**: Track costs across multiple concurrent projects
- **Comprehensive Cost Categories**: Labor, materials, equipment, overhead, and subcontractor costs
- **Budget Management**: Set budgets by category and track variance
- **Cost Analysis Engine**: Advanced calculations including profitability and cost per unit
- **Variance Analysis**: Compare actual costs against budgets with detailed breakdowns  
- **Interactive CLI**: Full-featured command-line interface for all operations
- **Reporting System**: Generate detailed reports in multiple formats (console, CSV, HTML)
- **Data Visualization**: Cost breakdown charts and trend analysis
- **Sample Data Generation**: Realistic test data for validation and demonstrations

### Supported Cost Types
1. **Labor Costs** - Employee time tracking with overtime calculations
2. **Material Costs** - Supplier purchases with quantity and unit cost tracking
3. **Equipment Costs** - Rentals, depreciation, and equipment usage
4. **Overhead Costs** - Direct overhead and allocated costs based on cost centers
5. **Subcontractor Costs** - External contractor payments and contracts

### Analysis Capabilities
- Project cost breakdowns with detailed categorization
- Budget variance analysis with percentage deviations
- Profitability analysis with margin calculations
- Cost per unit analysis for production-based projects
- Multi-project comparisons and benchmarking
- Employee productivity reporting
- Cost trend analysis over time

## 📁 Project Structure

```
job-costing-analyzer/
├── database.py              # Database management and ORM classes
├── database_schema.sql      # SQLite database schema
├── cost_engine.py          # Cost calculation and analysis engine
├── reporting_system.py     # Reporting and visualization system
├── sample_data_generator.py # Sample data generation for testing
├── main.py                 # Command-line interface application
├── test_system.py         # Comprehensive test suite
├── exports/               # Generated export files
├── reports/              # Generated report files
└── README.md            # This documentation
```

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- SQLite 3.0+ (included with Python)

### Dependencies
Install required packages:
```bash
pip install matplotlib  # For visualizations (optional)
```

### Setup
1. Download or clone the project files
2. Navigate to the project directory
3. Run the test suite to verify installation:
```bash
python test_system.py
```

## 🎮 Usage

### Quick Start

1. **Launch the Application**:
```bash
python main.py
```

2. **Generate Sample Data** (recommended for first-time users):
   - Main Menu → Sample Data Generation (8)
   - Select "Generate Complete Sample Dataset" (4)
   - Confirm to create projects, employees, and cost data

3. **Explore Cost Analysis**:
   - Main Menu → Cost Analysis (5)
   - Select "Project Cost Breakdown" (1)
   - Choose a project to see detailed cost analysis

### Detailed Workflow

#### 1. Project Management
```bash
# Main Menu → Project Management (1)
Options:
- Create New Project: Set up new jobs with client info and budgets
- List All Projects: View all projects with status and financial summary
- View Project Details: Detailed project information and cost summary
- Update Project: Modify project information and status
- Project Cost Summary: Quick financial overview
```

#### 2. Employee Management  
```bash
# Main Menu → Employee Management (2)
Options:
- Add New Employee: Create employee records with hourly rates
- List All Employees: View all employees with job titles and rates
- View Employee Details: Detailed employee information
```

#### 3. Cost Tracking
```bash
# Main Menu → Cost Tracking (3)
Options:
- Add Labor Cost Entry: Record employee time with overtime calculations
- Add Material Cost Entry: Track material purchases with supplier info
- View Project Labor Costs: Review all labor entries for a project
- View Project Material Costs: Review all material purchases
```

#### 4. Budget Management
```bash
# Main Menu → Budget Management (4)
Options:
- Set Project Budgets: Define budgets by cost category
- View Budget vs Actual: Compare planned vs actual spending
- Budget Variance Reports: Detailed variance analysis
```

#### 5. Cost Analysis
```bash
# Main Menu → Cost Analysis (5)
Options:
- Project Cost Breakdown: Comprehensive cost analysis by category
- Budget Variance Analysis: Detailed budget vs actual comparison
- Profitability Analysis: Margin calculations and profit analysis
- Compare Multiple Projects: Side-by-side project comparisons
- Cost per Unit Analysis: Calculate unit costs for production projects
```

#### 6. Reports & Analytics
```bash
# Main Menu → Reports & Analytics (6)
Options:
- Project Cost Report: Detailed cost reports in multiple formats
- All Projects Summary: High-level overview of all projects
- Employee Productivity Report: Time tracking and productivity metrics
- Cost Trend Analysis: Historical cost trends and patterns
- Generate Cost Visualization: Charts and graphs of cost breakdowns
```

## 📊 Key Metrics and Analysis

### Financial Metrics
- **Total Project Cost**: Sum of all cost categories
- **Gross Profit**: Contract value minus total costs
- **Profit Margin**: Gross profit as percentage of contract value
- **Budget Variance**: Actual costs versus budgeted amounts
- **Cost per Unit**: Total costs divided by units produced

### Performance Indicators
- **Budget Adherence**: Percentage of projects on/under budget
- **Employee Productivity**: Cost generated per hour worked
- **Supplier Performance**: Cost trends by supplier
- **Project Efficiency**: Cost per project by type and size

## 🔧 Configuration

### Database Configuration
The system uses SQLite by default. The database file `job_costing.db` is created automatically in the project directory.

### Cost Center Setup
Default cost centers are created automatically:
- ADMIN (15% overhead rate)
- PROD (8% overhead rate) 
- SALES (12% overhead rate)
- FACILITIES (10% overhead rate)
- IT (5% overhead rate)

### Customization
You can modify cost categories, overhead rates, and reporting formats by editing the relevant Python files.

## 📈 Sample Data

The system includes comprehensive sample data generation with:

### Sample Projects
- Construction projects (8-18 month duration, $400K-$800K)
- Software development (3-12 months, $100K-$400K)
- Marketing campaigns (2-8 months, $50K-$200K)
- Manufacturing setups (6-24 months, $300K-$1M)

### Sample Employees
- Project Managers ($65-85/hour)
- Developers ($35-75/hour)
- Construction Workers ($25-45/hour)
- Various other roles with realistic rates

### Cost Patterns
- Daily time entries with overtime calculations
- Material purchases from multiple suppliers
- Realistic cost distributions and seasonal patterns
- Budget variance scenarios

## 🧪 Testing

### Run the Test Suite
```bash
python test_system.py
```

The test suite validates:
- ✅ Database connectivity and schema creation
- ✅ Project and employee management operations
- ✅ Cost tracking and calculation accuracy
- ✅ Budget and variance analysis
- ✅ Report generation and formatting
- ✅ Sample data generation
- ✅ System integration and workflows

### Manual Testing
Test individual components:
```python
from database import DatabaseManager
from cost_engine import CostCalculationEngine

db = DatabaseManager("test.db")
engine = CostCalculationEngine(db)
# ... perform operations
```

## 📚 API Reference

### Key Classes

#### DatabaseManager
```python
class DatabaseManager:
    def __init__(self, db_path: str)
    def execute_query(self, query: str, params: tuple) -> List[Dict]
    def execute_update(self, query: str, params: tuple) -> int
    def close(self)
```

#### CostCalculationEngine
```python  
class CostCalculationEngine:
    def calculate_project_costs(self, project_id: int) -> Dict
    def analyze_cost_variance(self, project_id: int) -> Dict
    def generate_profitability_analysis(self, project_id: int) -> Dict
    def compare_project_costs(self, project_ids: List[int]) -> Dict
```

#### ReportingSystem
```python
class ReportingSystem:
    def generate_project_cost_report(self, project_id: int, format: str) -> str
    def generate_all_projects_summary(self, format: str) -> str
    def create_cost_visualization(self, project_id: int) -> str
```

## 🔍 Troubleshooting

### Common Issues

#### Database Connection Errors
```bash
# Ensure the database file is not locked by another process
# Restart the application if database errors occur
```

#### Sample Data Generation Issues
```bash
# Clear existing data before generating new samples
# Check that employee and project records exist before adding costs
```

#### Report Generation Problems
```bash
# Ensure projects have cost data before generating reports
# Check file permissions in the reports/ directory
```

### Performance Optimization

For large datasets:
1. Use batch processing for multiple cost entries
2. Archive old projects to separate databases
3. Limit report date ranges for better performance
4. Use database indexes for frequently queried fields

## 🚀 Production Deployment

### Recommended Enhancements
1. **Database Migration**: Switch from SQLite to PostgreSQL or MySQL for multi-user environments
2. **Web Interface**: Add Flask/Django web interface for remote access
3. **Authentication**: Implement user authentication and role-based access
4. **API Integration**: Connect to external accounting or ERP systems
5. **Automated Reporting**: Schedule regular report generation and distribution

### Security Considerations
- Implement database encryption for sensitive financial data
- Add audit trails for cost modifications
- Set up regular database backups
- Control access to cost and financial information

## 📝 License

This project is provided as-is for educational and business use.

## 🤝 Contributing

To extend the system:
1. Run the test suite to ensure base functionality
2. Follow the existing code structure and patterns
3. Add tests for new functionality
4. Update documentation for new features

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the test suite for expected functionality
3. Examine sample data generation for data format examples
4. Check the database schema for table relationships

---

**Version**: 1.0  
**Last Updated**: December 2024  
**Tested With**: Python 3.8+, SQLite 3.0+