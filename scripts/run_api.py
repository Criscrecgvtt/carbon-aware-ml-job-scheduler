import uvicorn

if __name__ == "__main__":
    uvicorn.run("carbon_aware_scheduler.api.main:app", host="127.0.0.1", port=8000, reload=True)
