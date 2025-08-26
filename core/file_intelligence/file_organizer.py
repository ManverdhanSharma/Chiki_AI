# core/file_intelligence/file_organizer.py - Extra Safe Version
import os
import shutil
from pathlib import Path
import logging
from config import WATCH_FOLDERS, AI_NAME

class FileOrganizer:
    """Extra Safe File Organizer - Only works in Downloads"""
    
    def __init__(self):
        self.logger = logging.getLogger('file_organizer')
        
        # File type categories
        self.file_categories = {
            'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'],
            'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico'],
            'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
            'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'],
            'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
            'Executables': ['.exe', '.msi', '.deb', '.rpm', '.dmg'],
            'Spreadsheets': ['.xls', '.xlsx', '.csv', '.ods'],
            'Presentations': ['.ppt', '.pptx', '.odp'],
            'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.php']
        }
        
        # Safety check - only allow Downloads folder
        self.safe_folders = [str(Path.home() / "Downloads")]
    
    def is_safe_folder(self, folder_path):
        """Check if folder is safe to organize"""
        folder_path = str(Path(folder_path).resolve())
        for safe_folder in self.safe_folders:
            if folder_path.startswith(safe_folder):
                return True
        return False
    
    def organize_file(self, file_path):
        """Organize a single file - ONLY in Downloads folder"""
        try:
            file_path = Path(file_path)
            
            # SAFETY CHECK - only work in Downloads
            if not self.is_safe_folder(str(file_path.parent)):
                print(f"🛡️ SAFETY: Skipping file outside Downloads folder: {file_path}")
                return
            
            if not file_path.exists():
                return
            
            # Skip system files and hidden files
            if file_path.name.startswith('.') or file_path.name.startswith('~'):
                print(f"⚠️ Skipping system file: {file_path.name}")
                return
            
            # Get file extension
            extension = file_path.suffix.lower()
            
            # Find category
            category = self.get_file_category(extension)
            
            # Create organized folder structure ONLY in Downloads
            base_folder = file_path.parent
            organized_folder = base_folder / f"CHIKI_Organized"
            category_folder = organized_folder / category
            
            # Create directories if they don't exist
            category_folder.mkdir(parents=True, exist_ok=True)
            
            # Move file
            new_path = category_folder / file_path.name
            
            # Handle duplicate names
            counter = 1
            while new_path.exists():
                name_part = file_path.stem
                extension_part = file_path.suffix
                new_name = f"{name_part}_{counter}{extension_part}"
                new_path = category_folder / new_name
                counter += 1
            
            # COPY first, then delete original (safer than move)
            shutil.copy2(str(file_path), str(new_path))
            os.remove(str(file_path))
            
            print(f"📁 {AI_NAME} organized: {file_path.name} → CHIKI_Organized/{category}/{new_path.name}")
            self.logger.info(f"File organized: {file_path.name} to {category}")
            
        except Exception as e:
            self.logger.error(f"Error organizing file {file_path}: {e}")
            print(f"❌ Error organizing {file_path.name}: {e}")
    
    def get_file_category(self, extension):
        """Determine file category based on extension"""
        for category, extensions in self.file_categories.items():
            if extension in extensions:
                return category
        return 'Others'
    
    def organize_existing_files(self, folder_path=None):
        """Organize existing files - ONLY in Downloads"""
        if folder_path is None:
            folder_path = str(Path.home() / "Downloads")
        
        # SAFETY CHECK
        if not self.is_safe_folder(folder_path):
            print(f"🛡️ SAFETY: Can only organize files in Downloads folder!")
            print(f"🛡️ Attempted path: {folder_path}")
            print(f"🛡️ Safe path: {Path.home() / 'Downloads'}")
            return
        
        try:
            folder = Path(folder_path)
            if not folder.exists():
                print(f"❌ Folder not found: {folder_path}")
                return
            
            print(f"🔍 Scanning Downloads folder for files to organize...")
            
            files_organized = 0
            for file_path in folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    # Skip already organized files
                    if not str(file_path).startswith(str(folder / "CHIKI_Organized")):
                        self.organize_file(str(file_path))
                        files_organized += 1
            
            print(f"✅ Organized {files_organized} files in Downloads folder")
            print(f"📁 Check your Downloads/CHIKI_Organized folder!")
            
        except Exception as e:
            self.logger.error(f"Error organizing existing files: {e}")
            print(f"❌ Error organizing existing files: {e}")
    
    def create_test_files(self):
        """Create some test files in Downloads for testing"""
        downloads_folder = Path.home() / "Downloads"
        test_files = [
            "test_document.txt",
            "test_image.jpg", 
            "test_video.mp4",
            "test_archive.zip"
        ]
        
        print(f"🧪 Creating test files in Downloads folder...")
        for test_file in test_files:
            test_path = downloads_folder / test_file
            test_path.write_text(f"This is a test file created by {AI_NAME}")
            print(f"✅ Created: {test_file}")
        
        print(f"🧪 Test files created! Now run 'organize' to see CHIKI in action!")
