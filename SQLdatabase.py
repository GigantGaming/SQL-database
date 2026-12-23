
import pymysql
import os

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from dotenv import load_dotenv

load_dotenv()


class UserDatabase:

    def __init__(self):
        self.ph = PasswordHasher()

    def get_connection(self):

        return pymysql.connect(

            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),

            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            ssl={}

        )

    def create_table(self):

        connection = self.get_connection()

        try:

            with connection.cursor() as cursor:

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (

                        id INT AUTO_INCREMENT PRIMARY KEY,

                        username VARCHAR(255) NOT NULL UNIQUE,

                        user_pass VARCHAR(255) NOT NULL,

                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

                    )
                """)

            connection.commit()

        finally:
            connection.close()

    def save_user(self, username, password):

        hashed_password = self.ph.hash(password)

        connection = self.get_connection()

        try:

            with connection.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO users
                    (username, user_pass)

                    VALUES (%s, %s)
                """, (username, hashed_password))

            connection.commit()

        finally:
            connection.close()

    def get_user_data(self, username):

        connection = self.get_connection()

        try:

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT *
                    FROM users
                    WHERE username = %s
                """, (username,))

                return cursor.fetchone()

        finally:
            connection.close()

    def verify_user(self, username, password):

        user = self.get_user_data(username)

        if not user:
            return False

        try:

            return self.ph.verify(
                user["user_pass"],
                password
            )

        except VerifyMismatchError:
            return False
