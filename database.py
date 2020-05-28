import mysql.connector
import config
from mysql.connector import errorcode


def start_sql_connection():
    "This function is for getting a connection and cursor to the database."

    try:
        sql_connection = mysql.connector.connect(**{
            'host': config.dbhost,
            'user': config.dbuser,
            'password': config.dbpass,
            'use_pure': True,
            'autocommit': True
        })
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("Database does not exist")
        else:
            print(err)
    'Check the cursor functionality. Not sure how this works.'
    'mysql.connector.errors.OperationalError: MySQL Connection not available'
    sql_cursor = sql_connection.cursor(prepared=True)

    return sql_connection, sql_cursor


def select(stmt, params=None):
    """
    This function is used for select statements.
    Returns a list of dictionaries of column names and results, even if there is only a single result.
    None on empty results.
    \nParams
        stmt: the select MySQL statement
        params: the binding parameters to replace all ?
    """

    # Put it in a try to catch errors with execute and fetchall. This should prevent all errors, and just return None on an error.
    try:
        # Get the connection and the cursor.
        sql_connection, sql_cursor = start_sql_connection()
        # Execute with the cursor.
        if params:
            sql_cursor.execute(stmt, params)
        else:
            sql_cursor.execute(stmt)

        # Get the column names for the select.
        column_names = sql_cursor.column_names
        # Return a list of dictionaries zipped with the column names for easy indexing.
        return_values = [dict(zip(column_names, row))
                         for row in sql_cursor.fetchall()]

        # Close the SQL connection.
        sql_cursor.close()
        sql_connection.close()

        return return_values
    except Exception as e:
        print(e)
        return None


def other(stmt, params=None, return_id=False):
    """
    This function is used for other statements that are not their own functions.
    \nParams
        stmt: the MySQL statement
        params: the binding parameters to replace all ?
    """

    # Get the connection and the cursor.
    sql_connection, sql_cursor = start_sql_connection()
    # Execute with the cursor.
    sql_cursor.execute(stmt, params)

    return_value = True if sql_cursor.rowcount > 0 else False
    last_id = sql_cursor.lastrowid

    # Close the SQL connection.
    sql_cursor.close()
    sql_connection.close()

    if return_id:
        return return_value, last_id
    else:
        return return_value



def checkMMR(platform_id):
    """
    This function is for checking if a player exists within the database and
    if they have an MMR value.
    \nParams:
        platform_id -> Steam, Xbox, or PSN ID 
    """

    query = 'SELECT peak_MMR FROM BubbleData.players WHERE platform_id=?'

    player_MMR = select(query, (platform_id, ))
    return player_MMR


def change_player_team(player, team=None):
    """
    This function is for updating a players team.
    \nParams:
        player -> ID of the player
        team -> ID of the team
    """

    query = 'UPDATE players SET team=? WHERE discord_id=?'
    return other(query, (team, player))
