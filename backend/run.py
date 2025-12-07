import os
import subprocess

from app.core.database import create_db_and_tables, get_session
from app.models.metric import *
from app.models.user import *
from app.services.user_service import create_default_user
from app.services.country_service import populate_country_table, populate_city_table

import logging
from logging.handlers import RotatingFileHandler
import os

import uvicorn

log_file = "logs/router_api.log"
os.makedirs(os.path.dirname(log_file), exist_ok=True)

logger = logging.getLogger("router")
logger.setLevel(logging.INFO)

if not logger.hasHandlers():
    handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=3)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

if __name__ == "__main__":

	logger.info("Starting Router API server...")

	if not os.path.isfile("./router_db.db"):

		logger.info("Database file not found. Creating new database and tables.")
		create_db_and_tables()
		logger.info("Database created.")

		session = next(get_session())

		logger.info("Creating default user in the database.")
		create_default_user(session)
		logger.info("Default user created.")

		logger.info("Populating country tables with initial data.")
		populate_country_table(session)
		logger.info("Country tables populated.")

		logger.info("Populating city tables with initial data.")
		populate_city_table(session)
		logger.info("City tables populated.")

		logger.info("Database setup complete.")

		session.close()

	logger.info("Starting production server with Uvicorn...")
	uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
