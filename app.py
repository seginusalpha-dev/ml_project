from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from ContentBasedRecommender_v2 import ContentBasedClusteringRecommender

# Global variable to hold our recommender instance
recommender = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Execute on startup
    global recommender
    dataset_path = "dataset/tmdb_movies_cleaned.csv"
    
    if not os.path.exists(dataset_path):
        raise RuntimeError(f"Error: Dataset not found at {dataset_path}")

    print("Initializing Recommender Engine...")
    recommender = ContentBasedClusteringRecommender(data_path_movies=dataset_path)
    
    # Step 1: Preprocess (Unit I)
    recommender.load_and_preprocess()
    
    # Step 2: Feature Engineering (Unit I + II)
    recommender.engineer_features()
    
    # Step 3: Dimensionality Reduction & Scaling (Unit I)
    recommender.reduce_dimensionality(variance_threshold=0.85)
    
    # Step 4a: Hyperparameter tuning (Unit V)
    recommender.tune_k(k_range=range(10, 51, 5))
    
    # Step 4b: Cluster (Unit V)
    recommender.cluster_movies()
    
    print("Recommender Engine Ready!")
    
    yield
    # Execute on shutdown (nothing to clean up)
    pass

app = FastAPI(
    title="Movie Recommendation API",
    description="Content-Based Clustering Movie Recommendation Engine",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for the frontend website
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins, restrict this in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Movie Recommendation API", "status": "Ready"}

@app.get("/recommend")
def get_recommendations(movie: str = Query(..., description="Target movie title to find recommendations for"), 
                        top_n: int = Query(5, description="Number of recommendations to return")):
    if recommender is None:
        raise HTTPException(status_code=503, detail="Recommender engine is still initializing.")
    
    try:
        # recommend() returns a list of tuples: (title, similarity, popularity)
        # or a string if not found
        results = recommender.recommend(movie, top_n=top_n)
        
        if isinstance(results, str):
            # It returned an error string indicating movie not found
            raise HTTPException(status_code=404, detail=results)
            
        formatted_results = [
            {"title": r[0], "similarity": float(r[1]), "popularity": float(r[2])}
            for r in results
        ]
        
        return {
            "query": movie,
            "recommendations": formatted_results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
