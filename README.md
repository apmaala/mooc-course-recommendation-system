# Graph-Based MOOC Course Recommendation System

A complete recommendation system that suggests MOOC courses (Coursera, Udemy, etc.) based on a user's job description. It uses **Neo4j** for graph data storage and **Sentence Transformers** (NLP) for skill extraction and matching.

## Architecture

1.  **Input**: User provides a Job Description and constraints (max cost, etc.).
2.  **Skill Extraction**: System checks the Job Description against the `Skill` nodes in Neo4j using Sentence Transformers (Semantic Search).
3.  **Graph Query**: Candidates are found using `(Course)-[:COVERS]->(Skill)` relationships.
4.  **Ranking**: Hybrid scoring based on Skill Match, Course Rating, Reviews (Popularity), and Cost.
5.  **Output**: Ranked lists of Free and Paid courses.

### Graph Schema

- **Nodes**: `Course`, `Skill`, `Provider`, `User`
- **Relationships**:
  - `(Course)-[:COVERS]->(Skill)`
  - `(Course)-[:PROVIDED_BY]->(Provider)`
  - `(User)-[:REVIEWED {rating, ts}]->(Course)`

## Prerequisites

- Python 3.8+
- Neo4j Database (Desktop or Aura)
- git (optional)

## Setup and Installation

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Setup**:
    - Rename `.env.template` to `.env`.
    - Edit `.env` and add your Neo4j credentials:
      ```
      NEO4J_URI=bolt://localhost:7687
      NEO4J_USER=neo4j
      NEO4J_PASSWORD=your_secure_password
      ```

## Running the System

### Step 1: Generate Synthetic Data
Generate `courses.csv`, `skills.csv`, etc.
```bash
python generate_data.py
```

### Step 2: Load Data into Neo4j
Ensure your Neo4j database is running. Then run the loader script.
```bash
python loader.py
```
*Note: This script creates constraints/indexes and loads the CSV data directly into the database.*

### Step 3: Run Sample Script
Test the logic with a sample job description.
```bash
python run_sample.py
```

### Step 4: Run the API
Start the FastAPI server.
```bash
python api.py
```
Access the API docs at: `http://localhost:8000/docs`.

## API Usage

**Endpoint**: `POST /recommend`

**Payload**:
```json
{
  "job_description": "Looking for a Data Scientist with Python and SQL skills.",
  "max_paid_cost": 50,
  "k_free": 5,
  "k_paid": 5
}
```

## Logic Explanation

The recommendation score is calculated as:
$$ Score = \alpha \cdot \text{SkillMatch} + \beta \cdot \text{RatingScore} + 0.1 \cdot \text{Popularity} - \gamma \cdot \text{CostPenalty} $$

- **SkillMatch**: Proportion of extracted skills covered by the course.
- **RatingScore**: Normalized average rating.
- **CostPenalty**: Higher penalty for expensive courses (relative to `max_paid_cost`).

A semantic search (Sentence-BERT) is used to map the input text to the standardized Skills graph.
