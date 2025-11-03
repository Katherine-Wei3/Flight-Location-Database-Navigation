from p2app.events import *

class CountriesManager:
    def __init__(self, connection):
        """Initializes the continents manager class"""
        self._connection = connection


    def search_countries(self, event):
        """Search for countries in database, yields one CountrySearchResultEvent for each country found in the search"""
        cursor = self._connection.execute(
            "SELECT country_id, country_code, name, continent_id, wikipedia_link, keywords "
            "FROM country "
            "WHERE name = ? OR country_code = ?;",
            (event.name(), event.country_code())
        )
        for country_id, country_code, name, continent_id, wikipedia_link, keywords in cursor.fetchall():
            yield CountrySearchResultEvent(Country(country_id, country_code, name, continent_id, wikipedia_link, keywords))


    def load_countries(self, event):
        """Loads a country using its country_id."""
        cursor = self._connection.execute(
            "SELECT country_id, country_code, name, continent_id, wikipedia_link, keywords "
            "FROM country "
            "WHERE country_id = ?",
            (event.country_id(),)
        )
        country_id, country_code, name, continent_id, wikipedia_link, keywords = cursor.fetchone()
        yield CountryLoadedEvent(Country(country_id, country_code, name, continent_id, wikipedia_link, keywords))


    def save_new_country(self, event):
        """ Save new country by providing country_code, name, continent_id, wikipedia_link, keywords"""
        try:
            keywords = None if event.country().keywords == '' else event.country().keywords
            cursor = self._connection.execute(
            "INSERT INTO country (country_code, name, continent_id, wikipedia_link, keywords) VALUES (?, ?, ?, ?, ?);",
            (
                event.country().country_code,
                event.country().name,
                event.country().continent_id,
                event.country().wikipedia_link,
                keywords)
            )
            self._connection.commit()
            country_id = cursor.lastrowid
            yield CountrySavedEvent(Country(country_id, event.country().country_code, event.country().name, event.country().continent_id, event.country().wikipedia_link, event.country().keywords))
        except Exception as e:
            yield SaveCountryFailedEvent(str(e))


    def modify_country(self, event):
        """Modify existing country given region_id"""
        try:
            keywords = None if event.country().keywords == '' else event.country().keywords
            self._connection.execute(
                "UPDATE country "
                "SET country_code = ?, name = ?, continent_id = ?, wikipedia_link = ?, keywords = ? "
                "WHERE country_id = ?;",
                (
                    event.country().country_code,
                    event.country().name,
                    event.country().continent_id,
                    event.country().wikipedia_link,
                    keywords,
                    event.country().country_id
                )
            )
            self._connection.commit()
            yield CountrySavedEvent(event.country())
        except Exception as e:
            yield SaveCountryFailedEvent(str(e))



