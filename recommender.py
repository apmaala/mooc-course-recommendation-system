import os
import numpy as np
import pandas as pd
from neo4j import GraphDatabase
from sentence_transformers import SentenceTransformer, util
from dotenv import load_dotenv

load_dotenv()

class MOOCRecommender:
    def __init__(self):
        self.driver = None
        self.use_csv = False
        self.courses_df = None
        self.skills_df = None
        self.course_skills_df = None
        
        # Try to connect to Neo4j
        self.uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        self.auth = (os.getenv('NEO4J_USER', 'neo4j'), os.getenv('NEO4J_PASSWORD', 'password'))
        
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=self.auth, connection_timeout=5)
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            print("Connected to Neo4j database")
        except Exception as e:
            print(f"Neo4j connection failed: {e}")
            print("Falling back to CSV files...")
            self.use_csv = True
            self._load_csv_data()
        
        # Initialize semantic model
        print("Loading Sentence Transformer model...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Cache skills for faster matching
        self.known_skills = self._fetch_all_skills()
        self.skill_embeddings = self.model.encode(self.known_skills, convert_to_tensor=True)
        print(f"Loaded {len(self.known_skills)} skills.")

    def _load_csv_data(self):
        """Load data from CSV files when Neo4j is not available."""
        try:
            self.courses_df = pd.read_csv('courses.csv')
            self.skills_df = pd.read_csv('skills.csv')
            self.course_skills_df = pd.read_csv('course_skills.csv')
            print("CSV files loaded successfully")
        except Exception as e:
            print(f"Error loading CSV files: {e}")
            raise

    def _fetch_all_skills(self):
        if self.use_csv:
            return self.skills_df['name'].tolist()
        else:
            query = "MATCH (s:Skill) RETURN s.name AS name"
            with self.driver.session() as session:
                result = session.run(query)
                return [record["name"] for record in result]

    def extract_skills(self, text, threshold=0.35, top_k=10):
        """Extract skills from text using semantic similarity."""
        if not text or not self.known_skills:
            return []
            
        # Strategy: Text Chunking
        # We split the text into sentences to capture specific contexts
        # rather than averaging the whole paragraph.
        import re
        chunks = re.split(r'[.!?\n]+', text)
        chunks = [c.strip() for c in chunks if len(c.strip()) > 10]
        
        # If no valid chunks, fall back to full text
        if not chunks:
            chunks = [text]
            
        # Encode all chunks
        chunk_embeddings = self.model.encode(chunks, convert_to_tensor=True)
        
        extracted_skills_map = {}
        
        # Compare each chunk against all skills
        for chunk_emb in chunk_embeddings:
            cosine_scores = util.cos_sim(chunk_emb, self.skill_embeddings)[0]
            
            # Get top matches for this chunk
            top_results = np.argpartition(-cosine_scores.cpu(), range(top_k))[:top_k]
            
            for idx in top_results:
                score = cosine_scores[idx].item()
                name = self.known_skills[idx]
                
                if score > threshold:
                    # Keep the highest score for this skill across all chunks
                    if name not in extracted_skills_map or score > extracted_skills_map[name]:
                        extracted_skills_map[name] = score

        # Convert to list
        extracted_skills = [{'name': k, 'similarity': v} for k, v in extracted_skills_map.items()]
        
        # Sort and return
        extracted_skills = sorted(extracted_skills, key=lambda x: x['similarity'], reverse=True)
        
        # Cap at top_k total
        return extracted_skills[:top_k]

    def get_recommendations(self, job_description, max_paid_cost=100, k_free=5, k_paid=5, min_rating=0.0):
        # 1. Extract Skills
        extracted = self.extract_skills(job_description, top_k=7)
        skill_names = [s['name'] for s in extracted]
        
        if not skill_names:
            return {"error": "No relevant skills found in job description.", "extracted_skills": [], "free_courses": [], "paid_courses": []}

        print(f"Extracted Skills: {skill_names}")

        # 2. Query for candidate courses based on extracted skills
        if self.use_csv:
            df = self._get_courses_from_csv(skill_names)
        else:
            df = self._get_courses_from_neo4j(skill_names)
        
        if df.empty:
            return {"extracted_skills": skill_names, "free_courses": [], "paid_courses": []}

        # Filter by Minimum Rating
        df = df[df['rating'] >= min_rating]
        
        if df.empty:
            return {"extracted_skills": skill_names, "free_courses": [], "paid_courses": []}

        # 3. Scoring System
        # Constants
        ALPHA = 0.6  # Weight for Skill Match
        BETA = 0.3   # Weight for Rating
        GAMMA = 0.1  # Penalty for Cost
        
        # Normalize columns for scoring
        max_skills = len(skill_names)
        df['skill_score'] = df['matched_count'] / max_skills
        
        # Rating: normalized 0-1 (assuming 5 is max)
        df['rating_score'] = df['rating'].fillna(0) / 5.0
        
        # Cost Penalty: normalized by max_paid_cost (clamped)
        df['cost_penalty'] = (df['cost'] / max_paid_cost).clip(upper=1.0)
        
        # Popularity score
        df['popularity'] = np.log1p(df['reviews'].fillna(0))
        max_pop = df['popularity'].max() if not df.empty else 1
        df['pop_score'] = df['popularity'] / max_pop
        
        # Total Score
        df['final_score'] = (ALPHA * df['skill_score'] + 
                             BETA * df['rating_score'] + 
                             0.1 * df['pop_score'] - 
                             GAMMA * df['cost_penalty'])

        # 4. Filter and Rank
        
        # Free Courses
        free_df = df[df['is_free'] == True].copy()
        free_df = free_df.sort_values(by='final_score', ascending=False).head(k_free)
        
        # Paid Courses
        paid_df = df[(df['is_free'] == False) & (df['cost'] <= max_paid_cost)].copy()
        paid_df = paid_df.sort_values(by='final_score', ascending=False).head(k_paid)
        
        def format_results(dataframe):
            return dataframe[['title', 'provider', 'cost', 'rating', 'reviews', 'matched_skills', 'final_score', 'url']].to_dict('records')

        return {
            "extracted_skills": skill_names,
            "free_courses": format_results(free_df),
            "paid_courses": format_results(paid_df)
        }

    def _get_courses_from_csv(self, skill_names):
        """Get courses from CSV files based on extracted skills."""
        # Get courses that cover any of the extracted skills
        matching_records = []
        
        for _, course_row in self.courses_df.iterrows():
            course_id = course_row['courseId']
            # Find skills for this course
            course_skills = self.course_skills_df[self.course_skills_df['courseId'] == course_id]['skill_name'].tolist()
            
            # Find matching skills
            matched_skills = [s for s in course_skills if s in skill_names]
            matched_count = len(matched_skills)
            
            if matched_count > 0:
                record = {
                    'id': course_id,
                    'title': course_row['title'],
                    'provider': course_row['provider'],
                    'is_free': course_row['is_free'],
                    'cost': course_row['cost'],
                    'rating': course_row['avg_rating'],
                    'reviews': course_row['num_reviews'],
                    'url': course_row['url'],
                    'matched_count': matched_count,
                    'matched_skills': matched_skills
                }
                matching_records.append(record)
        
        return pd.DataFrame(matching_records) if matching_records else pd.DataFrame()

    def _get_courses_from_neo4j(self, skill_names):
        """Get courses from Neo4j based on extracted skills."""
        query = """
        MATCH (c:Course)-[:COVERS]->(s:Skill)
        WHERE s.name IN $skills
        WITH c, count(s) AS matched_count, collect(s.name) AS matched_skills
        RETURN c.courseId AS id, c.title AS title, c.provider AS provider, 
               c.is_free AS is_free, c.cost AS cost, c.avg_rating AS rating, 
               c.num_reviews AS reviews, c.url AS url, matched_count, matched_skills
        """
        
        with self.driver.session() as session:
            result = session.run(query, skills=skill_names)
            data = [record.data() for record in result]
            
        return pd.DataFrame(data) if data else pd.DataFrame()
        
        # Paid Courses
        paid_df = df[(df['is_free'] == False) & (df['cost'] <= max_paid_cost)].copy()
        paid_df = paid_df.sort_values(by='final_score', ascending=False).head(k_paid)
        
        def format_results(dataframe):
            return dataframe[['title', 'provider', 'cost', 'rating', 'reviews', 'matched_skills', 'final_score', 'url']].to_dict('records')

        return {
            "extracted_skills": skill_names,
            "free_courses": format_results(free_df),
            "paid_courses": format_results(paid_df)
        }

    def close(self):
        if self.driver:
            self.driver.close()

if __name__ == "__main__":
    # Test run
    rec = MOOCRecommender()
    res = rec.get_recommendations("I need a python developer who knows machine learning and sql.")
    print(res)
    rec.close()
