from datetime import datetime
from enum import StrEnum
from typing import Optional

from fastapi import HTTPException
from pydantic import BaseModel, field_validator


class MetricType(StrEnum):
	CPU = "cpu"
	MEMORY = "memory"
	NETWORK = "network"


class TimeInterval(BaseModel):
	start: Optional[datetime] = None
	end: Optional[datetime] = None

	@field_validator("end")
	@classmethod
	def check_time_interval(cls, v, info):
		start = info.data.get("start")
		if v is not None and start is not None and start > v:
			raise HTTPException(
				status_code=400,
				detail="Query parameter error: start time must be before end time.",
			)
		if start is not None and v is None:
			raise HTTPException(
				status_code=400,
				detail="Query parameter error: end time is required if start time is provided.",
			)
		if start is None and v is not None:
			raise HTTPException(
				status_code=400,
				detail="Query parameter error: start time is required if end time is provided.",
			)
		return v
