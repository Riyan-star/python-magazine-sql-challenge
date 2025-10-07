from .database_utils import get_connection

class Magazine:
    def __init__(self, name, category):
        if not isinstance(name, str) or len(name) == 0:
            raise ValueError("Name must be a non-empty string")
        if not isinstance(category, str) or len(category) == 0:
            raise ValueError("Category must be a non-empty string")
        self._name = name
        self._category = category
        self._id = None

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or len(value) == 0:
            raise ValueError("Name must be a non-empty string")
        self._name = value

    @property
    def category(self):
        return self._category

    @category.setter
    def category(self, value):
        if not isinstance(value, str) or len(value) == 0:
            raise ValueError("Category must be a non-empty string")
        self._category = value

    @classmethod
    def new_from_db(cls, row):
        magazine = cls(row[1], row[2])
        magazine._id = row[0]
        return magazine

    @classmethod
    def find_by_id(cls, id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM magazines WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return cls.new_from_db(row)
        return None

    def save(self):
        conn = get_connection()
        cursor = conn.cursor()
        if self._id:
            cursor.execute("UPDATE magazines SET name = ?, category = ? WHERE id = ?", (self._name, self._category, self._id))
        else:
            cursor.execute("INSERT INTO magazines (name, category) VALUES (?, ?)", (self._name, self._category))
            self._id = cursor.lastrowid
        conn.commit()
        conn.close()

    def articles(self):
        from .article import Article
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM articles WHERE magazine_id = ?", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        return [Article.new_from_db(row) for row in rows]

    def contributors(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT authors.* FROM authors JOIN articles ON authors.id = articles.author_id WHERE articles.magazine_id = ?", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        from .author import Author
        return [Author.new_from_db(row) for row in rows]

    def article_titles(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title FROM articles WHERE magazine_id = ?", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]

    def contributing_authors(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT authors.* FROM authors JOIN articles ON authors.id = articles.author_id WHERE articles.magazine_id = ? GROUP BY authors.id HAVING COUNT(articles.id) > 2", (self._id,))
        rows = cursor.fetchall()
        conn.close()
        from .author import Author
        return [Author.new_from_db(row) for row in rows]

    @classmethod
    def top_publisher(cls):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT magazine_id, COUNT(id) as article_count FROM articles GROUP BY magazine_id ORDER BY article_count DESC LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        if row:
            return cls.find_by_id(row[0])
        return None
