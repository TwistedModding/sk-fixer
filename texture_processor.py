#!/usr/bin/env python3

import os
import sys
import shutil
from pathlib import Path
import argparse
import logging
import struct

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('texture_processor.log'),
        logging.StreamHandler()
    ]
)

class DDSReader:
    @staticmethod
    def get_resolution(file_path):
        try:
            with open(file_path, 'rb') as f:
                magic = f.read(4)
                if magic != b'DDS ':
                    logging.debug(f"Not a valid DDS file (magic: {magic}): {file_path}")
                    return None, None
                
                header_size = struct.unpack('<I', f.read(4))[0]
                if header_size != 124:
                    logging.debug(f"Unexpected DDS header size {header_size}: {file_path}")
                
                f.read(4)
                height = struct.unpack('<I', f.read(4))[0]
                width = struct.unpack('<I', f.read(4))[0]
                
                if width > 0 and height > 0 and width <= 16384 and height <= 16384:
                    return width, height
                else:
                    logging.debug(f"Invalid dimensions {width}x{height} in {file_path}")
                    return None, None
                    
        except Exception as e:
            logging.debug(f"Could not read DDS resolution from {file_path}: {e}")
            return None, None

class TextureFile:
    def __init__(self, path):
        self.path = Path(path)
        self.width, self.height = DDSReader.get_resolution(self.path)
    
    @property
    def resolution_info(self):
        if self.width and self.height:
            return f" ({self.width}x{self.height})"
        return " (unknown resolution)"
    
    def copy_to(self, destination):
        try:
            if not self.path.exists():
                logging.error(f"Source file not found: {self.path}")
                return False
            
            shutil.copy2(self.path, destination)
            logging.info(f"Copied texture to: {destination}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to copy texture to {destination}: {e}")
            return False

class SKTexture(TextureFile):
    def __init__(self, path):
        super().__init__(path)
        self._backup_path = None
    
    @property
    def backup_path(self):
        if self._backup_path is None:
            self._backup_path = self.path.with_name(
                self.path.stem.replace('_sk', '_sk_backup') + self.path.suffix
            )
        return self._backup_path
    
    def create_backup(self):
        if self.backup_path.exists():
            logging.warning(f"Backup already exists: {self.backup_path}")
            response = input(f"Backup {self.backup_path.name} already exists. Overwrite? (y/N): ")
            if response.lower() != 'y':
                logging.info(f"Skipping {self.path}")
                return False
        
        try:
            shutil.copy2(self.path, self.backup_path)
            logging.info(f"Created backup: {self.backup_path}{self.resolution_info}")
            return True
        except Exception as e:
            logging.error(f"Failed to create backup: {e}")
            return False
    
    def replace_with(self, reference_texture):
        if not self.create_backup():
            return False
        
        if reference_texture.copy_to(self.path):
            logging.info(f"Replaced {self.path} with reference texture")
            return True
        else:
            shutil.copy2(self.backup_path, self.path)
            logging.error(f"Failed to copy reference texture, restored original: {self.path}")
            return False

class BackupTexture(TextureFile):
    def __init__(self, path):
        super().__init__(path)
    
    @property
    def original_path(self):
        if '_sk_backup' in self.path.stem:
            original_stem = self.path.stem.replace('_sk_backup', '_sk')
            return self.path.with_name(original_stem + self.path.suffix)
        return None
    
    def restore(self, keep_backup=False):
        original_path = self.original_path
        if original_path is None:
            logging.error(f"Invalid backup filename format: {self.path}")
            return False
        
        try:
            shutil.copy2(self.path, original_path)
            logging.info(f"Restored original texture: {original_path}{self.resolution_info}")
            
            if not keep_backup:
                self.path.unlink()
                logging.info(f"Deleted backup file: {self.path}")
            else:
                logging.info(f"Kept backup file: {self.path}")
            
            return True
            
        except Exception as e:
            logging.error(f"Error restoring from backup {self.path}: {e}")
            return False

class DirectoryScanner:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()
    
    def find_sk_textures(self):
        textures = []
        try:
            for file_path in self.directory.rglob('*_sk.dds'):
                if file_path.is_file():
                    texture = SKTexture(file_path)
                    textures.append(texture)
                    logging.info(f"Found SK texture: {file_path}{texture.resolution_info}")
        except PermissionError as e:
            logging.error(f"Permission denied accessing {self.directory}: {e}")
        except Exception as e:
            logging.error(f"Error searching directory {self.directory}: {e}")
        
        return textures
    
    def find_backup_textures(self):
        backups = []
        try:
            for file_path in self.directory.rglob('*_sk_backup.dds'):
                if file_path.is_file():
                    backup = BackupTexture(file_path)
                    backups.append(backup)
                    logging.info(f"Found backup texture: {file_path}{backup.resolution_info}")
        except PermissionError as e:
            logging.error(f"Permission denied accessing {self.directory}: {e}")
        except Exception as e:
            logging.error(f"Error searching directory {self.directory}: {e}")
        
        return backups

class TextureProcessor:
    def __init__(self, directory, reference_texture_path):
        self.directory = Path(directory).resolve()
        self.reference_texture = TextureFile(reference_texture_path)
        self.scanner = DirectoryScanner(self.directory)
    
    def validate_directory(self):
        if not self.directory.exists():
            logging.error(f"Directory does not exist: {self.directory}")
            return False
        
        if not self.directory.is_dir():
            logging.error(f"Path is not a directory: {self.directory}")
            return False
        
        return True
    
    def validate_reference_texture(self):
        if not self.reference_texture.path.exists():
            logging.error(f"Reference texture file does not exist: {self.reference_texture.path}")
            return False
        
        if not self.reference_texture.path.is_file():
            logging.error(f"Reference texture path is not a file: {self.reference_texture.path}")
            return False
        
        return True
    
    def process_textures(self, dry_run=False):
        if not self.validate_directory():
            return
        
        if not self.validate_reference_texture():
            return
        
        logging.info(f"Processing directory: {self.directory}")
        logging.info(f"Reference texture: {self.reference_texture.path}{self.reference_texture.resolution_info}")
        logging.info(f"Dry run mode: {'ON' if dry_run else 'OFF'}")
        
        sk_textures = self.scanner.find_sk_textures()
        
        if not sk_textures:
            logging.info("No _sk.dds files found.")
            return
        
        logging.info(f"Found {len(sk_textures)} SK texture files")
        
        success_count = 0
        for texture in sk_textures:
            if dry_run:
                print(f"Would backup: {texture.path}{texture.resolution_info} -> {texture.backup_path}")
                print(f"Would replace: {texture.path} with reference texture: {self.reference_texture.path}")
                logging.info(f"DRY RUN - Found {texture.path.name}{texture.resolution_info}")
            else:
                if texture.replace_with(self.reference_texture):
                    success_count += 1
        
        if not dry_run:
            logging.info(f"Successfully processed {success_count}/{len(sk_textures)} files")
    
    def undo_changes(self, dry_run=False, keep_backup=False):
        if not self.validate_directory():
            return
        
        logging.info(f"Undoing changes in directory: {self.directory}")
        logging.info(f"Dry run mode: {'ON' if dry_run else 'OFF'}")
        logging.info(f"Keep backups: {'YES' if keep_backup else 'NO'}")
        
        backup_textures = self.scanner.find_backup_textures()
        
        if not backup_textures:
            logging.info("No backup files found. Nothing to undo.")
            return
        
        logging.info(f"Found {len(backup_textures)} backup files")
        
        success_count = 0
        for backup in backup_textures:
            if dry_run:
                if backup.original_path is None:
                    logging.warning(f"Invalid backup filename format: {backup.path}")
                    continue
                
                print(f"Would restore: {backup.path}{backup.resolution_info} -> {backup.original_path}")
                if keep_backup:
                    print(f"Would keep backup: {backup.path}")
                else:
                    print(f"Would delete backup: {backup.path}")
                logging.info(f"DRY RUN - Would restore {backup.original_path.name}{backup.resolution_info}")
            else:
                if backup.restore(keep_backup):
                    success_count += 1
        
        if not dry_run:
            logging.info(f"Successfully restored {success_count}/{len(backup_textures)} files")

class CommandLineInterface:
    def __init__(self):
        self.parser = self._create_parser()
    
    def _create_parser(self):
        parser = argparse.ArgumentParser(
            description="Process _sk.dds texture files: backup and replace with reference texture"
        )
        parser.add_argument(
            'directory',
            nargs='?',
            default='.',
            help='Directory to process (default: current directory)'
        )
        parser.add_argument(
            '--reference',
            required=False,
            default=r'C:\Users\jlbom\Desktop\good sk.dds',
            help='Path to reference texture file (default: C:\\Users\\jlbom\\Desktop\\good sk.dds)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without making changes'
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )
        parser.add_argument(
            '--undo',
            action='store_true',
            help='Undo previous changes by restoring from backup files'
        )
        parser.add_argument(
            '--keep-backup',
            action='store_true',
            help='Keep backup files after restoration (only used with --undo)'
        )
        return parser
    
    def run(self):
        args = self.parser.parse_args()
        
        if args.verbose:
            logging.getLogger().setLevel(logging.DEBUG)
        
        try:
            processor = TextureProcessor(args.directory, args.reference)
            
            if args.undo:
                processor.undo_changes(args.dry_run, args.keep_backup)
            else:
                processor.process_textures(args.dry_run)
                
        except KeyboardInterrupt:
            logging.info("Operation cancelled by user")
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            sys.exit(1)

def main():
    print("SK Texture Fixer")
    print("================")
    print("This script will backup and replace _sk.dds files with your reference texture.")
    print("Use --dry-run to preview changes without modifying files.")
    print("Use --undo to restore original files from backups.")
    print()
    
    cli = CommandLineInterface()
    cli.run()

if __name__ == "__main__":
    main()
