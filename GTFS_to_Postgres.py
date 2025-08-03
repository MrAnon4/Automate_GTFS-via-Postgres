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


def import_gtfs_to_supabase(gtfs_folder_path, supabase_connection_string, npm_path, psql_path, temp_sql_file="temp_gtfs_sql.sql"):

    """
    Automates the process of importing GTFS data into Supabase using gtfs-via-postgres.

    Args:
        gtfs_folder_path (str): The path to the folder containing the unzipped GTFS .txt files.
        supabase_connection_string (str): The connection string for your Supabase database.
        temp_sql_file (str, optional): The name of the temporary SQL file to create.
                                        Defaults to "temp_gtfs_sql.sql".
    """
    try:
        
        # Step 1: Ensure the GTFS folder has .csv files
        convertTxtToCSV(gtfs_folder_path)  # Convert .txt files to .csv if needed

        # Step 2: Generate SQL and save it to a temporary file
        print(f"Generating SQL from GTFS files in '{gtfs_folder_path}'...")

        # Get list of GTFS files using os.listdir and filter for .csv files
        try:
            gtfs_files = [os.path.join(gtfs_folder_path, f) for f in os.listdir(gtfs_folder_path) if f.endswith(".csv")]
        except FileNotFoundError:
            print(f"Error: The folder '{gtfs_folder_path}' does not exist.")
            return

        print(gtfs_files)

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

# import pandas as pd
# from pathlib import Path
# import subprocess
# import os
# import sys

# # Optional: Ensure pandas is installed, but it's generally better to manage
# # dependencies with requirements.txt and pip install -r
# try:
#     import pandas as pd
# except ImportError:
#     import subprocess
#     import sys
#     subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas"])
#     import pandas as pd

# def import_gtfs_to_supabase(gtfs_folder_path, supabase_connection_string, temp_sql_file="temp_gtfs_sql.sql"):
#     """
#     Automates the process of importing GTFS data into Supabase using gtfs-via-postgres.

#     Args:
#         gtfs_folder_path (str): The path to the folder containing the unzipped GTFS .txt files.
#         supabase_connection_string (str): The connection string for your Supabase database.
#         temp_sql_file (str, optional): The name of the temporary SQL file to create.
#                                         Defaults to "temp_gtfs_sql.sql".
#     """
#     # Convert gtfs_folder_path to a Path object for easier handling
#     gtfs_path = Path(gtfs_folder_path)

#     try:
#         # Step 1: Validate the GTFS folder exists
#         if not gtfs_path.is_dir():
#             print(f"Error: GTFS data folder '{gtfs_folder_path}' not found or is not a directory.")
#             return

#         # Step 2: Generate SQL from GTFS files
#         print(f"Generating SQL from GTFS files in '{gtfs_folder_path}'...")

#         # Get list of GTFS .txt files
#         # gtfs-via-postgres expects .txt files
#         gtfs_files = [str(f) for f in gtfs_path.iterdir() if f.suffix == ".txt"]

#         if not gtfs_files:
#             print(f"No .txt files found in '{gtfs_folder_path}'. Please ensure your GTFS feed is unzipped here.")
#             return

#         # Build the command for gtfs-to-sql
#         gtfs_to_sql_command = [
#             "npm", "exec", "--", "gtfs-to-sql", "--require-dependencies",
#             *gtfs_files  # Unpack the list of files as separate arguments
#         ]

#         # Execute the command and capture output
#         print(f"Executing: {' '.join(gtfs_to_sql_command)}") # Print command for debugging

#         with open(temp_sql_file, "w", encoding="utf-8") as outfile:
#             result = subprocess.run(
#                 gtfs_to_sql_command,
#                 capture_output=True,
#                 text=True,  # Capture output as text (decoded)
#                 check=True  # Raise an exception if the command returns a non-zero exit code
#             )
#             outfile.write(result.stdout)  # Write stdout to the temp file
#             if result.stderr:
#                 print("gtfs-to-sql warnings/errors during SQL generation:")
#                 print(result.stderr)

#         print(f"SQL generated and saved to '{temp_sql_file}'")

#         # Step 3: Import the SQL file into your Supabase database
#         print(f"Importing SQL into Supabase database...")
#         psql_command = [
#             "psql", "-b", supabase_connection_string, "-f", temp_sql_file
#         ]
#         print(f"Executing: {' '.join(psql_command)}") # Print command for debugging
#         subprocess.run(psql_command, check=True)  # check=True will raise an error if psql fails

#         print("GTFS data successfully imported into Supabase!")

#     except subprocess.CalledProcessError as e:
#         print(f"Error executing command: {e.cmd}")
#         print(f"Return Code: {e.returncode}")
#         print(f"Stdout: {e.stdout}")
#         print(f"Stderr: {e.stderr}")
#         print("\nPlease check your GTFS files, npm/gtfs-via-postgres installation, connection string, and PostgreSQL user permissions.")
#     except FileNotFoundError as e:
#         print(f"Error: Command not found. Make sure 'npm' and 'psql' are in your system's PATH.")
#         print(f"Details: {e}")
#     except Exception as e:
#         print(f"An unexpected error occurred: {e}")
#     finally:
#         # Step 4: Clean up the temporary file
#         if os.path.exists(temp_sql_file):
#             print(f"Removing temporary SQL file '{temp_sql_file}'...")
#             os.remove(temp_sql_file)
#         print("Cleanup complete.")

def checks():
    """
    Perform basic checks to ensure the environment is set up correctly.
    """
    print("Python sees PATH as:")
    print(os.environ["PATH"])

    print("Checking environment...")

    # Check if npm is installed
    try:
        subprocess.run(["npm", "--version"], check=True, shell=True) #shell=True for Windows compatibility (avoids issues with PATH when using subprocess)
        print("npm is installed.")
    except FileNotFoundError:
        print("npm is not installed. Please install Node.js and npm.")
    
    # Check if psql is installed
    try:
        subprocess.run(["psql", "--version"], check=True)
        print("psql is installed.")
    except FileNotFoundError:
        print("psql is not installed. Please install PostgreSQL client tools.")

    print("Checks completed!\n")

if __name__ == "__main__":
    # --- Configuration ---
    # Replace with the actual path to your unzipped GTFS folder
    GTFS_DATA_FOLDER = "staticDataFiles"
    # Replace with your actual Supabase connection string
    SUPABASE_CONN_STRING = os.getenv("SUPABASE_CONNECTION_STRING")
    NPM_PATH = "npm" #"C:\\Program Files\\nodejs\\npm.exe" # replace with actual path
    PSQL_PATH = "C:\\Program Files\\PostgreSQL\\17\\bin\\psql.exe" # replace with actual path

    checks()
    import_gtfs_to_supabase(GTFS_DATA_FOLDER, SUPABASE_CONN_STRING, NPM_PATH, PSQL_PATH)
    print(os.environ.get("PATH"))
    

