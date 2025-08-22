-- Job Costing Analyzer Database Schema
-- SQLite database for tracking job costs, labor, materials, and overhead

-- Projects table - main job/project information
CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name VARCHAR(255) NOT NULL,
    project_code VARCHAR(50) UNIQUE NOT NULL,
    client_name VARCHAR(255) NOT NULL,
    project_manager VARCHAR(100),
    start_date DATE NOT NULL,
    end_date DATE,
    estimated_end_date DATE,
    project_status VARCHAR(20) DEFAULT 'Active', -- Active, Completed, On Hold, Cancelled
    project_type VARCHAR(50), -- Construction, Software, Consulting, etc.
    budget_amount DECIMAL(15,2) DEFAULT 0,
    contract_value DECIMAL(15,2) DEFAULT 0,
    billing_method VARCHAR(20) DEFAULT 'Fixed', -- Fixed, Time & Materials, Cost Plus
    description TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Cost centers for organizing costs
CREATE TABLE IF NOT EXISTS cost_centers (
    cost_center_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cost_center_code VARCHAR(20) UNIQUE NOT NULL,
    cost_center_name VARCHAR(100) NOT NULL,
    description TEXT,
    overhead_rate DECIMAL(5,2) DEFAULT 0, -- Percentage
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Labor costs - employee time tracking
CREATE TABLE IF NOT EXISTS labor_costs (
    labor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    cost_center_id INTEGER,
    work_date DATE NOT NULL,
    hours_worked DECIMAL(5,2) NOT NULL,
    hourly_rate DECIMAL(8,2) NOT NULL,
    overtime_hours DECIMAL(5,2) DEFAULT 0,
    overtime_rate DECIMAL(8,2) DEFAULT 0,
    total_labor_cost DECIMAL(10,2) NOT NULL,
    task_description TEXT,
    is_billable BOOLEAN DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (cost_center_id) REFERENCES cost_centers(cost_center_id)
);

-- Employees table
CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_code VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    job_title VARCHAR(100),
    department VARCHAR(50),
    standard_hourly_rate DECIMAL(8,2) NOT NULL,
    overtime_multiplier DECIMAL(3,2) DEFAULT 1.5,
    hire_date DATE,
    is_active BOOLEAN DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Material costs
CREATE TABLE IF NOT EXISTS material_costs (
    material_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    cost_center_id INTEGER,
    material_code VARCHAR(50),
    material_name VARCHAR(255) NOT NULL,
    supplier VARCHAR(255),
    purchase_date DATE NOT NULL,
    quantity DECIMAL(10,3) NOT NULL,
    unit_of_measure VARCHAR(20) DEFAULT 'each', -- each, lb, ft, sq ft, etc.
    unit_cost DECIMAL(10,4) NOT NULL,
    total_material_cost DECIMAL(12,2) NOT NULL,
    invoice_number VARCHAR(50),
    is_billable BOOLEAN DEFAULT 1,
    category VARCHAR(50), -- Raw Materials, Tools, Equipment, etc.
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (cost_center_id) REFERENCES cost_centers(cost_center_id)
);

-- Equipment costs (rentals, depreciation)
CREATE TABLE IF NOT EXISTS equipment_costs (
    equipment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    cost_center_id INTEGER,
    equipment_name VARCHAR(255) NOT NULL,
    equipment_type VARCHAR(50), -- Rental, Owned, Leased
    vendor VARCHAR(255),
    start_date DATE NOT NULL,
    end_date DATE,
    daily_rate DECIMAL(8,2),
    total_equipment_cost DECIMAL(10,2) NOT NULL,
    description TEXT,
    is_billable BOOLEAN DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (cost_center_id) REFERENCES cost_centers(cost_center_id)
);

-- Overhead costs (allocated to projects)
CREATE TABLE IF NOT EXISTS overhead_costs (
    overhead_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    cost_center_id INTEGER,
    overhead_type VARCHAR(50) NOT NULL, -- Administrative, Facilities, Insurance, etc.
    allocation_method VARCHAR(30) DEFAULT 'Percentage', -- Percentage, Fixed, Per Hour
    allocation_base DECIMAL(10,2), -- Base amount for calculation
    allocation_rate DECIMAL(8,4), -- Rate or percentage
    total_overhead_cost DECIMAL(10,2) NOT NULL,
    allocation_date DATE NOT NULL,
    description TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (cost_center_id) REFERENCES cost_centers(cost_center_id)
);

-- Subcontractor costs
CREATE TABLE IF NOT EXISTS subcontractor_costs (
    subcontractor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    cost_center_id INTEGER,
    subcontractor_name VARCHAR(255) NOT NULL,
    service_description TEXT NOT NULL,
    contract_amount DECIMAL(12,2) NOT NULL,
    amount_paid DECIMAL(12,2) DEFAULT 0,
    start_date DATE,
    completion_date DATE,
    invoice_number VARCHAR(50),
    is_billable BOOLEAN DEFAULT 1,
    payment_status VARCHAR(20) DEFAULT 'Pending', -- Pending, Partial, Paid
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    FOREIGN KEY (cost_center_id) REFERENCES cost_centers(cost_center_id)
);

-- Project budgets by cost category
CREATE TABLE IF NOT EXISTS project_budgets (
    budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    cost_category VARCHAR(50) NOT NULL, -- Labor, Materials, Equipment, Overhead, Subcontractors
    budgeted_amount DECIMAL(12,2) NOT NULL,
    revised_budget DECIMAL(12,2),
    budget_notes TEXT,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id),
    UNIQUE(project_id, cost_category)
);

-- Cost summaries view for reporting
CREATE VIEW IF NOT EXISTS project_cost_summary AS
SELECT 
    p.project_id,
    p.project_name,
    p.project_code,
    p.client_name,
    p.project_status,
    p.budget_amount,
    p.contract_value,
    COALESCE(labor_costs.total_labor, 0) as total_labor_cost,
    COALESCE(material_costs.total_materials, 0) as total_material_cost,
    COALESCE(equipment_costs.total_equipment, 0) as total_equipment_cost,
    COALESCE(overhead_costs.total_overhead, 0) as total_overhead_cost,
    COALESCE(subcontractor_costs.total_subcontractors, 0) as total_subcontractor_cost,
    (COALESCE(labor_costs.total_labor, 0) + 
     COALESCE(material_costs.total_materials, 0) + 
     COALESCE(equipment_costs.total_equipment, 0) + 
     COALESCE(overhead_costs.total_overhead, 0) + 
     COALESCE(subcontractor_costs.total_subcontractors, 0)) as total_project_cost,
    (p.contract_value - (COALESCE(labor_costs.total_labor, 0) + 
                        COALESCE(material_costs.total_materials, 0) + 
                        COALESCE(equipment_costs.total_equipment, 0) + 
                        COALESCE(overhead_costs.total_overhead, 0) + 
                        COALESCE(subcontractor_costs.total_subcontractors, 0))) as estimated_profit,
    CASE 
        WHEN p.contract_value > 0 THEN
            ((p.contract_value - (COALESCE(labor_costs.total_labor, 0) + 
                                 COALESCE(material_costs.total_materials, 0) + 
                                 COALESCE(equipment_costs.total_equipment, 0) + 
                                 COALESCE(overhead_costs.total_overhead, 0) + 
                                 COALESCE(subcontractor_costs.total_subcontractors, 0))) / p.contract_value) * 100
        ELSE 0 
    END as profit_margin_percent
FROM projects p
LEFT JOIN (
    SELECT project_id, SUM(total_labor_cost) as total_labor 
    FROM labor_costs 
    GROUP BY project_id
) labor_costs ON p.project_id = labor_costs.project_id
LEFT JOIN (
    SELECT project_id, SUM(total_material_cost) as total_materials 
    FROM material_costs 
    GROUP BY project_id
) material_costs ON p.project_id = material_costs.project_id
LEFT JOIN (
    SELECT project_id, SUM(total_equipment_cost) as total_equipment 
    FROM equipment_costs 
    GROUP BY project_id
) equipment_costs ON p.project_id = equipment_costs.project_id
LEFT JOIN (
    SELECT project_id, SUM(total_overhead_cost) as total_overhead 
    FROM overhead_costs 
    GROUP BY project_id
) overhead_costs ON p.project_id = overhead_costs.project_id
LEFT JOIN (
    SELECT project_id, SUM(contract_amount) as total_subcontractors 
    FROM subcontractor_costs 
    GROUP BY project_id
) subcontractor_costs ON p.project_id = subcontractor_costs.project_id;

-- Budget variance analysis view
CREATE VIEW IF NOT EXISTS budget_variance_analysis AS
SELECT 
    p.project_id,
    p.project_name,
    p.project_code,
    pb.cost_category,
    pb.budgeted_amount,
    pb.revised_budget,
    CASE pb.cost_category
        WHEN 'Labor' THEN COALESCE(actual_costs.labor_actual, 0)
        WHEN 'Materials' THEN COALESCE(actual_costs.materials_actual, 0)
        WHEN 'Equipment' THEN COALESCE(actual_costs.equipment_actual, 0)
        WHEN 'Overhead' THEN COALESCE(actual_costs.overhead_actual, 0)
        WHEN 'Subcontractors' THEN COALESCE(actual_costs.subcontractors_actual, 0)
        ELSE 0
    END as actual_cost,
    (CASE pb.cost_category
        WHEN 'Labor' THEN COALESCE(actual_costs.labor_actual, 0)
        WHEN 'Materials' THEN COALESCE(actual_costs.materials_actual, 0)
        WHEN 'Equipment' THEN COALESCE(actual_costs.equipment_actual, 0)
        WHEN 'Overhead' THEN COALESCE(actual_costs.overhead_actual, 0)
        WHEN 'Subcontractors' THEN COALESCE(actual_costs.subcontractors_actual, 0)
        ELSE 0
    END - COALESCE(pb.revised_budget, pb.budgeted_amount)) as variance,
    CASE 
        WHEN COALESCE(pb.revised_budget, pb.budgeted_amount) > 0 THEN
            ((CASE pb.cost_category
                WHEN 'Labor' THEN COALESCE(actual_costs.labor_actual, 0)
                WHEN 'Materials' THEN COALESCE(actual_costs.materials_actual, 0)
                WHEN 'Equipment' THEN COALESCE(actual_costs.equipment_actual, 0)
                WHEN 'Overhead' THEN COALESCE(actual_costs.overhead_actual, 0)
                WHEN 'Subcontractors' THEN COALESCE(actual_costs.subcontractors_actual, 0)
                ELSE 0
            END - COALESCE(pb.revised_budget, pb.budgeted_amount)) / COALESCE(pb.revised_budget, pb.budgeted_amount)) * 100
        ELSE 0
    END as variance_percent
FROM project_budgets pb
JOIN projects p ON pb.project_id = p.project_id
LEFT JOIN (
    SELECT 
        project_id,
        SUM(CASE WHEN 'Labor' = 'Labor' THEN total_labor_cost ELSE 0 END) as labor_actual,
        0 as materials_actual,
        0 as equipment_actual,
        0 as overhead_actual,
        0 as subcontractors_actual
    FROM labor_costs
    GROUP BY project_id
    UNION ALL
    SELECT 
        project_id,
        0 as labor_actual,
        SUM(total_material_cost) as materials_actual,
        0 as equipment_actual,
        0 as overhead_actual,
        0 as subcontractors_actual
    FROM material_costs
    GROUP BY project_id
    UNION ALL
    SELECT 
        project_id,
        0 as labor_actual,
        0 as materials_actual,
        SUM(total_equipment_cost) as equipment_actual,
        0 as overhead_actual,
        0 as subcontractors_actual
    FROM equipment_costs
    GROUP BY project_id
    UNION ALL
    SELECT 
        project_id,
        0 as labor_actual,
        0 as materials_actual,
        0 as equipment_actual,
        SUM(total_overhead_cost) as overhead_actual,
        0 as subcontractors_actual
    FROM overhead_costs
    GROUP BY project_id
    UNION ALL
    SELECT 
        project_id,
        0 as labor_actual,
        0 as materials_actual,
        0 as equipment_actual,
        0 as overhead_actual,
        SUM(contract_amount) as subcontractors_actual
    FROM subcontractor_costs
    GROUP BY project_id
) actual_costs ON pb.project_id = actual_costs.project_id;

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_labor_costs_project ON labor_costs(project_id);
CREATE INDEX IF NOT EXISTS idx_labor_costs_employee ON labor_costs(employee_id);
CREATE INDEX IF NOT EXISTS idx_labor_costs_date ON labor_costs(work_date);
CREATE INDEX IF NOT EXISTS idx_material_costs_project ON material_costs(project_id);
CREATE INDEX IF NOT EXISTS idx_material_costs_date ON material_costs(purchase_date);
CREATE INDEX IF NOT EXISTS idx_equipment_costs_project ON equipment_costs(project_id);
CREATE INDEX IF NOT EXISTS idx_overhead_costs_project ON overhead_costs(project_id);
CREATE INDEX IF NOT EXISTS idx_subcontractor_costs_project ON subcontractor_costs(project_id);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(project_status);
CREATE INDEX IF NOT EXISTS idx_projects_code ON projects(project_code);

-- Insert default cost centers
INSERT OR IGNORE INTO cost_centers (cost_center_code, cost_center_name, description, overhead_rate) VALUES
('ADMIN', 'Administration', 'Administrative overhead costs', 15.0),
('PROD', 'Production', 'Direct production costs', 8.0),
('SALES', 'Sales & Marketing', 'Sales and marketing costs', 12.0),
('FACILITIES', 'Facilities', 'Facility and utilities costs', 10.0),
('IT', 'Information Technology', 'IT infrastructure and support', 5.0);