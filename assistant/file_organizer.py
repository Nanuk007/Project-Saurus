"""
Automatic file organizer for downloads and desktop.
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List
from datetime import datetime


# Default file type mappings
FILE_TYPES = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx'],
    'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
    'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a', '.wma'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
    'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.h', '.json', '.xml', '.sql'],
    'Executables': ['.exe', '.msi', '.bat', '.sh', '.app', '.deb', '.rpm'],
    'Other': []  # Catch-all for unknown types
}


class FileOrganizer:
    def __init__(self, base_path: str, file_types: Dict[str, List[str]] = None):
        self.base_path = Path(base_path)
        self.file_types = file_types or FILE_TYPES
        
    def get_file_category(self, file_path: Path) -> str:
        """Determine the category of a file based on its extension."""
        ext = file_path.suffix.lower()
        
        for category, extensions in self.file_types.items():
            if ext in extensions:
                return category
        
        return 'Other'
        
    def organize(self, dry_run: bool = False) -> Dict[str, List[str]]:
        """
        Organize files in the base directory into category folders.
        
        Args:
            dry_run: If True, only show what would be done without moving files
        
        Returns:
            Dictionary mapping categories to lists of moved files
        """
        if not self.base_path.exists():
            print(f"❌ Directory not found: {self.base_path}")
            return {}
        
        moved_files = {}
        
        # Get all files in base directory (not subdirectories)
        files = [f for f in self.base_path.iterdir() if f.is_file()]
        
        for file_path in files:
            category = self.get_file_category(file_path)
            
            # Create category folder if it doesn't exist
            category_path = self.base_path / category
            
            if not dry_run and not category_path.exists():
                category_path.mkdir(parents=True, exist_ok=True)
            
            # Determine destination path
            dest_path = category_path / file_path.name
            
            # Handle name conflicts
            if dest_path.exists():
                stem = file_path.stem
                suffix = file_path.suffix
                counter = 1
                while dest_path.exists():
                    dest_path = category_path / f"{stem}_{counter}{suffix}"
                    counter += 1
            
            # Move or simulate move
            if dry_run:
                print(f"Would move: {file_path.name} → {category}/{dest_path.name}")
            else:
                shutil.move(str(file_path), str(dest_path))
                print(f"Moved: {file_path.name} → {category}/{dest_path.name}")
            
            # Track moved files
            if category not in moved_files:
                moved_files[category] = []
            moved_files[category].append(file_path.name)
        
        return moved_files
        
    def clean_empty_folders(self, dry_run: bool = False):
        """Remove empty category folders."""
        for category_name in self.file_types.keys():
            category_path = self.base_path / category_name
            if category_path.exists() and category_path.is_dir():
                if not any(category_path.iterdir()):
                    if dry_run:
                        print(f"Would remove empty folder: {category_name}")
                    else:
                        category_path.rmdir()
                        print(f"Removed empty folder: {category_name}")


def organize_downloads(dry_run: bool = True) -> Dict[str, List[str]]:
    """
    Organize the user's Downloads folder.
    
    Args:
        dry_run: If True, only show what would be done
    
    Returns:
        Dictionary of moved files by category
    """
    downloads_path = Path.home() / "Downloads"
    organizer = FileOrganizer(downloads_path)
    return organizer.organize(dry_run=dry_run)


def organize_desktop(dry_run: bool = True) -> Dict[str, List[str]]:
    """
    Organize the user's Desktop.
    
    Args:
        dry_run: If True, only show what would be done
    
    Returns:
        Dictionary of moved files by category
    """
    desktop_path = Path.home() / "Desktop"
    organizer = FileOrganizer(desktop_path)
    return organizer.organize(dry_run=dry_run)


if __name__ == "__main__":
    # Test with dry run
    print("=== Downloads Folder Organization (DRY RUN) ===")
    result = organize_downloads(dry_run=True)
    
    print("\n=== Summary ===")
    for category, files in result.items():
        print(f"{category}: {len(files)} files")
    
    # Uncomment to actually organize:
    # organize_downloads(dry_run=False)
