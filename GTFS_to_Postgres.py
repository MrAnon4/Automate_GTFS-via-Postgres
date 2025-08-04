try:
    import pandas as pd
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas"])
    import pandas as pd
from pathlib import Path

import subprocess
import os
import shutil
import dotenv

dotenv.load_dotenv()

def checks():
    """
    Perform basic checks to ensure the environment is set up correctly.
    """
    print("Python sees PATH as:")
    print(os.environ["PATH"], "\n")

    print("Checking environment...")

    # Check if npm is installed
    try:
        subprocess.run(["npm", "--version"], check=True, shell=True) #shell=True for Windows compatibility (avoids issues with PATH when using subprocess)
        print("npm is installed.")
    except FileNotFoundError:
        print("npm is not installed. Please install Node.js and npm, "
        "or check to see if they have been added to PATH")
    
    # Check if psql is installed
    try:
        subprocess.run(["psql", "--version"], check=True)
        print("psql is installed.")
    except FileNotFoundError:
        print("psql is not installed. Please install PostgreSQL client tools.")

    print("Checks completed!\n")

# Convert .txt files to .csv files in the specified folder
# This is necessary because gtfs-to-sql expects .csv files
def convertTxtToCSV(folder_name):

    folder_path = Path(folder_name)
    
    for file in folder_path.iterdir():
        if file.suffix == ".txt":
            try:
                df = pd.read_csv(file)
                new_filename = file.with_suffix(".csv")
                df.to_csv(new_filename, index=False)
                print(f"Converted {file.name} to {new_filename}")
            except FileNotFoundError:
                print(f"Error: folder '{folder_path}' not found")
            except Exception as e:
                print(f"An error occured that faild to successfully convert {file.name}: {e}")

# Import GTFS data into Supabase using gtfs-via-postgres
def import_gtfs_to_supabase(gtfs_folder_path, supabase_connection_string, npm_path, psql_path, temp_sql_file="temp_gtfs_sql.sql"):

    """
    Automates the process of importing GTFS data into Supabase using gtfs-via-postgres.

    Args:
        gtfs_folder_path (str): The path to the folder containing the unzipped GTFS .txt files.
        supabase_connection_string (str): The connection string for your Supabase database.
        temp_sql_file (str, optional): The name of the temporary SQL file to create (Defaults to "temp_gtfs_sql.sql").
    """
    try:
        
        # Step 1: Ensure the GTFS folder has .csv files
        convertTxtToCSV(gtfs_folder_path) 

        # Step 2: Generate SQL and save it to a temporary file
        print(f"Generating SQL from GTFS files in '{gtfs_folder_path}'...")

        # Get list of GTFS files using os.listdir and filter for .csv files
        try:
            gtfs_files = [os.path.join(gtfs_folder_path, f) for f in os.listdir(gtfs_folder_path) if f.endswith(".csv")]
        except FileNotFoundError:
            print(f"Error: The folder '{gtfs_folder_path}' does not exist.")
            return

        print(gtfs_files) # check to see if all files are included

        if not gtfs_files:
            print(f"No .csv files found in '{gtfs_folder_path}'. Please ensure your GTFS feed is unzipped here.")
            return

        # Build the command for gtfs-to-sql
        # Note: We pass the files individually, which is robust
        try:
            gtfs_to_sql_command = [
                npm_path, "exec", "--", "gtfs-to-sql", "--require-dependencies",
                *gtfs_files # Unpack the list of files as separate arguments
            ]
        except FileNotFoundError:
            print(FileNotFoundError)
            print("Error: 'gtfs-to-sql' command not found. Please ensure you have installed it globally using 'npm install -g gtfs-to-sql'.")
            return

        # Execute the command and capture output
        print("Running command:", " ".join(gtfs_to_sql_command), "\n")
        with open(temp_sql_file, "w", encoding="utf-8") as outfile:
            try:
                result = subprocess.run(
                    gtfs_to_sql_command,
                    capture_output=True,
                    text=True, # Capture output as text (decoded)
                    check=True, # Raise an exception if the command returns a non-zero exit code
                    shell=True # Use shell=True for Windows compatibility
                )
                outfile.write(result.stdout) # Write stdout to the temp file
                if result.stderr:
                    print("gtfs-to-sql warnings/errors during SQL generation:")
                    print(result.stderr)
            except subprocess.CalledProcessError as e:
                print(f"Error generating SQL: {e}")
                print(f"Command: {' '.join(gtfs_to_sql_command)}")
                print(f"Stdout: {e.stdout}")
                print(f"Stderr: {e.stderr}")
                return

        print(f"SQL generated and saved to '{temp_sql_file}'")

        # Step 3: Import the SQL file into your Supabase database
        print(f"Importing SQL into Supabase database...")
        psql_command = [
            psql_path, "-b", supabase_connection_string, "-f", temp_sql_file
        ]
        subprocess.run(psql_command, check=True) # check=True will raise an error if psql fails

        print("GTFS data successfully imported into Supabase!")

    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {e.cmd}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        print("Please check your GTFS files, connection string, and PostgreSQL user permissions.")
    except FileNotFoundError as e:
        print(f"Error: Command not found. Make sure 'npm' and 'psql' are in your system's PATH.")
        print(f"Details: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        # Step 4: Clean up the temporary file
        if os.path.exists(temp_sql_file):
            print(f"Removing temporary SQL file '{temp_sql_file}'...")
            os.remove(temp_sql_file)
        print("Cleanup complete.")


if __name__ == "__main__":
    # --- Configuration ---
    # Set to your own actual path to your unzipped GTFS folder from .env file
    GTFS_DATA_FOLDER = os.getenv("GTFS_DATA_FOLDER")
    # Set to your own actual Supabase connection string from .env file
    SUPABASE_CONN_STRING = os.getenv("SUPABASE_CONNECTION_STRING")
    NPM_PATH = "npm" # change path if npm is not in your PATH
    # Set to your own actual path to psql executable from .env file
    PSQL_PATH = os.getenv("PSQL_PATH")

    checks()
    import_gtfs_to_supabase(GTFS_DATA_FOLDER, SUPABASE_CONN_STRING, NPM_PATH, PSQL_PATH)
    
    

