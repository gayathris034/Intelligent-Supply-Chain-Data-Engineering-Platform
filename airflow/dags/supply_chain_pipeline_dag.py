
from datetime import timedelta
import pendulum

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


# =====================================
# PROJECT CONFIGURATION
# =====================================

PROJECT_DIR = "/opt/airflow/project"
SRC_DIR = f"{PROJECT_DIR}/src"

default_args = {
    "owner": "data_engineering",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


# =====================================
# DEFINE DAG
# =====================================

with DAG(
    dag_id="intelligent_supply_chain_pipeline",
    description="End-to-end supply chain data engineering pipeline",
    default_args=default_args,
    start_date=pendulum.datetime(2026, 12, 19, tz="Asia/Kolkata"),
    schedule=None,
    catchup=False,
    tags=["supply-chain", "data-engineering", "etl"],
) as dag:

    # 1. Profile raw data
    profile_data = BashOperator(
        task_id="profile_raw_data",
        bash_command=f"python {SRC_DIR}/profile_data.py",
        cwd=PROJECT_DIR,
    )

    # 2. Validate data quality
    validate_data = BashOperator(
        task_id="validate_data_quality",
        bash_command=f"python {SRC_DIR}/validate_data.py",
        cwd=PROJECT_DIR,
    )

    # 3. Clean raw data
    clean_data = BashOperator(
        task_id="clean_silver_data",
        bash_command=f"python {SRC_DIR}/clean_data.py",
        cwd=PROJECT_DIR,
    )

    # 4. Verify Silver layer
    verify_silver = BashOperator(
        task_id="verify_silver_layer",
        bash_command=f"python {SRC_DIR}/verify_silver.py",
        cwd=PROJECT_DIR,
    )

    # 5. Build Gold layer
    gold_sales = BashOperator(
        task_id="build_gold_sales",
        bash_command=f"python {SRC_DIR}/gold_sales.py",
        cwd=PROJECT_DIR,
    )

    gold_inventory = BashOperator(
        task_id="build_gold_inventory",
        bash_command=f"python {SRC_DIR}/gold_inventory.py",
        cwd=PROJECT_DIR,
    )

    gold_supplier = BashOperator(
        task_id="build_gold_supplier_performance",
        bash_command=f"python {SRC_DIR}/gold_supplier.py",
        cwd=PROJECT_DIR,
    )

    gold_delivery = BashOperator(
        task_id="build_gold_delivery_performance",
        bash_command=f"python {SRC_DIR}/gold_delivery.py",
        cwd=PROJECT_DIR,
    )

    # 6. Verify Gold layer
    verify_gold = BashOperator(
        task_id="verify_gold_layer",
        bash_command=f"python {SRC_DIR}/verify_gold.py",
        cwd=PROJECT_DIR,
    )

    # 7. Load warehouse dimensions
    load_dimensions = BashOperator(
        task_id="load_dimensions",
        bash_command=f"python {SRC_DIR}/load_dimensions.py",
        cwd=PROJECT_DIR,
    )

    # 8. Load date dimension
    load_date_dimension = BashOperator(
        task_id="load_date_dimension",
        bash_command=f"python {SRC_DIR}/load_date_dimension.py",
        cwd=PROJECT_DIR,
    )

    # 9. Load warehouse fact tables
    load_fact_tables = BashOperator(
        task_id="load_fact_tables",
        bash_command=f"python {SRC_DIR}/load_fact_tables.py",
        cwd=PROJECT_DIR,
    )

    # =====================================
    # TASK DEPENDENCIES
    # =====================================

    profile_data >> validate_data >> clean_data >> verify_silver

    verify_silver >> [
        gold_sales,
        gold_inventory,
        gold_supplier,
        gold_delivery,
    ]

    [
        gold_sales,
        gold_inventory,
        gold_supplier,
        gold_delivery,
    ] >> verify_gold

    verify_gold >> load_dimensions
    load_dimensions >> load_date_dimension
    load_date_dimension >> load_fact_tables
