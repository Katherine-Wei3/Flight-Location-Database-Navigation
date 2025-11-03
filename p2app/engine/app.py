import sqlite3
from p2app.engine.continents import ContinentsManager
from p2app.engine.countries import CountriesManager
from p2app.engine.regions import RegionsManager
from p2app.events import *

class App:
    def __init__(self):
        """ Initializes the application and manages database access"""
        self._connection = None
        self.continents_manager = None
        self.countries_manager = None
        self.regions_manager = None

    def open_database(self, event: OpenDatabaseEvent):
        """Attempt to open a SQLite database file"""
        try:
            self._connection = sqlite3.connect(str(event.path()))
            self._connection.execute("PRAGMA foreign_keys = ON;")
            self.continents_manager = ContinentsManager(self._connection)
            self.countries_manager = CountriesManager(self._connection)
            self.regions_manager = RegionsManager(self._connection)
            yield DatabaseOpenedEvent(event.path())
        except Exception as e:
            yield DatabaseOpenFailedEvent(str(e))


    def quit_application(self):
        """Handle user quitting the application"""
        if self._connection:
            self._connection.close()
            self._connection = None
            yield DatabaseClosedEvent()
        yield EndApplicationEvent()


    def close_data_file(self):
        """Handle user closing the currently open database file"""
        if self._connection:
            self._connection.close()
            self._connection = None
            yield DatabaseClosedEvent()


