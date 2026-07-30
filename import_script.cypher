// Import Providers
LOAD CSV WITH HEADERS FROM 'file:///providers.csv' AS row
MERGE (p:Provider {name: row.name});

// Import Skills
LOAD CSV WITH HEADERS FROM 'file:///skills.csv' AS row
MERGE (s:Skill {name: row.name});

// Import Courses
LOAD CSV WITH HEADERS FROM 'file:///courses.csv' AS row
MERGE (c:Course {courseId: row.courseId})
SET c.title = row.title,
    c.provider = row.provider,
    c.is_free = toBoolean(row.is_free),
    c.cost = toFloat(row.cost),
    c.url = row.url,
    c.description = row.description,
    c.avg_rating = toFloat(row.avg_rating),
    c.num_reviews = toInteger(row.num_reviews)
WITH c, row
MATCH (p:Provider {name: row.provider})
MERGE (c)-[:PROVIDED_BY]->(p);

// Import Course-Skill Relationships
LOAD CSV WITH HEADERS FROM 'file:///course_skills.csv' AS row
MATCH (c:Course {courseId: row.courseId})
MATCH (s:Skill {name: row.skill_name})
MERGE (c)-[:COVERS]->(s);

// Import Reviews (Optional)
LOAD CSV WITH HEADERS FROM 'file:///reviews.csv' AS row
MERGE (u:User {userId: row.userId})
MATCH (c:Course {courseId: row.courseId})
MERGE (u)-[:REVIEWED {rating: toFloat(row.rating), ts: toInteger(row.ts)}]->(c);
