# main.py - CHIKI AI Assistant Entry Point (Safe Testing Version)
import sys
import logging
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).parent))

try:
    from config import AI_NAME, AI_FULL_NAME, VERSION, LOG_LEVEL, LOGS_DIR, WATCH_FOLDERS
    print("✅ Configuration imported successfully!")
except ImportError as e:
    print(f"❌ Error importing config: {e}")
    sys.exit(1)

def setup_logging():
    """Setup logging configuration for CHIKI"""
    try:
        log_file = LOGS_DIR / "chiki_main.log"
        
        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format='%(asctime)s - CHIKI - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        logger = logging.getLogger('main')
        logger.info("CHIKI AI Assistant logging initialized")
        return logger
    except Exception as e:
        print(f"❌ Error setting up logging: {e}")
        return None

def initialize_chiki():
    """Initialize CHIKI AI Assistant"""
    logger = setup_logging()
    
    # Welcome message
    print(f"\n🤖 {AI_FULL_NAME} v{VERSION}")
    print("=" * 50)
    print("🛡️ SAFE MODE: Only working with Downloads folder")
    print("=" * 50)
    
    if logger:
        logger.info(f"Starting {AI_NAME} AI Assistant...")
    
    try:
        # Import and initialize File Organizer
        from core.file_intelligence.file_organizer import FileOrganizer
        
        file_organizer = FileOrganizer()
        
        print(f"✅ {AI_NAME} components loaded successfully!")
        print(f"📁 File Organizer ready (Downloads folder only)")
        print(f"\nAvailable commands:")
        print(f"- organize: Organize files in Downloads folder")
        print(f"- test: Create test files for safe testing")
        print(f"- help: Show available commands")
        print(f"- quit: Exit CHIKI")
        print(f"\nType 'help' for more information")
        
        return file_organizer
        
    except Exception as e:
        if logger:
            logger.error(f"Error during initialization: {e}")
        print(f"❌ Error during initialization: {e}")
        return None

def main():
    """Main application entry point"""
    try:
        file_organizer = initialize_chiki()
        
        if file_organizer:
            while True:
                command = input(f"\n{AI_NAME}> ").strip().lower()
                
                if command == 'organize':
                    print(f"🔄 Organizing files in Downloads folder...")
                    file_organizer.organize_existing_files()
                    
                elif command == 'test':
                    print(f"🧪 Creating test files for safe testing...")
                    file_organizer.create_test_files()
                    
                elif command == 'help':
                    print("\n📋 Available commands:")
                    print("- organize: Organize files in Downloads folder")
                    print("- test: Create test files for safe testing")
                    print("- help: Show this help")
                    print("- quit: Exit CHIKI")
                    print("\n🛡️ Safety Features:")
                    print("- Only works in Downloads folder")
                    print("- Creates backup copies before moving")
                    print("- Skips system and hidden files")
                    print("- Creates CHIKI_Organized subfolder")
                    print("- gui: Launch GUI Dashboard")
                    
                elif command == 'quit' or command == 'exit':
                    print(f"👋 {AI_NAME} shutting down. Goodbye!")
                    break
                    
                elif command == 'status':
                    downloads_path = Path.home() / "Downloads"
                    organized_path = downloads_path / "CHIKI_Organized"
                    
                    print(f"\n📊 {AI_NAME} Status:")
                    print(f"📁 Downloads folder: {downloads_path}")
                    print(f"📁 Organized folder: {organized_path}")
                    print(f"✅ Organized folder exists: {organized_path.exists()}")
                    
                    if downloads_path.exists():
                        files_count = len([f for f in downloads_path.iterdir() if f.is_file()])
                        print(f"📄 Files in Downloads: {files_count}")
                    
                elif command == 'clear':
                    # Clear the console
                    os.system('cls' if os.name == 'nt' else 'clear')
                    print(f"🤖 {AI_FULL_NAME} v{VERSION}")
                    print("🛡️ SAFE MODE: Only working with Downloads folder")
                    
                elif command == '':
                    # Empty command, just continue
                    continue
                elif command == 'gui':
                    print(f"🖥️ Starting {AI_NAME} GUI Dashboard...")
                    from interfaces.gui.main_window import start_gui
                    start_gui()                   
                else:
                    print(f"❓ Unknown command: '{command}'")
                    print("Type 'help' to see available commands")
                    
        else:
            print("❌ Failed to initialize CHIKI")
            
    except KeyboardInterrupt:
        print(f"\n👋 {AI_NAME} shutting down. Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
