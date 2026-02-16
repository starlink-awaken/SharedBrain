from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import status, tasks, cortex

app = FastAPI(
    title="UI-1 API Gateway", description="Universal Interface API for SharedBrain", version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(status.router)
app.include_router(tasks.router)
app.include_router(cortex.router)


@app.get("/")
async def root():
    return {"message": "Welcome to UI-1 API Gateway"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
