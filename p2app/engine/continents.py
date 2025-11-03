from p2app.events import *

class ContinentsManager:
    def __init__(self, connection):
        """Initializes the continents manager class"""
        self._connection = connection

    def search_continents(self, event):
        """Searches for continents in database, yields one ContinentSearchResultEvent for each continent found in the search"""
        cursor = self._connection.execute(
            "SELECT continent_id, continent_code, name FROM continent WHERE name = ? OR continent_code = ?;",
            (event.name(), event.continent_code())
        )
        for continent_id, code, name in cursor.fetchall():
            yield ContinentSearchResultEvent(Continent(continent_id, code, name))


    def load_continents(self, event):
        """Loads a continent using its continent_id."""
        cursor = self._connection.execute(
            "SELECT continent_id, continent_code, name FROM continent WHERE continent_id = ?;",
            (event.continent_id(),)
        )
        continent_id, code, name = cursor.fetchone()
        yield ContinentLoadedEvent(Continent(continent_id, code, name))


    def save_new_continent(self, event):
        """Save new continent by providing continent_code, name"""
        try:
            cursor = self._connection.execute(
                "INSERT INTO continent (continent_code, name) VALUES (?, ?);",
                (event.continent().continent_code, event.continent().name)
            )
            self._connection.commit()
            continent_id = cursor.lastrowid
            yield ContinentSavedEvent(
                continents.Continent(continent_id, event.continent().continent_code,
                                     event.continent().name)
            )
        except Exception as e:
            yield SaveContinentFailedEvent(str(e))


    def modify_continent(self, event):
        """Modify existing continent given region_id"""
        try:
            cursor = self._connection.execute(
                "UPDATE continent "
                "SET continent_code = ?, name = ? "
                "WHERE continent_id = ?;",
                (
                    event.continent().continent_code,
                    event.continent().name,
                    event.continent().continent_id
                )
            )
            self._connection.commit()
            yield ContinentSavedEvent(event.continent())
        except Exception as e:
            yield SaveContinentFailedEvent(str(e))