"""
Loads settings from a .env file in this folder (copy .env.example -> .env
and fill in your values). Uses python-dotenv so nothing needs to be set
system-wide.
"""

from dotenv import load_dotenv

load_dotenv()  # reads .env and puts values into os.environ, if the file exists
