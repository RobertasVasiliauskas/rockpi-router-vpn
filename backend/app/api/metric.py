from typing import List

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.api.responses.metric import metric_400_response
from app.core.auth import get_current_user
from app.core.database import get_session
from app.models.metric import CPUMetric, MemoryMetric, NetworkMetric
from app.models.user import User
from app.schemas.metric import MetricType, TimeInterval
from app.services import metric_service

metric_router = APIRouter()


@metric_router.get(
	"/metrics/cpu",
	summary="Get router CPU metrics",
	response_model=List[CPUMetric],
	responses=metric_400_response,
)
async def get_metric_cpu(
	params: TimeInterval = Depends(),
	session: Session = Depends(get_session),
	user: User = Depends(get_current_user),
):
	received_metrics = metric_service.get_metrics(session, metric_type=MetricType.CPU, start=params.start, end=params.end)
	return received_metrics


@metric_router.get(
	"/metrics/memory",
	summary="Get router memory metrics",
	response_model=List[MemoryMetric],
	responses=metric_400_response,
)
async def get_metric_cpu(
	params: TimeInterval = Depends(),
	session: Session = Depends(get_session),
	user: User = Depends(get_current_user),
):
	received_metrics = metric_service.get_metrics(session, metric_type=MetricType.MEMORY, start=params.start, end=params.end)
	return received_metrics

@metric_router.get(
	"/metrics/network",
	summary="Get router network metrics",
	response_model=List[NetworkMetric],
	responses=metric_400_response,
)
async def get_metric_memory(
	params: TimeInterval = Depends(),
	session: Session = Depends(get_session),
	user: User = Depends(get_current_user),
):
	received_metrics = metric_service.get_metrics(session, metric_type=MetricType.NETWORK, start=params.start, end=params.end)
	return received_metrics
