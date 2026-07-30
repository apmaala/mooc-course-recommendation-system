from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from recommender import MOOCRecommender
import uvicorn

app = FastAPI(title="MOOC Recommendation System", version="1.0")

from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    global rec_system
    try:
        rec_system = MOOCRecommender()
        print("Recommender System Initialized")
    except Exception as e:
        print(f"Failed to initialize Recommender: {e}")

@app.on_event("shutdown")
def shutdown_event():
    if rec_system:
        rec_system.close()

class RecommendationRequest(BaseModel):
    job_description: str
    max_paid_cost: Optional[float] = 100.0
    k_free: Optional[int] = 5
    k_paid: Optional[int] = 5
    min_rating: Optional[float] = 0.0

@app.post("/recommend")
def recommend_courses(request: RecommendationRequest):
    if not rec_system:
        raise HTTPException(status_code=500, detail="Recommender system not initialized")
    
    try:
        results = rec_system.get_recommendations(
            request.job_description,
            request.max_paid_cost,
            request.k_free,
            request.k_paid,
            request.min_rating
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"message": "Welcome to the MOOC Recommendation API. Use /recommend endpoint."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
