#!/usr/bin/env python3
"""
SST Adaptive RDS to Excel Export Script
Queries RDS database and exports data to Excel with multiple sheets as required
"""

import polars as pl
from datetime import datetime
import os
import sys
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

# Database credentials from environment variables
host = os.getenv("PGHOST")
port = os.getenv("PGPORT")
user = os.getenv("PGUSER")
password = os.getenv("PGPASSWORD")
dbname = os.getenv("PGDATABASE")

OUTPUT_DIR = '/home/ec2-user/automation_scripts/outputs'

def get_connection_string():
    """Create database connection string for Polars"""
    print("Connecting to database...")
    encoded_password = quote_plus(password)
    conn_str = f"postgresql://{user}:{encoded_password}@{host}:{port}/{dbname}"
    print(f"..Connected to {host}:{port}/{dbname}")
    return conn_str

def fetch_customer_metadata(conn_str):
    """Fetch Customer Metadata sheet data"""
    print("\n[1/3] Fetching Customer Metadata...")
    query = "SELECT * FROM sandbox_tmjs.SST_adaptive_customer_metadata a"
    try:
        df = pl.read_database(query, conn_str)
        # Rename columns
        df = df.rename({
            'subsidiary_entity_name': 'entity',
            'text': 'Duplicate Flag'
        })
        print(f".. Fetched {len(df):,} rows")
        return df
    except Exception as e:
        print(f".. ohho Error: {e}")
        raise
        
def fetch_data_sheet(conn_str):
    """Fetch Data Sheet data"""
    print("\n[2/3] Fetching Data Sheet...")
    query = "SELECT * FROM sandbox_tmjs.SST_adaptive_ending_ARR_split a"
    try:
        df = pl.read_database(query, conn_str)
        print(f".. Fetched {len(df):,} rows")
        return df
    except Exception as e:
        print(f".. ohho Error: {e}")
        raise

def fetch_arr_bridge(conn_str):
    """Fetch ARR Bridge sheet data"""
    print("\n[3/3] Fetching ARR Bridge...")
    try:
        # Fetch from first table
        query1 = "SELECT * FROM sandbox_tmjs.SST_adaptive_movements a"
        df1 = pl.read_database(query1, conn_str)
        
        # Fetch from second table
        query2 = "SELECT * FROM sandbox_tmjs.SST_adaptive_movements_pwc a"
        df2 = pl.read_database(query2, conn_str)
        
        # Combine both dataframes
        df = pl.concat([df1, df2])
        print(f".. Fetched {len(df):,} rows")
        return df
    except Exception as e:
        print(f".. ohho Error: {e}")
        raise

def create_excel_file(customer_metadata_df, data_sheet_df, arr_bridge_df, output_path):
    """Create Excel file with three sheets"""
    print(f"\nCreating Excel file: {output_path}")
    try:
        # Create a workbook with xlsxwriter
        import xlsxwriter
        
        workbook = xlsxwriter.Workbook(output_path)
        
        print("Writing 'Customer Metadata' sheet...")
        customer_metadata_df.write_excel(workbook=workbook, worksheet='Customer Metadata')
        
        print("Writing 'Data Sheet' sheet...")
        data_sheet_df.write_excel(workbook=workbook, worksheet='Data Sheet')
        
        print("Writing 'ARR Bridge' sheet...")
        arr_bridge_df.write_excel(workbook=workbook, worksheet='ARR Bridge')
        
        workbook.close()
        
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f".. Excel file created ({file_size_mb:.2f} MB)")
    except Exception as e:
        print(f".. ohho Error creating Excel: {e}")
        raise

def main():
    print("="*60)
    print("RDS to Excel Export")
    print("="*60)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Get filename from user input
    if len(sys.argv) > 1:
        file_identifier = sys.argv[1]
    else:
        file_identifier = input("Enter filename identifier (e.g., '261231_1459'): ").strip()
        if not file_identifier:
            file_identifier = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    OUTPUT_FILENAME = f'SST_FLASH_{file_identifier}.xlsx'
    
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
        
        conn_str = get_connection_string()
        
        customer_metadata_df = fetch_customer_metadata(conn_str)
        data_sheet_df = fetch_data_sheet(conn_str)
        arr_bridge_df = fetch_arr_bridge(conn_str)
        
        create_excel_file(customer_metadata_df, data_sheet_df, arr_bridge_df, output_path)
        
        print("\n" + "="*60)
        print("SUCCESS!")
        print("="*60)
        print(f"File: {output_path}")
        print(f"\nRows:")
        print(f"  Customer Metadata: {len(customer_metadata_df):,}")
        print(f"  Data Sheet: {len(data_sheet_df):,}")
        print(f"  ARR Bridge: {len(arr_bridge_df):,}")
        print(f"\nCompleted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Show download command
        print(f"\nTo download this file to your local machine:")
        print(f"Exit EC2 and run this command from your local terminal:\n")
        print(f"scp -i /Users/shoaib.rahman/Documents/_opti/git_repos/creds/id_rsa ec2-user@dw-bastion-prod.dw.optimizely.com:{output_path} /Users/shoaib.rahman/Downloads/sst_adaptive_exports/")
        print("="*60)
        
    except Exception as e:
        print(f"\n.. ohho ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    main()
