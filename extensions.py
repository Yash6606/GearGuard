import pymysql

class MySQL:
    def __init__(self):
        self.connection = None

    def init_app(self, app):
        self.connection = pymysql.connect(
            host=app.config["MYSQL_HOST"],
            user=app.config["MYSQL_USER"],
            password=app.config["MYSQL_PASSWORD"],
            database=app.config["MYSQL_DB"],
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )

mysql = MySQL()
