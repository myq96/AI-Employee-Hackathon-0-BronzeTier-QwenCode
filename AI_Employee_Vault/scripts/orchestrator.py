#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Master process for the AI Employee system.

The orchestrator:
1. Monitors the Needs_Action folder for new items
2. Triggers Qwen Code to process pending items
3. Updates the Dashboard with current status
4. Manages the overall workflow

Usage:
    python orchestrator.py /path/to/vault
"""

import sys
import subprocess
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.done = self.vault_path / 'Done'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        for directory in [self.needs_action, self.plans, self.done, 
                          self.pending_approval, self.approved, self.logs]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger('Orchestrator')
        self.logger.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        log_file = self.logs / 'orchestrator.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Track processed files
        self.processed_files = set()
    
    def get_pending_items(self) -> List[Path]:
        """
        Get list of pending items in Needs_Action folder.
        
        Returns:
            List of Path objects for pending .md files
        """
        pending = []
        for file in self.needs_action.glob('*.md'):
            if file.name not in self.processed_files:
                pending.append(file)
        return pending
    
    def get_approved_items(self) -> List[Path]:
        """
        Get list of approved items ready for action.
        
        Returns:
            List of Path objects for approved .md files
        """
        return list(self.approved.glob('*.md'))
    
    def update_dashboard(self, pending_count: int, approved_count: int, 
                        completed_today: int = 0):
        """
        Update the Dashboard.md with current status.
        
        Args:
            pending_count: Number of items in Needs_Action
            approved_count: Number of items in Approved
            completed_today: Number of tasks completed today
        """
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return

        content = self.dashboard.read_text(encoding='utf-8')

        # Update timestamp
        content = content.replace(
            'last_updated: 2026-03-14T00:00:00Z',
            f'last_updated: {datetime.now().isoformat()}Z'
        )

        # Update pending tasks count
        status_line = '✅ Clear' if pending_count == 0 else f'⚠️ {pending_count} pending'
        content = content.replace(
            '| Pending Tasks | 0 | ✅ Clear |',
            f'| Pending Tasks | {pending_count} | {status_line} |'
        )

        # Update awaiting approval count
        approval_status = '✅ Clear' if approved_count == 0 else f'⏳ {approved_count} awaiting'
        content = content.replace(
            '| Awaiting Approval | 0 | ✅ Clear |',
            f'| Awaiting Approval | {approved_count} | {approval_status} |'
        )

        # Write updated dashboard
        self.dashboard.write_text(content, encoding='utf-8')
        self.logger.info(f'Dashboard updated: {pending_count} pending, {approved_count} approved')

    def trigger_qwen(self, prompt: str) -> bool:
        """
        Trigger Qwen Code to process items.

        Args:
            prompt: The prompt to give Qwen Code

        Returns:
            True if successful, False otherwise
        """
        self.logger.info('Triggering Qwen Code...')

        try:
            # Build the qwen command with -y flag for automatic tool approval
            # Qwen uses positional prompt, -y enables YOLO mode for auto-approval
            cmd = f'qwen -y "{prompt}"'

            # Run qwen code in the vault directory
            result = subprocess.run(
                cmd,
                shell=True,  # Use shell to find qwen in PATH
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
                encoding='utf-8',
                cwd=str(self.vault_path)  # Change to vault directory
            )

            if result.returncode == 0:
                self.logger.info('Qwen Code completed successfully')
                return True
            else:
                self.logger.error(f'Qwen Code error: {result.stderr}')
                return False

        except subprocess.TimeoutExpired:
            self.logger.error('Qwen Code timed out')
            return False
        except FileNotFoundError:
            self.logger.error('Qwen Code not found. Make sure it is installed.')
            return False
        except Exception as e:
            self.logger.error(f'Error triggering Qwen Code: {e}')
            return False
    
    def process_needs_action(self):
        """
        Process all items in Needs_Action folder.
        """
        pending = self.get_pending_items()

        if not pending:
            self.logger.debug('No pending items to process')
            return

        self.logger.info(f'Found {len(pending)} pending item(s)')

        # Build prompt for Qwen
        files = ', '.join([f.name for f in pending])
        prompt = f"""Process the following files in Needs_Action: {files}

For each file:
1. Read and understand the content
2. Create a Plan.md in the Plans folder with clear steps
3. Execute any actions that don't require approval
4. Create approval requests in Pending_Approval for sensitive actions
5. Move completed items to Done

Follow the Company_Handbook.md rules at all times.
Update the Dashboard.md after processing.
"""

        # Trigger Qwen
        success = self.trigger_qwen(prompt)

        if success:
            # Mark files as processed
            for file in pending:
                self.processed_files.add(file.name)
    
    def process_approved(self):
        """
        Process approved items that are ready for action.
        """
        approved = self.get_approved_items()

        if not approved:
            return

        self.logger.info(f'Found {len(approved)} approved item(s) for action')

        # Build prompt for Qwen
        files = ', '.join([f.name for f in approved])
        prompt = f"""Process the following approved files: {files}

These files have been approved by the human operator.
Execute the requested actions and move files to Done when complete.
Log all actions taken.
"""

        # Trigger Qwen
        success = self.trigger_qwen(prompt)

        if success:
            # Move approved files to Done
            for file in approved:
                dest = self.done / file.name
                file.rename(dest)
                self.logger.info(f'Moved {file.name} to Done')
    
    def log_event(self, event_type: str, details: dict):
        """
        Log an event to the daily log file.
        
        Args:
            event_type: Type of event
            details: Event details dictionary
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'component': 'orchestrator',
            'event_type': event_type,
            'details': details
        }
        
        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def run_once(self):
        """
        Run a single orchestration cycle.
        """
        self.logger.debug('Starting orchestration cycle')
        
        # Process needs action
        self.process_needs_action()
        
        # Process approved items
        self.process_approved()
        
        # Update dashboard
        pending_count = len(self.get_pending_items())
        approved_count = len(self.get_approved_items())
        self.update_dashboard(pending_count, approved_count)
        
        self.log_event('cycle_complete', {
            'pending': pending_count,
            'approved': approved_count
        })
    
    def run_continuous(self, interval: int = 60):
        """
        Run the orchestrator continuously.
        
        Args:
            interval: Seconds between cycles (default: 60)
        """
        import time
        
        self.logger.info(f'Starting continuous orchestration (interval: {interval}s)')
        
        try:
            while True:
                self.run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')


def main():
    """
    Main entry point.
    """
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <vault_path> [--continuous]")
        print("\nExample:")
        print("  python orchestrator.py /path/to/AI_Employee_Vault")
        print("  python orchestrator.py /path/to/vault --continuous")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    continuous = '--continuous' in sys.argv
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    orchestrator = Orchestrator(vault_path)
    
    if continuous:
        orchestrator.run_continuous()
    else:
        orchestrator.run_once()


if __name__ == "__main__":
    main()
