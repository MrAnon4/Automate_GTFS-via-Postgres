# GTFS to PostgreSQL Automation Script

A Python script designed to automate the usage of the `gtfs-via-postgres` tool to seamlessly take a folder of GTFS static data and import them into a Supabase PostgreSQL database.

## Overview

This tool automates the workflow of:
1. Converting GTFS `.txt` files to `.csv` format
2. Generating SQL statements using `gtfs-via-postgres`
3. Importing the generated SQL into a PostgreSQL database (tested with Supabase)

## Input Requirements

The script takes in:
- **Path to specified unzipped folder** containing static GTFS data (user must provide)
- **Supabase connection string** (PostgreSQL format)
- **Path to npm installation** (default is simply "npm" if already added to PATH)
- **Path to psql.exe** (PostgreSQL client executable)

## Requirements

### System Dependencies
- **Node.js and npm**
- **PostgreSQL client tools (psql)**
- **Python 3.7+**

### User-Provided Data
- **Unzipped GTFS data folder** - You must provide a folder containing your unzipped GTFS static data files (.txt format)

### Python Dependencies
- **pandas** - Data manipulation and CSV processing (auto-installs if missing)
- **python-dotenv** - Environment variable management
- **pathlib** - Modern path handling (built-in)
- **subprocess** - System command execution (built-in)
- **os** - Operating system interface (built-in)
- **shutil** - File operations (built-in)

### External Tools
- **gtfs-via-postgres** - GTFS to SQL converter tool (npm package)
- **psql** - PostgreSQL command-line client

## Installation & Setup

### 1. Install System Dependencies

#### Node.js and npm
- Download and install from [nodejs.org](https://nodejs.org/)
- Verify installation: `npm --version`

#### PostgreSQL Client Tools (psql)
- **Windows**: Download PostgreSQL from [postgresql.org](https://www.postgresql.org/download/windows/)
- **macOS**: `brew install postgresql`
- **Linux**: `sudo apt-get install postgresql-client`
- Verify installation: `psql --version`

### 2. Install gtfs-via-postgres
```bash
npm install -g gtfs-via-postgres
```

### 3. Prepare Your GTFS Data
- **Download GTFS data** from your transit agency or data provider
- **Unzip the GTFS file** to a folder on your local machine
- The folder should contain files like: `agency.txt`, `routes.txt`, `stops.txt`, `trips.txt`, etc.
- **Note the folder path** - you'll need to specify this in your `.env` file

### 4. Environment Configuration

Create a `.env` file in your project directory:
```env
GTFS_DATA_FOLDER=/path/to/your/unzipped/gtfs/data
SUPABASE_CONNECTION_STRING=postgresql://username:password@host:port/database
PSQL_PATH=psql
```

#### Connection String Format
For Supabase or other PostgreSQL services:
```
postgresql://[username]:[password]@[host]:[port]/[database]
```

Example:
```
postgresql://postgres:yourpassword@db.example.supabase.co:5432/postgres
```

## System Configuration Notes & Considerations

⚠️ **Important Setup Requirements:**
- **Make sure npm and psql are installed** on your machine
- **You may need to download PostgreSQL** if you haven't already (includes psql)
- **You may need to edit your system's environmental variables** to add psql and npm to PATH
- **This script makes use of shell commands**, so make sure to use with caution
- **Restart your terminal/IDE** after installing tools or modifying PATH

### Adding to PATH (Windows)
1. Search "Environment Variables" in Windows
2. Edit the `Path` variable
3. Add Node.js path: `C:\Program Files\nodejs\`
4. Add PostgreSQL path: `C:\Program Files\PostgreSQL\[version]\bin\`
5. Restart your terminal and VS Code

## Usage

### Basic Usage
```bash
python GTFS_to_Postgres.py
```

### Directory Structure
```
your-project/
├── GTFS_to_Postgres.py
├── .env
├── README.md
└── your-gtfs-data/              # Your unzipped GTFS data (not in repo)
    ├── agency.txt
    ├── routes.txt
    ├── trips.txt
    ├── stops.txt
    ├── stop_times.txt
    └── ...
```

## Performance & Storage Warnings

⚠️ **Critical Performance Notes:**
- **GTFS zip files contain massive amounts of data**
- **This script takes a considerable amount of time to run**
- **Can quickly max out the free tier storage plan** on services like Supabase
- A single transit agency's data can easily exceed free cloud database limits
- Consider using paid tiers or local PostgreSQL for large datasets

## Performance Expectations
- **Small transit agency** (< 100 routes): 5-15 minutes, ~50-200MB
- **Medium transit agency** (100-500 routes): 15-60 minutes, ~200MB-1GB  
- **Large transit agency** (500+ routes): 1+ hours, 1GB+ storage

## Features

- ✅ **Automatic file conversion**: Converts GTFS `.txt` files to `.csv`
- ✅ **Dependency checking**: Verifies npm and psql availability
- ✅ **Error handling**: Comprehensive error reporting
- ✅ **Environment management**: Uses `.env` files for configuration
- ✅ **Cleanup**: Automatically removes temporary files
- ✅ **Windows compatibility**: Uses `shell=True` for Windows systems
- ✅ **PATH verification**: Checks system PATH variables

## Troubleshooting

### Common Issues
- **"Command not found" errors**: Ensure npm and psql are in your PATH
- **Connection errors**: Verify your connection string format and credentials
- **File path issues on Windows**: Use raw strings or forward slashes
- **Permission errors**: Make sure your database allows external connections

### Common Error Messages
- `WinError 2`: Command not found - check PATH configuration
- `WinError 193`: Invalid executable - ensure using .exe files on Windows
- `Connection refused`: Database connection issue - verify connection string
- `Permission denied`: Database permissions - check user access rights

### Environment Verification
The script includes a `checks()` function that verifies:
- npm installation and version
- psql installation and version  
- PATH environment variables
- File and folder accessibility

## Security Considerations

⚠️ **Shell Command Usage:**
- This script uses `shell=True` for Windows compatibility
- Commands are hardcoded and safe for this use case
- Do not modify to accept untrusted user input
- Use with caution in production environments

## Data Requirements

**Important**: The GTFS data folder is **not included** in this repository. Users must:
1. Obtain GTFS data from their transit agency or data provider
2. Download and unzip the GTFS file
3. Specify the path in their `.env` configuration

## Support Resources

- **GTFS format**: [GTFS documentation](https://developers.google.com/transit/gtfs)
- **gtfs-via-postgres**: [npm package documentation](https://www.npmjs.com/package/gtfs-via-postgres)
- **PostgreSQL**: [PostgreSQL documentation](https://www.postgresql.org/docs/)
- **Supabase**: [Supabase documentation](https://supabase.com/docs)

## Development
To modify or contribute to this script:
1. Fork the repository
2. Test with small GTFS datasets first
3. Ensure error handling works for your use case
4. Update documentation for any new features

### Testing
Test with publicly available GTFS feeds:
- [OpenMobilityData.org](https://transitland.org/feeds)
- Your local transit agency's developer portal

## Alternatives
If this script doesn't meet your needs, consider:
- **Direct psql import**: Manual SQL generation and import
- **GTFS-to tools**: Other GTFS conversion utilities
- **Database GUI tools**: pgAdmin, DBeaver for manual imports
- **Cloud ETL services**: For production-scale data processing

## License

[Add your license information here]
