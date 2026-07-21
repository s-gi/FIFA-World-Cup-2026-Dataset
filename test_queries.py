import sqlite3
import pandas as pd

db_path = "sqlite_fifa_world_cup_2026.db"
conn = sqlite3.connect(db_path)

# Query 1: Inspecting internal system master file table metadata (Discovery Layer)
schema_inventory_query = "SELECT name FROM sqlite_master WHERE type='table';"

# Query 2: Validating Window Function partitioning layout (Analytical Layer)
window_test_query = """
SELECT 
    team_name,
    confederation,
    RANK() OVER (PARTITION BY confederation ORDER BY team_name ASC) as regional_rank
FROM teams
LIMIT 10;
"""

try:
    print("\n" + "="*47)
    print("📋 Step 1: Relational Database Schema Inventory")
    print("="*47)
    # Execute and print Master Schema Inventory view first
    df_tables = pd.read_sql_query(schema_inventory_query, conn)
    print(df_tables.to_string(index=False))
    
    print("\n" + "="*42)
    print("🚀 Step 2: Executing Partition Window View")
    print("="*42)
    # Execute and print Window Function verification view second
    df_window = pd.read_sql_query(window_test_query, conn)
    print(df_window.to_string(index=False))
    print("\n")
    
except Exception as e:
    print(f"\n❌ Pipeline execution failed: {e}")

conn.close()
