#Taken from my assignment 67

import os
import psycopg2
from config import Config 

class Database:
    def __init__(self, autocommit=True):
        self.__connection = self.__connect()
        self.__connection.autocommit = autocommit

    def __connect(self):
        # write the command that return a connection to your database in cspostgres 
        # database server (use Config class defined in config.py).
        connection = psycopg2.connect(
            host=Config.HOST,
            database=Config.NAME,
            user=Config.USER,
            password=Config.PASSWORD,
            port=Config.PORT
        )
        return connection
     # -----------------------------------
    def __reconnect(self):
        try:
            self.close()
        except psycopg2.Error as f:
            pass
        self.__connection = self.__connect()
     # ----------------------------------
    def  db_conn (self): 
        return self.__connection
     # ----------------------------------
    def get_connection(self):
        """Returns the current database connection"""
        return self.__connection
     # ----------------------------------
    def close(self):
        '''Closes the connection'''
        if self.__connection is not None:
            self.__connection.close()
            self.__connection = None
     # ----------------------------------
    def get_cursor(self):
            for i in range(3):
                try:
                    return self.__connection.cursor()
                except Exception as e:
                    # Might need to reconnect
                    self.__reconnect()
     # ----------------------------------
     # -----------------------------------
    def __run_file(self, file_path):
        statement_parts = []
        with self.__connection.cursor() as cursor:
            # pdb.set_trace()
            with open(file_path, 'r') as f:
                for line in f:
                    if line[:2]=='--': continue
                    statement_parts.append(line)
                    if line.strip('\n').strip('\n\r').strip().endswith(';'):
                        statement = "".join( statement_parts).strip().rstrip(';')
                        if statement:
                            try:
                                # pdb.set_trace()
                                cursor.execute(statement)
                            except Exception as e:
                                print(e)
                        statement_parts = []
     # ----------------------------------
    def run_sql_script(self, sql_filename):
        if os.path.exists(sql_filename):
            self.__connect()
            self.__run_file(sql_filename)
            self.close()
        else:
            print('Invalid Path')
    # ===========================================================================
    # ----------------DML  (CRUD) queries (retrieve, insert, update, delete -----
    # ---------------------------------------------------------------------------
    # code the following methods (you may add/edit params if reasonable)
    # do the same for student and section tables
    # there is a room to factor up the code and present a generic code. 
    # exploit this after oyu finish all assignment's erquirements

    #_------------------------------------------------
   #FOR THE PROJECT DO IT YOURSELF, because you might want to do it differently than I would
    # ----------------------

# ===========================================================================
#  1.	Create one global variable:
# •	an instance of Database class that you call db.
import pdb
# pdb.set_trace()
db = Database()
# this db object is imported in the app packages and used (in the three routes) to handle
# user interactions (listing, creating a new item , ...)

# 2.	Call run_sql_script on database.sql  if the script (database.py) is run in isolation.
# this will allow you create the three tables and their sample data 
# in your cspostgres databse server. 
if __name__ == '__main__':
    # pdb.set_trace()
    db.run_sql_script('./database.sql')
