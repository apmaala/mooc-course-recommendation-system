# 🎓 Graph-Based MOOC Course Recommendation System

> A graph-based recommendation system that analyzes job descriptions, extracts required skills using **Sentence Transformers**, and recommends relevant **MOOC courses** using **Neo4j Graph Database**. The system generates personalized learning paths by matching user skills with courses from multiple online learning platforms.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Neo4j](https://img.shields.io/badge/Neo4j-5.x-green)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-teal)
![Sentence Transformers](https://img.shields.io/badge/NLP-SentenceTransformers-orange)
![License](https://img.shields.io/badge/License-Educational-red)

---

## ✨ Features

- 🔍 Extracts technical skills from job descriptions using Sentence Transformers.
- 🎓 Recommends relevant MOOC courses based on extracted skills.
- 🕸️ Uses Neo4j Graph Database for relationship-based recommendations.
- 📊 Ranks courses using skill match, ratings, reviews, and course cost.
- 💰 Provides separate recommendations for Free and Paid courses.
- ⚡ Exposes recommendation services through FastAPI REST APIs.
- 🔒 Uses environment variables for secure database configuration.

---

## 🛠️ Tech Stack

- **Programming Language:** Python
- **Database:** Neo4j Graph Database
- **Backend:** FastAPI
- **NLP:** Sentence Transformers
- **Frontend:** HTML, CSS, JavaScript
- **Query Language:** Cypher
- **Version Control:** Git & GitHub

---

## 🏗️ Architecture

```mermaid
graph TD
    A[Job Description] --> B[Sentence Transformers]
    B --> C[Skill Extraction]
    C --> D[Neo4j Graph Database]
    D --> E[Recommendation Engine]
    E --> F[Ranked MOOC Courses]
```

---

## 📂 Project Structure

```text
mooc-course-recommendation-system/
│
├── api.py                    # FastAPI application
├── recommender.py            # Recommendation engine
├── loader.py                 # Loads data into Neo4j
├── generate_data.py          # Generates synthetic datasets
├── run_sample.py             # Sample recommendation script
│
├── constraints.cypher        # Neo4j constraints
├── import_script.cypher      # Neo4j import queries
│
├── courses.csv               # Course dataset
├── skills.csv                # Skills dataset
├── providers.csv             # MOOC providers
├── reviews.csv               # Course reviews
├── course_skills.csv         # Course-Skill mappings
│
├── index.html                # Frontend UI
├── style.css                 # Stylesheet
├── app.js                    # Frontend logic
│
├── requirements.txt          # Python dependencies
├── .env.template             # Environment variables template
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/apmaala/mooc-course-recommendation-system.git
cd mooc-course-recommendation-system
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Rename `.env.template` to `.env` and update your Neo4j credentials.

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

---

## ▶️ Running the Project

### Generate Synthetic Dataset

```bash
python generate_data.py
```

### Load Data into Neo4j

```bash
python loader.py
```

### Run Sample Recommendation

```bash
python run_sample.py
```

### Start the FastAPI Server

```bash
python api.py
```

Open the API documentation in your browser:

```text
http://localhost:8000/docs
```

---

## 📡 API Example

### Endpoint

```http
POST /recommend
```

### Request Body

```json
{
  "job_description": "Looking for a Python Developer with SQL and Machine Learning skills.",
  "max_paid_cost": 50,
  "k_free": 5,
  "k_paid": 5
}
```

### Sample Response

```json
{
  "free_courses": [
    {
      "course": "Python for Everybody",
      "provider": "Coursera",
      "rating": 4.8
    }
  ],
  "paid_courses": [
    {
      "course": "Machine Learning A-Z",
      "provider": "Udemy",
      "rating": 4.7,
      "price": 39.99
    }
  ]
}
```

---

## 📸 Screenshots

> Add screenshots after running the project.

```text
screenshots/
├── homepage.png
├── swagger-api.png
├── recommendation-output.png
├── neo4j-browser.png
```

---

## 🔮 Future Enhancements

- 🤖 AI-powered personalized learning paths.
- 📄 Resume analysis for automatic skill extraction.
- 🌐 Support for additional MOOC platforms.
- 📈 Learning progress tracking and analytics.
- 🔐 User authentication and personalized dashboards.
- ☁️ Cloud deployment using Docker and AWS.

---

## 👨‍💻 Author

**Malashree A P**

MCA Graduate | Aspiring Software Engineer

- GitHub: https://github.com/apmaala

---

## 📄 License

This project is developed for educational and learning purposes.

You are free to use, modify, and extend this project for academic and personal learning.
