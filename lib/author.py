from .database_utils import get_connection

class Author:
    def __init__(self, name):
        if not isinstance(name, str) or len(name) == 0:
            raise ValueError("Name must be a non-empty string")
        self._name = name
        self._id = None

    @property
    def name(self):
        return self._name

    @classmethod
    def new_from_db(cls, row):
        author = cls(row[1])
        author._id = row[0]
        return author

    @classmethod
    def find_by_id(cls, id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM authors WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return cls.new_from_db(row)
        return None

    def save(self):
        conn = get_connection()
        cursor = conn.cursor()
        if self._id:
            cursor.execute("UPDATE authors SET name = ? WHERE id = ?", (self._name, self._id))
        else:
            cursor.execute("INSERT INTO authors (name) VALUES (?)", (self._name,))
            self._id = cursor.lastrowid
        conn.commit()
        conn.close()

    def articles(self):
        from .article import Article
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM articles WHERE author_id = ?", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        return [Article.new_from_db(row) for row in rows]

    def magazines(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT magazines.* FROM magazines JOIN articles ON magazines.id = articles.magazine_id WHERE articles.author_id = ?", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        from .magazine import Magazine
        return [Magazine.new_from_db(row) for row in rows]

    def add_article(self, magazine, title):
        from .article import Article
        article = Article(title, self, magazine)
        article.save()
        return article

    def topic_areas(self):
        magazines = self.magazines()
        return list(set(m.category for m in magazines))
