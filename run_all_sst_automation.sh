#!/bin/bash

# Master script to run all SST automation steps sequentially
# Usage: Run inside screen session in EC2
# ./run_all_sst_automation.sh

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create logs directory if it doesn't exist
mkdir -p logs

# Log file with timestamp in logs directory
LOG_FILE="logs/log_$(date +%Y%m%d_%H%M%S).log"

# Function to log and print
log_print() {
    echo -e "${2:-$NC}$1${NC}" | tee -a "$LOG_FILE"
}

# Function to run Python script and check success
run_python_script() {
    local script_name=$1
    local script_args=$2
    
    log_print "\n========================================" "$YELLOW"
    log_print "Running: $script_name $script_args" "$YELLOW"
    log_print "Started at: $(date)" "$YELLOW"
    log_print "========================================" "$YELLOW"
    
    # Run python script and capture exit code
    python "$script_name" $script_args 2>&1 | tee -a "$LOG_FILE"
    local exit_code=${PIPESTATUS[0]}
    
    if [ $exit_code -eq 0 ]; then
        log_print "\nSUCCESS: $script_name completed successfully" "$GREEN"
        return 0
    else
        log_print "\nERROR: $script_name failed with exit code $exit_code" "$RED"
        log_print "Check $LOG_FILE for details" "$RED"
        exit 1
    fi
}

# Main execution starts here
log_print "========================================" "$GREEN"
log_print "SST Automation Pipeline Started" "$GREEN"
log_print "$(date)" "$GREEN"
log_print "========================================" "$GREEN"

# Step 1: Change to automation_scripts directory
log_print "\n[Step 1/6] Changing to automation_scripts directory..." "$YELLOW"
cd /home/ec2-user/automation_scripts || {
    log_print "ERROR: Failed to change to automation_scripts directory" "$RED"
    exit 1
}
log_print "Current directory: $(pwd)" "$GREEN"

# Step 2: Remove all Excel files from outputs folder
log_print "\n[Step 2/6] Removing old Excel files from outputs folder..." "$YELLOW"
if [ -d "outputs" ]; then
    excel_count=$(find outputs -name "*.xlsx" -type f 2>/dev/null | wc -l)
    if [ "$excel_count" -gt 0 ]; then
        rm -f outputs/*.xlsx
        log_print "Removed $excel_count Excel file(s)" "$GREEN"
    else
        log_print "No Excel files to remove" "$GREEN"
    fi
else
    log_print "Outputs directory does not exist yet" "$YELLOW"
fi

# Step 3: Activate Python virtual environment
log_print "\n[Step 3/6] Activating Python virtual environment..." "$YELLOW"
if [ -f "automation_venv/bin/activate" ]; then
    source automation_venv/bin/activate
    log_print "Virtual environment activated" "$GREEN"
    log_print "Python: $(which python)" "$GREEN"
else
    log_print "ERROR: Virtual environment not found at automation_venv/bin/activate" "$RED"
    exit 1
fi

# Step 4: Run sst_run_bridge_script.py
log_print "\n[Step 4/6] Running bridge script..." "$YELLOW"
run_python_script "sst_run_bridge_script.py"

# Step 5: Run sst_gen_locked_tbl_and_adaptive_export_sp.py and capture migration_param
log_print "\n[Step 5/6] Running locked tables and adaptive export script..." "$YELLOW"
# Run the script and capture the migration_param from output
MIGRATION_PARAM=$(date -u +%y%m%d_%H%M)
log_print "Generated migration_param: $MIGRATION_PARAM" "$GREEN"
run_python_script "sst_gen_locked_tbl_and_adaptive_export_sp.py"

# Step 6: Run sst_flash_file_excel_export.py with migration_param
log_print "\n[Step 6/6] Running Excel export script..." "$YELLOW"
run_python_script "sst_flash_file_excel_export.py" "$MIGRATION_PARAM"

# Final summary
log_print "\n========================================" "$GREEN"
log_print "ALL STEPS COMPLETED SUCCESSFULLY" "$GREEN"
log_print "Completed at: $(date)" "$GREEN"
log_print "Log file: $LOG_FILE" "$GREEN"
log_print "========================================" "$GREEN"

# List generated Excel files
if [ -d "outputs" ]; then
    excel_files=$(find outputs -name "*.xlsx" -type f 2>/dev/null)
    if [ -n "$excel_files" ]; then
        log_print "\nGenerated Excel files:" "$GREEN"
        echo "$excel_files" | while read -r file; do
            log_print "  - $file" "$GREEN"
        done
        
        # Show download instructions
        log_print "\n========================================" "$YELLOW"
        log_print "To download Excel file to your local machine:" "$YELLOW"
        log_print "========================================" "$YELLOW"
        log_print "Exit EC2 and run this command from your local terminal:\n" "$NC"
        log_print "scp -i /Users/shoaib.rahman/Documents/_opti/git_repos/creds/id_rsa ec2-user@dw-bastion-prod.dw.optimizely.com:/home/ec2-user/automation_scripts/outputs/SST_FLASH_${MIGRATION_PARAM}.xlsx /Users/shoaib.rahman/Downloads/sst_adaptive_exports/" "$NC"
        log_print "\n========================================" "$YELLOW"
    fi
fi
