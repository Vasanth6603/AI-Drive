from fastapi import FastAPI

app = FastAPI(
    title="AI Drive Assistant API",
    version="0.1.0",
    description="Private, searchable document management and AI assistance.",
)


@app.get("/health", tags=["operations"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
