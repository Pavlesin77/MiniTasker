import os

# DEBUG režim za razvoj
DEBUG = True

# # Lokalna SQLite baza za testiranje
# SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

# Pratimo izmene u modelima (False za razvoj da ne puni log)
SQLALCHEMY_TRACK_MODIFICATIONS = False
