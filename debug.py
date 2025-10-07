import ipdb
from lib.database_utils import create_tables
from lib.author import Author
from lib.magazine import Magazine
from lib.article import Article

# Create tables
create_tables()

# Create some test data
author1 = Author("John Doe")
author1.save()

author2 = Author("Jane Smith")
author2.save()

magazine1 = Magazine("Tech Weekly", "Technology")
magazine1.save()

magazine2 = Magazine("Science Today", "Science")
magazine2.save()

# Add articles
article1 = author1.add_article(magazine1, "AI Advances")
article2 = author1.add_article(magazine1, "Machine Learning Basics")
article3 = author1.add_article(magazine2, "Quantum Physics")
article4 = author2.add_article(magazine1, "Web Development Trends")
article5 = author2.add_article(magazine1, "Data Science Insights")

# Test relationships
print("Author1 articles:", [a.title for a in author1.articles()])
print("Magazine1 contributors:", [a.name for a in magazine1.contributors()])
print("Author1 magazines:", [m.name for m in author1.magazines()])
print("Author1 topic areas:", author1.topic_areas())
print("Magazine1 article titles:", magazine1.article_titles())
print("Magazine1 contributing authors:", [a.name for a in magazine1.contributing_authors()])
print("Top publisher:", Magazine.top_publisher().name if Magazine.top_publisher() else "None")

# Enter ipdb for manual testing
ipdb.set_trace()
