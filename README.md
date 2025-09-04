# SK Texture Fixer

A Python script that processes DDS texture files ending with `_sk.dds` by creating backups and replacing them with a reference texture file.

## Features

- **Recursive Search**: Finds all `_sk.dds` files in directories and subdirectories
- **Safe Backup**: Creates backup copies named `_sk_backup.dds` before modification
- **Reference Texture**: Replaces originals with your specified reference texture
- **Undo Functionality**: Restore original textures from backup files
- **Dry Run Mode**: Preview changes without modifying files
- **Comprehensive Logging**: Detailed logging to file and console

## Installation

1. Ensure you have Python 3.7+ installed
2. No external dependencies required - uses only Python standard library

## Usage

### Basic Usage

Process the current directory with default reference texture:
```bash
python texture_processor.py
```

Process a specific directory:
```bash
python texture_processor.py "C:\path\to\your\textures"
```

Use a custom reference texture:
```bash
python texture_processor.py --reference "C:\path\to\your\reference.dds"
```

### Undo Changes

Preview what would be restored from backups:
```bash
python texture_processor.py --undo --dry-run
```

Restore original textures from backups (deletes backups):
```bash
python texture_processor.py --undo
```

Restore original textures and keep backup files:
```bash
python texture_processor.py --undo --keep-backup
```

### Options

- `--reference PATH`: Path to reference texture file (default: `C:\Users\jlbom\Desktop\good sk.dds`)
- `--undo`: Restore original textures from backup files (deletes backups by default)
- `--keep-backup`: Keep backup files after restoration (only used with --undo)
- `--dry-run`: Preview what would be done without making changes
- `--verbose`: Enable detailed logging
- `--help`: Show help message

### Examples

Preview changes without modifying files:
```bash
python texture_processor.py --dry-run
```

Process with verbose logging and custom reference:
```bash
python texture_processor.py --verbose --reference "D:\textures\my_good_sk.dds" "C:\Game\Textures"
```

Undo changes with verbose logging:
```bash
python texture_processor.py --undo --verbose "C:\Game\Textures"
```

## How It Works

### Normal Processing
1. **Discovery**: Recursively scans the specified directory for files ending with `_sk.dds`
2. **Backup**: For each found file, creates a backup copy with `_sk_backup.dds` suffix
3. **Replace**: Copies your reference texture file to replace the original
4. **Logging**: Records all operations to `texture_processor.log`

### Undo Process
1. **Find Backups**: Scans for files ending with `_sk_backup.dds`
2. **Restore**: Copies backup files back to their original `_sk.dds` names
3. **Cleanup**: Automatically deletes backup files after successful restoration (unless --keep-backup is used)
4. **Logging**: Records all restoration operations

## File Processing Example

Before:
```
texture_diffuse_sk.dds  (original texture file)
```

After:
```
texture_diffuse_sk.dds      (copy of your reference texture)
texture_diffuse_sk_backup.dds  (backup of original)
```

After undo (default - backups deleted):
```
texture_diffuse_sk.dds      (restored original texture)
```

After undo with --keep-backup:
```
texture_diffuse_sk.dds      (restored original texture)
texture_diffuse_sk_backup.dds  (backup preserved)
```

## Requirements

- Python 3.7+ (no external dependencies)
- A reference texture file (default: `C:\Users\jlbom\Desktop\good sk.dds`)

## Safety Features

- Creates backups before any modification
- Prompts before overwriting existing backups
- Comprehensive error logging
- Dry-run mode for safe testing
- Validates reference texture file exists before processing

## Logging

All operations are logged to:
- Console output
- `texture_processor.log` file in the same directory

## License

This project is provided as-is for texture processing purposes.
