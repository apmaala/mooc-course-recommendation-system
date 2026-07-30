import pandas as pd
import random
import uuid
from datetime import datetime, timedelta

# Constants
NUM_COURSES = 550
PLATFORMS = ['Coursera', 'Udemy', 'edX', 'FutureLearn']
DOMAINS = ['Data Science', 'Web Development', 'Machine Learning', 'Cybersecurity', 'Cloud Computing', 'Marketing', 'Business', 'Design']
SKILLS_DB = {
    'Data Science': ['Python', 'Pandas', 'NumPy', 'Data Visualization', 'SQL', 'Statistics', 'Big Data', 'Data Mining'],
    'Web Development': ['HTML', 'CSS', 'JavaScript', 'React', 'Node.js', 'Django', 'Vue.js', 'TypeScript', 'Full Stack'],
    'Machine Learning': ['Python', 'TensorFlow', 'PyTorch', 'Scikit-Learn', 'Deep Learning', 'NLP', 'Artificial Intelligence', 'Computer Vision', 'Reinforcement Learning'],
    'Cybersecurity': ['Network Security', 'Ethical Hacking', 'Cryptography', 'Linux', 'Firewalls', 'Penetration Testing', 'Cyber Defense'],
    'Cloud Computing': ['AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes', 'DevOps', 'Microservices', 'Terraform'],
    'Marketing': ['SEO', 'Content Marketing', 'Social Media', 'Google Analytics', 'Branding', 'Digital Marketing', 'Copywriting'],
    'Business': ['Leadership', 'Management', 'Finance', 'Strategy', 'Communication', 'Project Management', 'Entrepreneurship'],
    'Design': ['Photoshop', 'Illustrator', 'Figma', 'UI/UX', 'Graphic Design', 'Adobe XD', 'Prototyping']
}

def generate_data():
    print("Generating synthetic data...")

    # 1. Providers
    providers = [{'name': p} for p in PLATFORMS]
    df_providers = pd.DataFrame(providers)
    df_providers.to_csv('providers.csv', index=False)
    
    # 2. Skills
    all_skills = set()
    for skills in SKILLS_DB.values():
        all_skills.update(skills)
    skills_list = [{'name': s} for s in all_skills]
    df_skills = pd.DataFrame(skills_list)
    df_skills.to_csv('skills.csv', index=False)
    
    # 3. Courses
    courses = []
    course_skills = []
    
    for i in range(NUM_COURSES):
        course_id = f"c_{i+1000}"
        domain = random.choice(DOMAINS)
        provider = random.choice(PLATFORMS)
        
        # Title generation
        level = random.choice(['Beginner', 'Intermediate', 'Advanced', 'Mastery', 'Bootcamp'])
        topic = random.choice(SKILLS_DB[domain])
        title = f"{topic} {level} Course on {provider}"
        
        is_free = random.random() < 0.2  # 20% free
        cost = 0.0 if is_free else round(random.uniform(10.0, 200.0), 2)
        
        course = {
            'courseId': course_id,
            'title': title,
            'provider': provider,
            'is_free': is_free,
            'cost': cost,
            'url': f"https://{provider.lower()}.com/course/{course_id}",
            'description': f"Learn {topic} in this {level} course. Master the fundamentals of {domain}.",
            'avg_rating': round(random.uniform(3.5, 5.0), 2),
            'num_reviews': random.randint(10, 5000)
        }
        courses.append(course)
        
        # Link skills
        num_skills = random.randint(1, 4)
        selected_skills = random.sample(SKILLS_DB[domain], k=min(num_skills, len(SKILLS_DB[domain])))
        # Ensure the main topic is included
        if topic not in selected_skills:
            selected_skills[0] = topic
            
        for skill in selected_skills:
            course_skills.append({'courseId': course_id, 'skill_name': skill})

    df_courses = pd.DataFrame(courses)
    df_courses.to_csv('courses.csv', index=False)
    
    df_course_skills = pd.DataFrame(course_skills)
    df_course_skills.to_csv('course_skills.csv', index=False)
    
    # 4. Reviews (User - REVIEWED -> Course)
    # Generate some users
    users = []
    for j in range(200):
        users.append({'userId': f"u_{j+100}", 'name': f"User_{j+100}"})
    
    reviews = []
    # Generate random interactions
    for _ in range(1000):
        u = random.choice(users)
        c = random.choice(courses)
        rating = round(random.uniform(1.0, 5.0), 1)
        ts = int((datetime.now() - timedelta(days=random.randint(1, 365))).timestamp())
        
        reviews.append({
            'userId': u['userId'],
            'courseId': c['courseId'],
            'rating': rating,
            'ts': ts
        })
        
    df_reviews = pd.DataFrame(reviews)
    df_reviews.to_csv('reviews.csv', index=False)
    
    print("Data generation complete. CSV files created.")

if __name__ == "__main__":
    generate_data()
