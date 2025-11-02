# p2app/engine/main.py
#
# ICS 33 Fall 2025
# Project 2: Learning to Fly
#
# An object that represents the engine of the application.
#
# This is the outermost layer of the part of the program that you'll need to build,
# which means that YOU WILL DEFINITELY NEED TO MAKE CHANGES TO THIS FILE.

import sqlite3
from logging import exception, error

from p2app.events import *

class Engine:
    """An object that represents the application's engine, whose main role is to
    process events sent to it by the user interface, then generate events that are
    sent back to the user interface in response, allowing the user interface to be
    unaware of any details of how the engine is implemented.
    """

    def __init__(self):
        """Initializes the engine"""
        self._connection = None


    def process_event(self, event):
        """A generator function that processes one event sent from the user interface,
        yielding zero or more events in response."""

        # This is a way to write a generator function that always yields zero values.
        # You'll want to remove this and replace it with your own code, once you start
        # writing your engine, but this at least allows the program to run.
        try:
            if isinstance(event, OpenDatabaseEvent):
                yield from self._open_database(event)
            elif isinstance(event, QuitInitiatedEvent):
                yield from self._quit_application()
            elif isinstance(event, CloseDatabaseEvent):
                yield from self._close_data_file()
            elif isinstance(event, StartContinentSearchEvent):
                yield from self._search_continents(event)
            elif isinstance(event, LoadContinentEvent):
                yield from self._load_continents(event)
            elif isinstance(event, SaveNewContinentEvent):
                yield from self._save_new_continent(event)
            elif isinstance(event, SaveContinentEvent):
                yield from self._modify_continent(event)

            elif isinstance(event, StartCountrySearchEvent):
                yield from self._search_countries(event)
            elif isinstance(event, LoadCountryEvent):
                yield from self._load_countries(event)
            elif isinstance(event, SaveNewCountryEvent):
                yield from self._save_new_country(event)
            elif isinstance(event, SaveCountryEvent):
                yield from self._modify_country(event)

            elif isinstance(event, StartRegionSearchEvent):
                yield from self._search_regions(event)
            elif isinstance(event, LoadRegionEvent):
                yield from self._load_regions(event)
            elif isinstance(event, SaveNewRegionEvent):
                yield from self._save_new_region(event)
            elif isinstance(event, SaveRegionEvent):
                yield from self._modify_region(event)

        except Exception as e:
            yield ErrorEvent(str(e))


    def _open_database(self, event: OpenDatabaseEvent):
        """Attempt to open a SQLite database file"""
        try:
            self._connection = sqlite3.connect(str(event.path()))
            self._connection.execute("PRAGMA foreign_keys = ON;")
            yield DatabaseOpenedEvent(event.path())
        except Exception as e:
            yield DatabaseOpenFailedEvent(str(e))


    def _quit_application(self):
        """Handle user quitting the application"""
        if self._connection:
            self._connection.close()
            self._connection = None
            yield DatabaseClosedEvent()
        yield EndApplicationEvent()


    def _close_data_file(self):
        """Handle user closing the currently open database file"""
        if self._connection:
            self._connection.close()
            self._connection = None
            yield DatabaseClosedEvent()


    def _search_continents(self, event):
        """Searches for continents in database, yields one ContinentSearchResultEvent for each continent found in the search"""
        cursor = self._connection.execute(
            "SELECT continent_id, continent_code, name FROM continent WHERE name = ? OR continent_code = ?;",
            (event.name(), event.continent_code())
        )
        for continent_id, code, name in cursor.fetchall():
            yield ContinentSearchResultEvent(Continent(continent_id, code, name))


    def _load_continents(self, event):
        """Loads a continent using its continent_id."""
        cursor = self._connection.execute(
            "SELECT continent_id, continent_code, name FROM continent WHERE continent_id = ?;",
            (event.continent_id(),)
        )
        continent_id, code, name = cursor.fetchone()
        yield ContinentLoadedEvent(Continent(continent_id, code, name))


    def _save_new_continent(self, event):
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


    def _modify_continent(self, event):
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


    def _search_countries(self, event):
        """Searches for countries in database, yields one CountrySearchResultEvent for each country found in the search"""
        cursor = self._connection.execute(
            "SELECT country_id, country_code, name, continent_id, wikipedia_link, keywords "
            "FROM country "
            "WHERE name = ? OR country_code = ?;",
            (event.name(), event.country_code())
        )
        for country_id, country_code, name, continent_id, wikipedia_link, keywords in cursor.fetchall():
            yield CountrySearchResultEvent(Country(country_id, country_code, name, continent_id, wikipedia_link, keywords))


    def _load_countries(self, event):
        """Loads a country using its country_id."""
        cursor = self._connection.execute(
            "SELECT country_id, country_code, name, continent_id, wikipedia_link, keywords "
            "FROM country "
            "WHERE country_id = ?",
            (event.country_id(),)
        )
        country_id, country_code, name, continent_id, wikipedia_link, keywords = cursor.fetchone()
        yield CountryLoadedEvent(Country(country_id, country_code, name, continent_id, wikipedia_link, keywords))


    def _save_new_country(self, event):
        """ Save new country by providing country_code, name, continent_id, wikipedia_link, keywords"""
        # FIXME: check if new country is saved successfully
        try:
            cursor = self._connection.execute(
            "INSERT INTO country (country_code, name, continent_id, wikipedia_link, keywords) VALUES (?, ?, ?, ?, ?);",
            (
                event.country().country_code,
                event.country().name,
                event.country().continent_id,
                event.country().wikipedia_link,
                event.country().keywords)
            )
            self._connection.commit()
            country_id = cursor.lastrowid
            yield CountrySavedEvent(Country(country_id, event.country().country_code, event.country().name, event.country().continent_id, event.country().wikipedia_link, event.country().keywords))
        except Exception as e:
            yield SaveCountryFailedEvent(str(e))


    def _modify_country(self, event):
        try:
            self._connection.execute(
                "UPDATE country "
                "SET country_code = ?, name = ?, continent_id = ?, wikipedia_link = ?, keywords = ? "
                "WHERE country_id = ?;",
                (
                    event.country().country_code,
                    event.country().name,
                    event.country().continent_id,
                    event.country().wikipedia_link,
                    event.country().keywords,
                    event.country().country_id
                )
            )
            self._connection.commit()
            yield CountrySavedEvent(event.country())
        except Exception as e:
            yield SaveCountryFailedEvent(str(e))


    def _search_regions(self, event):
        """Search for regions using region_code or local_code or name"""
        cursor = self._connection.execute(
            "SELECT region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords "
            "FROM region "
            "WHERE region_code = ? OR local_code = ? OR name = ?;",
            (event.region_code(), event.local_code(), event.name())
        )
        for region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords in cursor.fetchall():
            yield RegionSearchResultEvent(
                Region(region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords))


    def _load_regions(self, event):
        """Loads a region using its region_id."""
        cursor = self._connection.execute(
            "SELECT region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords "
            "FROM region "
            "WHERE region_id = ?",
            (event.region_id(),)
        )
        region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords = cursor.fetchone()
        yield RegionLoadedEvent(
            Region(region_id, region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords)
        )


    def _save_new_region(self, event):
        """Save new region by providing region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords"""
        try:
            cursor = self._connection.execute(
                "INSERT INTO region (region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords) "
                "VALUES (?, ?, ?, ?, ?, ?, ?);",
                (
                    event.region().region_code,
                    event.region().local_code,
                    event.region().name,
                    event.region().continent_id,
                    event.region().country_id,
                    event.region().wikipedia_link,
                    event.region().keywords
                )
            )
            self._connection.commit()
            region_id = cursor.lastrowid
            yield RegionSavedEvent(
                Region(region_id,
                        event.region().region_code,
                        event.region().local_code,
                        event.region().name,
                        event.region().continent_id,
                        event.region().country_id,
                        event.region().wikipedia_link,
                        event.region().keywords)
            )
        except Exception as e:
            yield SaveRegionFailedEvent(str(e))


    def _modify_region(self, event):
        try:
            self._connection.execute(
                "UPDATE region "
                "SET region_code = ?, local_code = ?, name = ?, continent_id = ?, country_id = ?, wikipedia_link = ?, keywords = ? "
                "WHERE region_id = ?;",
                (
                    event.region().region_code,
                     event.region().local_code,
                     event.region().name,
                     event.region().continent_id,
                     event.region().country_id,
                     event.region().wikipedia_link,
                     event.region().keywords,
                     event.region().region_id
                )
            )
            self._connection.commit()
            yield RegionSavedEvent(event.region())
        except Exception as e:
            yield SaveRegionFailedEvent(str(e))

