from .database_utils import get_connection

class Article:
    def __init__(self, title, author, magazine):
        if not isinstance(title, str) or len(title) == 0:
            raise ValueError("Title must be a non-empty string")
        self._title = title
        self._author = author
        self._magazine = magazine
        self._id = None

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def magazine(self):
        return self._magazine

    @classmethod
    def new_from_db(cls, row):
        from .author import Author
        from .magazine import Magazine
        author = Author.find_by_id(row[2])
        magazine = Magazine.find_by_id(row[3])
        article = cls(row[1], author, magazine)
        article._id = row[0]
        return article

    @classmethod
    def find_by_id(cls, id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM articles WHERE id = ?", (id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return cls.new_from_db(row)
        return None

    def save(self):
        conn = get_connection()
        cursor = conn.cursor()
        if self._id:
            cursor.execute("UPDATE articles SET title = ?, author_id = ?, magazine_id = ? WHERE id = ?", (self._title, self._author._id, self._magazine._id, self._id))
        else:
            cursor.execute("INSERT INTO articles (title, author_id, magazine_id) VALUES (?, ?, ?)", (self._title, self._author._id, self._magazine._id))
            self._id = cursor.lastrowid
        conn.commit()
        conn.close()
