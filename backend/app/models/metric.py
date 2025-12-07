from datetime import datetime

from sqlmodel import Field, SQLModel


class MetricBase(SQLModel):
	"""Base class for metrics."""

	id: int | None = Field(default=None, primary_key=True)
	timestamp: datetime = Field(default=None, index=True, nullable=False, description="Timestamp of the metric")
	type: str = Field(index=True, nullable=False)


class CPUMetric(MetricBase, table=True):
	"""Model for CPU metrics."""

	usage: float = Field(nullable=False, description="CPU usage percentage")
	temperature: float = Field(nullable=False, description="CPU temperature in Celsius")


class MemoryMetric(MetricBase, table=True):
	"""Model for Memory metrics."""

	total: int = Field(nullable=False, description="Total memory in bytes")
	used: int = Field(nullable=False, description="Used memory in bytes")
	free: int = Field(nullable=False, description="Free memory in bytes")


class NetworkMetric(MetricBase, table=True):
	"""Model for Network metrics."""

	# interface: str = Field(nullable=False, description="Network interface name")
	bytes_sent: int = Field(nullable=False, description="Bytes sent over the network")
	bytes_received: int = Field(nullable=False, description="Bytes received over the network")
	latency: int = Field(nullable=False, description="Network latency (in ms")
