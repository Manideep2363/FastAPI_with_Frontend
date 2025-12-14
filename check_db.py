from database import session
import database_models

if __name__ == '__main__':
    db = session()
    try:
        print('count:', db.query(database_models.Product).count())
    finally:
        db.close()
