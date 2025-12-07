from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, default, metric, user, log, settings, servers
from app.services.metric_utils import cleanup_metrics, collect_and_store_metrics

import logging
from logging.handlers import RotatingFileHandler
import os

log_file = "logs/router_api.log"
os.makedirs(os.path.dirname(log_file), exist_ok=True)

logger = logging.getLogger("router")
logger.setLevel(logging.INFO)

if not logger.hasHandlers():
    handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=3)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

@asynccontextmanager
async def lifespan(app: FastAPI):
	scheduler.add_job(collect_and_store_metrics, "interval", seconds=60)
	scheduler.add_job(cleanup_metrics, "cron", hour=0, minute=0, second=0)
	scheduler.start()
	yield
	scheduler.shutdown()


app = FastAPI(
	title="Router Configuration API",
	description="This is a customized FastAPI documentation example.",
	version="0.0.1",
	swagger_ui_parameters={"syntaxHighlight": {"theme": "obsidian"}},
	lifespan=lifespan,
)

scheduler = AsyncIOScheduler()

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(default.default_router, prefix="/api/v1", tags=["default"])
app.include_router(auth.auth_router, prefix="/api/v1", tags=["auth"])
app.include_router(metric.metric_router, prefix="/api/v1", tags=["metric"])
app.include_router(user.user_router, prefix="/api/v1", tags=["user"])
app.include_router(log.user_router, prefix="/api/v1", tags=["log"])
app.include_router(settings.settings_router, prefix="/api/v1", tags=["settings"])
app.include_router(servers.server_router, prefix="/api/v1", tags=["servers"])
