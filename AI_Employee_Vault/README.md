# AI Employee Vault - Bronze Tier

Personal AI Employee implementation using Qwen Code and Obsidian. This vault serves as the memory and dashboard for your autonomous AI agent.

## Quick Start

### Prerequisites

Ensure you have the following installed:

| Software | Version | Purpose |
|----------|---------|---------|
| [Qwen Code](https://github.com/anthropics/qwen-code) | Latest | AI reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base & dashboard |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |
| [Node.js](https://nodejs.org/) | v24+ LTS | MCP servers (for future tiers) |

### Setup Steps

1. **Open this vault in Obsidian**
   ```
   File → Open Folder → Select AI_Employee_Vault
   ```

2. **Install Python dependencies**
   ```bash
   pip install watchdog
   ```

3. **Verify Qwen Code is installed**
   ```bash
   qwen --version
   ```

4. **Review key files**
   - `Dashboard.md` - Your main overview
   - `Company_Handbook.md` - Rules and operating principles
   - `Business_Goals.md` - Your objectives and metrics

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Main status overview
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives and metrics
├── Inbox/
│   └── Drop/                 # Drop files here for processing
├── Needs_Action/             # Items awaiting processing
├── Plans/                    # Task plans created by Qwen
├── Pending_Approval/         # Awaiting human decision
├── Approved/                 # Approved for action
├── Rejected/                 # Declined actions
├── Done/                     # Completed items
├── Logs/                     # Audit logs
├── Accounting/               # Financial records
├── Briefings/                # CEO briefings
├── Invoices/                 # Generated invoices
└── scripts/                  # Automation scripts
    ├── base_watcher.py       # Base watcher class
    ├── filesystem_watcher.py # File system watcher
    └── orchestrator.py       # Main orchestrator
```

## Running the AI Employee

### Option 1: Manual Processing

Process items manually with Qwen Code:

```bash
cd AI_Employee_Vault
qwen "Process all files in Needs_Action folder"
```

### Option 2: Using the Orchestrator

Run the orchestrator once:

```bash
python scripts/orchestrator.py /path/to/AI_Employee_Vault
```

Run continuously (checks every 60 seconds):

```bash
python scripts/orchestrator.py /path/to/AI_Employee_Vault --continuous
```

### Option 3: Start the File System Watcher

Start the watcher to monitor the drop folder:

```bash
python scripts/filesystem_watcher.py /path/to/AI_Employee_Vault
```

Then drop files into `Inbox/Drop/` folder and they'll be automatically processed.

## Workflow

### 1. Input Detection

Files enter the system via:
- **Drop folder**: Place files in `Inbox/Drop/` (Watcher auto-detects)
- **Manual creation**: Create `.md` files directly in `Needs_Action/`

### 2. Processing

The orchestrator triggers Qwen Code to:
- Read files in `Needs_Action/`
- Create plans in `Plans/`
- Execute actions or request approval

### 3. Human-in-the-Loop

For actions requiring approval:
- Check `Pending_Approval/` folder
- Review the request
- Move to `Approved/` to proceed or `Rejected/` to decline

### 4. Completion

- Completed tasks move to `Done/`
- Dashboard is updated automatically
- Logs are written to `Logs/`

## Example: Process a File Drop

1. **Drop a file**
   ```bash
   cp document.pdf AI_Employee_Vault/Inbox/Drop/
   ```

2. **Watcher creates action file**
   - Metadata file created in `Needs_Action/FILE_document.pdf.md`

3. **Orchestrator processes**
   ```bash
   python scripts/orchestrator.py /path/to/AI_Employee_Vault
   ```

4. **Qwen creates plan and executes**
   - Plan created in `Plans/`
   - File reviewed and processed
   - Results in `Done/`

## Configuration

### Environment Variables (Optional)

Create a `.env` file for sensitive data:

```bash
# .env (NEVER commit this file)
DRY_RUN=true
LOG_LEVEL=INFO
```

### Schedule with Task Scheduler (Windows)

Run orchestrator every hour:

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily, repeat every 1 hour
4. Action: Start a program
   - Program: `python.exe`
   - Arguments: `scripts/orchestrator.py C:\path\to\AI_Employee_Vault`

### Schedule with cron (Mac/Linux)

Edit crontab:
```bash
crontab -e
```

Add line to run every hour:
```
0 * * * * /usr/bin/python3 /path/to/orchestrator.py /path/to/AI_Employee_Vault
```

## Troubleshooting

### Qwen Code not found

```bash
# Install Qwen Code
npm install -g @anthropic/qwen-code

# Verify installation
qwen --version
```

### Watcher not detecting files

1. Check the drop folder path
2. Ensure file extensions are not `.tmp` or hidden
3. Check logs in `Logs/watcher_filesystemwatcher.log`

### Orchestrator errors

1. Check `Logs/orchestrator.log` for details
2. Ensure vault path is correct
3. Verify folder permissions

## Bronze Tier Checklist

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md
- [x] One working Watcher script (File System Watcher)
- [x] Qwen Code reading from and writing to the vault
- [x] Basic folder structure: /Inbox, /Needs_Action, /Done
- [x] Agent Skill implemented (process-needs-action.md)

## Next Steps (Silver Tier)

After mastering Bronze tier, consider:
- Gmail Watcher integration
- WhatsApp Watcher with Playwright
- MCP server for email sending
- Human-in-the-loop approval workflow
- Scheduled operations with cron/Task Scheduler

## Security Notes

- **Never commit `.env` files** with credentials
- **Review all approvals** before moving to Approved folder
- **Check logs regularly** for unusual activity
- **Keep vault backed up** via Git or cloud sync

## Resources

- [Main Hackathon Documentation](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code Documentation](https://github.com/anthropics/qwen-code)
- [Obsidian Help](https://help.obsidian.md/)
- [Watchdog Documentation](https://pypi.org/project/watchdog/)

---

*AI Employee v0.1 - Bronze Tier*
*Created: 2026-03-14*
