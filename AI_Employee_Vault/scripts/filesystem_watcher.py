#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

This is the simplest watcher implementation for the Bronze tier.
It watches a designated "drop folder" and creates action files
when new files are added.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder
"""

import sys
import time
import shutil
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class DropFolderHandler(FileSystemEventHandler):
    """
    Handles file system events in the drop folder.
    """
    
    def __init__(self, vault_path: str, watcher_instance):
        """
        Initialize the handler.
        
        Args:
            vault_path: Path to the Obsidian vault
            watcher_instance: Reference to the FilesystemWatcher instance
        """
        super().__init__()
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.watcher = watcher_instance
        
    def on_created(self, event):
        """
        Handle file creation events.
        
        Args:
            event: FileCreatedEvent from watchdog
        """
        if event.is_directory:
            return
        
        source = Path(event.src_path)
        
        # Skip hidden files and temporary files
        if source.name.startswith('.') or source.suffix == '.tmp':
            return
        
        # Skip if already processed
        if source.name in self.watcher.processed_files:
            return
        
        self.watcher.logger.info(f'New file detected: {source.name}')
        
        try:
            # Copy file to vault
            dest = self.needs_action / f'FILE_{source.name}'
            shutil.copy2(source, dest)
            
            # Create metadata file
            self.create_metadata(source, dest)
            
            # Mark as processed
            self.watcher.processed_files.add(source.name)
            
        except Exception as e:
            self.watcher.logger.error(f'Error processing file: {e}')
    
    def create_metadata(self, source: Path, dest: Path):
        """
        Create a metadata markdown file for the dropped file.
        
        Args:
            source: Original file path
            dest: Destination file path in vault
        """
        meta_path = dest.with_suffix('.md')
        
        content = f'''---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size} bytes
dropped: {datetime.now().isoformat()}
status: pending
---

# File Drop for Processing

## Source File
- **Name:** {source.name}
- **Size:** {source.stat().st_size} bytes
- **Dropped:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Copied to:** {dest.name}

## Suggested Actions
- [ ] Review file contents
- [ ] Determine required action
- [ ] Process and move to /Done when complete

## Notes
Add your notes here...

---
*Created by Filesystem Watcher*
'''
        
        meta_path.write_text(content)
        self.watcher.logger.info(f'Created metadata file: {meta_path.name}')


class FilesystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files using watchdog.
    """
    
    def __init__(self, vault_path: str, drop_folder: str = None, check_interval: int = 1):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_folder: Path to the drop folder (default: vault/Inbox/Drop)
            check_interval: Check interval in seconds (default: 1 for responsive UI)
        """
        super().__init__(vault_path, check_interval)
        
        # Set up drop folder
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.inbox / 'Drop'
        
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files by name
        self.processed_files = set()
        
        self.observer = None
    
    def check_for_updates(self) -> list:
        """
        This method is not used in the watchdog-based implementation.
        Watchdog handles event-driven detection.
        
        Returns:
            Empty list (watchdog handles events directly)
        """
        return []
    
    def create_action_file(self, item) -> Path:
        """
        This method is not used in the watchdog-based implementation.
        Action files are created by DropFolderHandler.
        
        Args:
            item: Not used
            
        Returns:
            None
        """
        pass
    
    def run(self):
        """
        Start the watchdog observer and run the main loop.
        """
        self.logger.info(f'Starting FilesystemWatcher')
        self.logger.info(f'Watching drop folder: {self.drop_folder}')
        
        # Set up the observer
        event_handler = DropFolderHandler(str(self.vault_path), self)
        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        self.observer.start()
        
        self.logger.info('FilesystemWatcher started. Waiting for files...')
        self.logger.info(f'Drop files into: {self.drop_folder}')
        
        # Keep running until interrupted
        try:
            while True:
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """
        Stop the watchdog observer.
        """
        if self.observer:
            self.observer.stop()
            self.observer.join()
        self.logger.info('FilesystemWatcher stopped')


def main():
    """
    Main entry point for the filesystem watcher.
    """
    if len(sys.argv) < 2:
        print("Usage: python filesystem_watcher.py <vault_path> [drop_folder]")
        print("\nExample:")
        print("  python filesystem_watcher.py /path/to/AI_Employee_Vault")
        print("  python filesystem_watcher.py /path/to/vault /path/to/drop_folder")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    drop_folder = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Validate vault path
    if not Path(vault_path).exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    watcher = FilesystemWatcher(vault_path, drop_folder)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nStopping watcher...")
        watcher.stop()


if __name__ == "__main__":
    main()
