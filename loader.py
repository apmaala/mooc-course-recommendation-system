import os
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
AUTH = (os.getenv('NEO4J_USER', 'neo4j'), os.getenv('NEO4J_PASSWORD', 'password'))

def create_constraints(driver):
    with driver.session() as session:
        print("Creating constraints and indexes...")
        queries = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Course) REQUIRE c.courseId IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (s:Skill) REQUIRE s.name IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Provider) REQUIRE p.name IS UNIQUE",
            "CREATE INDEX IF NOT EXISTS FOR (c:Course) ON (c.title)",
            "CREATE INDEX IF NOT EXISTS FOR (s:Skill) ON (s.name)"
        ]
        for q in queries:
            session.run(q)

def load_data(driver):
    print("Loading data into Neo4j...")
    
    # Load Providers
    if os.path.exists('providers.csv'):
        df = pd.read_csv('providers.csv')
        data = df.to_dict('records')
        query = """
        UNWIND $batch AS row
        MERGE (p:Provider {name: row.name})
        """
        with driver.session() as session:
            session.run(query, batch=data)
        print(f"Loaded {len(data)} providers.")

    # Load Skills
    if os.path.exists('skills.csv'):
        df = pd.read_csv('skills.csv')
        data = df.to_dict('records')
        query = """
        UNWIND $batch AS row
        MERGE (s:Skill {name: row.name})
        """
        with driver.session() as session:
            session.run(query, batch=data)
        print(f"Loaded {len(data)} skills.")
        
    # Load Courses
    if os.path.exists('courses.csv'):
        df = pd.read_csv('courses.csv')
        # Convert types for Neo4j compatibility
        df['is_free'] = df['is_free'].astype(bool)
        df['cost'] = df['cost'].astype(float)
        data = df.to_dict('records')
        
        query = """
        UNWIND $batch AS row
        MERGE (c:Course {courseId: row.courseId})
        SET c.title = row.title,
            c.provider = row.provider,
            c.is_free = row.is_free,
            c.cost = row.cost,
            c.url = row.url,
            c.description = row.description,
            c.avg_rating = toFloat(row.avg_rating),
            c.num_reviews = toInteger(row.num_reviews)
        WITH c, row
        MERGE (p:Provider {name: row.provider})
        MERGE (c)-[:PROVIDED_BY]->(p)
        """
        
        # Batch processing might be needed for large datasets, 
        # but for 500 rows, one batch is fine.
        with driver.session() as session:
            session.run(query, batch=data)
        print(f"Loaded {len(data)} courses.")

    # Load CourseSkills
    if os.path.exists('course_skills.csv'):
        df = pd.read_csv('course_skills.csv')
        data = df.to_dict('records')
        query = """
        UNWIND $batch AS row
        MATCH (c:Course {courseId: row.courseId})
        MATCH (s:Skill {name: row.skill_name})
        MERGE (c)-[:COVERS]->(s)
        """
        with driver.session() as session:
            session.run(query, batch=data)
        print(f"Loaded {len(data)} course relationships.")

    # Load Reviews
    if os.path.exists('reviews.csv'):
        df = pd.read_csv('reviews.csv')
        data = df.to_dict('records')
        query = """
        UNWIND $batch AS row
        MERGE (u:User {userId: row.userId})
        WITH u, row
        MATCH (c:Course {courseId: row.courseId})
        MERGE (u)-[:REVIEWED {rating: toFloat(row.rating), ts: toInteger(row.ts)}]->(c)
        """
        with driver.session() as session:
            session.run(query, batch=data)
        print(f"Loaded {len(data)} reviews.")

def main():
    try:
        driver = GraphDatabase.driver(URI, auth=AUTH)
        driver.verify_connectivity()
        create_constraints(driver)
        load_data(driver)
        driver.close()
        print("Done.")
    except Exception as e:
        print(f"Error: {e}")
        print("Ensure Neo4j is running and credentials in .env are correct.")

if __name__ == "__main__":
    main()
