from fastapi import APIRouter

default_router = APIRouter()


@default_router.get("/", summary="Get Hello World message")
def read_hello():
	return {"message": "Hello World"}
