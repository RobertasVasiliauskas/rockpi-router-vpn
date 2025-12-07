from datetime import datetime, timezone
from typing import Type

from sqlmodel import Session, select

from app.models.metric import CPUMetric, MemoryMetric, NetworkMetric
from app.schemas.metric import MetricType

metric_model_map: dict[MetricType, Type[CPUMetric | MemoryMetric]] = {
	MetricType.CPU: CPUMetric,
	MetricType.MEMORY: MemoryMetric,
	MetricType.NETWORK: NetworkMetric,
}


def get_metrics(
	session: Session, metric_type: str, start: datetime | None, end: datetime | None
) -> list[CPUMetric | MemoryMetric | NetworkMetric]:
	model = metric_model_map.get(MetricType(metric_type))
	if not model:
		return []

	query = select(model).where(model.type == metric_type)
	if start is not None:
		query = query.where(model.timestamp >= start)
	if end is not None:
		query = query.where(model.timestamp <= end)

	results = session.exec(query).all()
	return results


def add_metric(session: Session, metric_type: MetricType, metric_data: dict) -> CPUMetric | MemoryMetric | NetworkMetric | None:
	"""
	Add a new metric to the database.

	Args:
		session (Session): SQLModel session.
		metric_type (MetricType): Type of the metric ('cpu' or 'memory').
		metric_data (dict): Data for the metric.

	Returns:
		The created metric object or None.
	"""
	model_cls = metric_model_map.get(metric_type)
	if not model_cls:
		return None

	if "timestamp" not in metric_data or not metric_data["timestamp"]:
		metric_data["timestamp"] = datetime.now(timezone.utc)

	metric = model_cls(**metric_data)
	session.add(metric)
	session.commit()
	session.refresh(metric)
	return metric
