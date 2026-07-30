from recommender import MOOCRecommender
import time

def main():
    print("Initializing Recommender System (may take a moment to load models)...")
    try:
        rec = MOOCRecommender()
    except Exception as e:
        print("Error initializing recommender. Check if Neo4j is running and credentials are correct.")
        print(e)
        return

    # Sample Job Description
    job_desc = """
    We are looking for a Data Scientist proficient in Python, Machine Learning, and Data Visualization. 
    Experience with Pandas and Deep Learning (TensorFlow) is a plus.
    """
    
    print("\n--- SAMPLE INPUT Job Description ---")
    print(job_desc)
    print("------------------------------------\n")

    start_time = time.time()
    results = rec.get_recommendations(
        job_desc,
        max_paid_cost=50.0,
        k_free=3,
        k_paid=3
    )
    end_time = time.time()

    print(f"\nTime taken: {end_time - start_time:.2f} seconds\n")
    
    print("=== Extracted Skills ===")
    print(results.get('extracted_skills', []))
    print("\n=== Top Free Courses ===")
    for c in results.get('free_courses', []):
        print(f"- {c['title']} (Score: {c['final_score']:.2f})")
        print(f"  Skills: {c['matched_skills']}")
        print(f"  URL: {c['url']}")

    print("\n=== Top Paid Courses ===")
    for c in results.get('paid_courses', []):
        print(f"- {c['title']} (${c['cost']}) (Score: {c['final_score']:.2f})")
        print(f"  Skills: {c['matched_skills']}")
        print(f"  URL: {c['url']}")

    rec.close()

if __name__ == "__main__":
    main()
