from datetime import datetime, timedelta, timezone
from typing import Optional

import psutil
from sqlmodel import delete
from ping3 import ping

from app.core.database import get_session
from app.models.metric import CPUMetric, MemoryMetric
from app.schemas.metric import MetricType
from app.services.metric_service import add_metric

import logging

logger = logging.getLogger("router")


def get_cpu_temperature() -> Optional[float]:
	temps = psutil.sensors_temperatures()
	if not temps:
		return None  # No sensors found

	cpu_sensor_keys = ["coretemp", "k10temp", "acpitz", "cpu_thermal"]

	for key in cpu_sensor_keys:
		if key in temps:
			sensors = temps[key]
			for sensor in sensors:
				if sensor.label in ("Package id 0", "Tctl", "Tdie", ""):
					return sensor.current
			return sensors[0].current
	return None

def get_cpu_usage() -> dict:
	"""Get the current CPU usage percentage."""
	cpu_data = {
		"usage": psutil.cpu_percent(interval=None),
		"temperature": get_cpu_temperature(),
		"type": "cpu",
	}
	return cpu_data

def get_memory_usage() -> dict:
	"""Get the current memory usage statistics."""
	ram = psutil.virtual_memory()
	memory_data = {
		"total": ram.total,
		"used": ram.used,
		"free": ram.available,
		"type": "memory",
	}
	return memory_data

def get_network_usage() -> dict:
	network_data = {
		"bytes_sent": psutil.net_io_counters().bytes_sent,
		"bytes_received": psutil.net_io_counters().bytes_recv,
		"latency": round(ping("google.com", unit="ms"), 0),
		"type": "network",
	}
	return network_data

def collect_and_store_metrics():

	logger.info("Collecting metrics from the router...")

	session = next(get_session())
	try:
		add_metric(session, MetricType.CPU, get_cpu_usage())
		add_metric(session, MetricType.MEMORY, get_memory_usage())
		add_metric(session, MetricType.NETWORK, get_network_usage())
	finally:
		logger.info("Finished collecting metrics from the router.")
		session.close()


def cleanup_metrics():
	"""Cleanup old metrics from the database."""
	session = next(get_session())
	threshold = datetime(timezone.utc) - timedelta(days=30)

	logger.info("Cleaning up old metrics from the database...")

	session.exec(delete(CPUMetric).where(CPUMetric.timestamp < threshold))
	session.exec(delete(MemoryMetric).where(MemoryMetric.timestamp < threshold))
	session.commit()
	logger.info("Finished cleaning up old metrics from the database.")
