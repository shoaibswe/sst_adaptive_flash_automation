#!/bin/bash
# Master script to run all SST automation steps sequentially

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

# Function to send notification
send_notification() {
    local subject=$1
    local body=$2
    local status=$3  # SUCCESS or FAILURE
    
    # Use Python script to send notification via ntfy.sh 
    python send_email.py "$subject" "$body" "$status" 2>/dev/null || {
        log_print "Warning: Notification failed" "$YELLOW"
    }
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
        
        # Send success notification
        local notification_subject="[SUCCESS] SST Automation: $script_name"
        local notification_body="Script: $script_name $script_args
Status: SUCCESS
Completed at: $(date)
Server: $(hostname)

Log file: $LOG_FILE"
        send_notification "$notification_subject" "$notification_body" "SUCCESS"
        
        return 0
    else
        log_print "\nERROR: $script_name failed with exit code $exit_code" "$RED"
        log_print "Check $LOG_FILE for details" "$RED"
        
        # Send failure notification with log excerpt
        local notification_subject="[FAILURE] SST Automation: $script_name"
        local notification_body="Script: $script_name $script_args
Status: FAILED
Exit Code: $exit_code
Failed at: $(date)
Server: $(hostname)

Log file: $LOG_FILE

Last 50 lines of log:
$(tail -50 "$LOG_FILE")"
        send_notification "$notification_subject" "$notification_body" "FAILURE"
        
        exit 1
    fi
}

# Main execution starts here
log_print "========================================" "$GREEN"
log_print "SST Automation Pipeline Started" "$GREEN"
log_print "$(date)" "$GREEN"
log_print "========================================" "$GREEN"

# Send pipeline start notification
send_notification "[STARTED] SST Automation Pipeline" "Pipeline execution started at: $(date)
Server: $(hostname)
Log file: $LOG_FILE" "SUCCESS"

# Step 1: Change to automation_scripts directory
log_print "\n[Step 1/6] Changing to automation_scripts directory..." "$YELLOW"
cd /home/ec2-user/automation_scripts || {
    log_print "ERROR: Failed to change to automation_scripts directory" "$RED"
    send_notification "[FAILURE] SST Automation: Step 1 - Change Directory" "Failed to change to automation_scripts directory
Failed at: $(date)
Server: $(hostname)" "FAILURE"
    exit 1
}
log_print "Current directory: $(pwd)" "$GREEN"
send_notification "[SUCCESS] SST Automation: Step 1 - Change Directory" "Successfully changed to: $(pwd)
Completed at: $(date)
Server: $(hostname)" "SUCCESS"

# Step 2: Remove all Excel files from outputs folder
log_print "\n[Step 2/6] Removing old Excel files from outputs folder..." "$YELLOW"
if [ -d "outputs" ]; then
    excel_count=$(find outputs -name "*.xlsx" -type f 2>/dev/null | wc -l)
    if [ "$excel_count" -gt 0 ]; then
        rm -f outputs/*.xlsx
        log_print "Removed $excel_count Excel file(s)" "$GREEN"
        send_notification "[SUCCESS] SST Automation: Step 2 - Clean Excel Files" "Removed $excel_count Excel file(s) from outputs folder
Completed at: $(date)
Server: $(hostname)" "SUCCESS"
    else
        log_print "No Excel files to remove" "$GREEN"
        send_notification "[SUCCESS] SST Automation: Step 2 - Clean Excel Files" "No Excel files to remove
Completed at: $(date)
Server: $(hostname)" "SUCCESS"
    fi
else
    log_print "Outputs directory does not exist yet" "$YELLOW"
    send_notification "[SUCCESS] SST Automation: Step 2 - Clean Excel Files" "Outputs directory does not exist yet (will be created)
Completed at: $(date)
Server: $(hostname)" "SUCCESS"
fi

# Step 3: Activate Python virtual environment
log_print "\n[Step 3/6] Activating Python virtual environment..." "$YELLOW"
if [ -f "automation_venv/bin/activate" ]; then
    source automation_venv/bin/activate
    log_print "Virtual environment activated" "$GREEN"
    log_print "Python: $(which python)" "$GREEN"
    send_notification "[SUCCESS] SST Automation: Step 3 - Activate Virtual Environment" "Virtual environment activated successfully
Python: $(which python)
Python version: $(python --version 2>&1)
Completed at: $(date)
Server: $(hostname)" "SUCCESS"
else
    log_print "ERROR: Virtual environment not found at automation_venv/bin/activate" "$RED"
    send_notification "[FAILURE] SST Automation: Step 3 - Activate Virtual Environment" "Virtual environment not found at automation_venv/bin/activate
Failed at: $(date)
Server: $(hostname)" "FAILURE"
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
excel_files_list=""
if [ -d "outputs" ]; then
    excel_files=$(find outputs -name "*.xlsx" -type f 2>/dev/null)
    if [ -n "$excel_files" ]; then
        log_print "\nGenerated Excel files:" "$GREEN"
        echo "$excel_files" | while read -r file; do
            log_print "  - $file" "$GREEN"
        done
        excel_files_list="$excel_files"
        
        # Show download instructions
        log_print "\n========================================" "$YELLOW"
        log_print "To download Excel file to your local machine:" "$YELLOW"
        log_print "========================================" "$YELLOW"
        log_print "Exit EC2 and run this command from your local terminal:\n" "$NC"
        log_print "scp -i /Users/shoaib.rahman/Documents/_opti/git_repos/creds/id_rsa ec2-user@dw-host-prod.dw.company.com:/home/ec2-user/automation_scripts/outputs/SST_FLASH_${MIGRATION_PARAM}.xlsx /Users/shoaib.rahman/Downloads/sst_adaptive_exports/" "$NC"
        log_print "\n========================================" "$YELLOW"
    fi
fi

# Send final success notification with complete summary
send_notification "[COMPLETED] SST Automation Pipeline - All Steps Successful" "SST Automation Pipeline completed successfully!

Pipeline started: $LOG_FILE
Completed at: $(date)
Server: $(hostname)

Generated Files:
$excel_files_list

Download Command:
scp -i /Users/shoaib.rahman/Documents/_opti/git_repos/creds/id_rsa ec2-user@dw-host-prod.dw.company.com:/home/ec2-user/automation_scripts/outputs/SST_FLASH_${MIGRATION_PARAM}.xlsx /Users/shoaib.rahman/Downloads/sst_adaptive_exports/

Migration Parameter: $MIGRATION_PARAM
Log File: $LOG_FILE" "SUCCESS"
