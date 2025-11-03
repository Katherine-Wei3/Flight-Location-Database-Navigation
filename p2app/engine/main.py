# p2app/engine/main.py
#
# ICS 33 Fall 2025
# Project 2: Learning to Fly
#
# An object that represents the engine of the application.
#
# This is the outermost layer of the part of the program that you'll need to build,
# which means that YOU WILL DEFINITELY NEED TO MAKE CHANGES TO THIS FILE.

from logging import exception, error

from p2app.events import *
from p2app.engine.app import App
# from p2app.engine.continents import ContinentsManager
# from p2app.engine.countries import CountriesManager
# from p2app.engine.regions import RegionsManager

class Engine:
    """An object that represents the application's engine, whose main role is to
    process events sent to it by the user interface, then generate events that are
    sent back to the user interface in response, allowing the user interface to be
    unaware of any details of how the engine is implemented.
    """

    def __init__(self):
        """Initializes the engine"""
        self.app = App()

    def process_event(self, event):
        """A generator function that processes one event sent from the user interface,
        yielding zero or more events in response."""

        try:
            if isinstance(event, OpenDatabaseEvent):
                yield from self.app.open_database(event)
            elif isinstance(event, QuitInitiatedEvent):
                yield from self.app.quit_application()
            elif isinstance(event, CloseDatabaseEvent):
                yield from self.app.close_data_file()

            elif isinstance(event, StartContinentSearchEvent):
                yield from self.app.continents_manager.search_continents(event)
            elif isinstance(event, LoadContinentEvent):
                yield from self.app.continents_manager.load_continents(event)
            elif isinstance(event, SaveNewContinentEvent):
                yield from self.app.continents_manager.save_new_continent(event)
            elif isinstance(event, SaveContinentEvent):
                yield from self.app.continents_manager.modify_continent(event)

            elif isinstance(event, StartCountrySearchEvent):
                yield from self.app.countries_manager.search_countries(event)
            elif isinstance(event, LoadCountryEvent):
                yield from self.app.countries_manager.load_countries(event)
            elif isinstance(event, SaveNewCountryEvent):
                yield from self.app.countries_manager.save_new_country(event)
            elif isinstance(event, SaveCountryEvent):
                yield from self.app.countries_manager.modify_country(event)

            elif isinstance(event, StartRegionSearchEvent):
                yield from self.app.regions_manager.search_regions(event)
            elif isinstance(event, LoadRegionEvent):
                yield from self.app.regions_manager.load_regions(event)
            elif isinstance(event, SaveNewRegionEvent):
                yield from self.app.regions_manager.save_new_region(event)
            elif isinstance(event, SaveRegionEvent):
                yield from self.app.regions_manager.modify_region(event)

        except Exception as e:
            yield ErrorEvent(str(e))