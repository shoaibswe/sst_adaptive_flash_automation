# SST Automation Pipeline - Usage Guide

## Overview
This pipeline automates the complete SST data processing workflow with error handling and logging.

## What It Does (Sequential Steps)

1. **Changes to automation_scripts directory** (`/home/ec2-user/automation_scripts`)
2. **Removes old Excel files** from `outputs/` folder
3. **Activates Python environment** (bash: automation_venv | python: current env)
4. **Runs `sst_run_bridge_script.py`** - Bridge script execution
5. **Runs `sst_gen_locked_tbl_and_adaptive_export_sp.py`** - Generates locked tables and adaptive exports
6. **Runs `sst_flash_file_excel_export.py`** - Creates Excel file with migration_param

## How It Works

### Error Handling
- Each script MUST complete successfully before the next one runs
- If any script fails, the pipeline stops immediately
- Exit code is checked: 0 = success, anything else = failure
- Error messages show which script failed and the exit code

### Logging
- All logs saved to `logs/log_YYYYMMDD_HHMMSS.log`
- Real-time output displayed on screen
- Everything captured: stdout, stderr, timestamps
- Color-coded output (Yellow=steps, Green=success, Red=errors)

### Migration Parameter
- Auto-generated as current UTC time in format `YYMMDD_HHMM`
- Example: `251207_1430` (Dec 7, 2025, 14:30 UTC)
- Used for locked table names and Excel filename
- Same parameter shared between step 5 and step 6

## Usage

### Option 1: Bash Script (Recommended for EC2)
```bash
# In screen session
screen -S sst_automation

# Make executable (first time only)
chmod +x run_all_sst_automation.sh

# Run
./run_all_sst_automation.sh

# Detach from screen: Ctrl+A then D
# Reattach later: screen -r sst_automation
```

### Option 2: Python Script
```bash
# In screen session
screen -S sst_automation

# Run
python run_all_sst_automation.py

# Detach from screen: Ctrl+A then D
# Reattach later: screen -r sst_automation
```

## Example Output

```
========================================
SST Automation Pipeline Started
Sat Dec 7 14:30:00 UTC 2025
========================================

[Step 1/6] Changing to automation_scripts directory...
Current directory: /home/ec2-user/automation_scripts

[Step 2/6] Removing old Excel files from outputs folder...
Removed 2 Excel file(s)

[Step 3/6] Activating Python virtual environment...
Virtual environment activated
Python: /home/ec2-user/automation_scripts/automation_venv/bin/python

[Step 4/6] Running bridge script...
========================================
Running: sst_run_bridge_script.py 
Started at: Sat Dec 7 14:30:05 UTC 2025
========================================
... (script output) ...

SUCCESS: sst_run_bridge_script.py completed successfully

[Step 5/6] Running locked tables and adaptive export script...
Generated migration_param: 251207_1430
========================================
Running: sst_gen_locked_tbl_and_adaptive_export_sp.py
Started at: Sat Dec 7 14:32:10 UTC 2025
========================================
... (script output) ...

SUCCESS: sst_gen_locked_tbl_and_adaptive_export_sp.py completed successfully

[Step 6/6] Running Excel export script...
========================================
Running: sst_flash_file_excel_export.py 251207_1430
Started at: Sat Dec 7 14:45:20 UTC 2025
========================================
... (script output) ...

SUCCESS: sst_flash_file_excel_export.py completed successfully

========================================
ALL STEPS COMPLETED SUCCESSFULLY
Completed at: Sat Dec 7 14:50:30 UTC 2025
Log file: logs/log_20251207_143000.log
========================================

Generated Excel files:
  - outputs/SST_FLASH_251207_1430.xlsx
```

## Troubleshooting

### If Step 4 fails
- Check database connectivity
- Verify `.env` file has correct credentials
- Review `logs/log_*.log` for error details

### If Step 5 fails
- Check if locked tables can be created
- Verify database permissions
- Check date calculation logic

### If Step 6 fails
- Verify migration_param is correct
- Check if outputs directory exists
- Verify required Python packages installed

### Common Issues
1. **Virtual environment not found** (bash only)
   - Ensure `automation_venv` exists at `/home/ec2-user/automation_scripts/automation_venv`
   - Create with: `python -m venv automation_venv`

2. **Permission denied**
   - Make bash script executable: `chmod +x run_all_sst_automation.sh`

3. **Script not found**
   - Ensure all scripts in `/home/ec2-user/automation_scripts/`
   - Check filenames match exactly

## Files Generated
- **Logs**: `logs/log_YYYYMMDD_HHMMSS.log`
- **Excel**: `outputs/SST_FLASH_YYMMDD_HHMM.xlsx`

## Important Notes
- Always run in screen session for long-running processes
- Logs directory created automatically if doesn't exist
- Each run creates new timestamped log file
- Old Excel files removed before new generation
- All times in UTC for consistency
