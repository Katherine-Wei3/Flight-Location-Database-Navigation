from p2app.events import *

class RegionsManager:
    def __init__(self, connection):
        """Initializes the continents manager class"""
        self._connection = connection


    def search_regions(self, event):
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


    def load_regions(self, event):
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


    def save_new_region(self, event):
        """Save new region by providing region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords"""
        try:
            keywords = None if event.region().keywords == '' else event.region().keywords
            wikipedia_link = None if event.region().wikipedia_link == '' else event.region().wikipedia_link
            cursor = self._connection.execute(
                "INSERT INTO region (region_code, local_code, name, continent_id, country_id, wikipedia_link, keywords) "
                "VALUES (?, ?, ?, ?, ?, ?, ?);",
                (
                    event.region().region_code,
                    event.region().local_code,
                    event.region().name,
                    event.region().continent_id,
                    event.region().country_id,
                    wikipedia_link,
                    keywords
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


    def modify_region(self, event):
        """Modify existing region given region_id"""
        try:
            keywords = None if event.region().keywords == '' else event.region().keywords
            wikipedia_link = None if event.region().wikipedia_link == '' else event.region().wikipedia_link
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
                     wikipedia_link,
                     keywords,
                     event.region().region_id
                )
            )
            self._connection.commit()
            yield RegionSavedEvent(event.region())
        except Exception as e:
            yield SaveRegionFailedEvent(str(e))


