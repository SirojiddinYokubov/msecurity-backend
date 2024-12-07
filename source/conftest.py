""" Pytest configuration file """

# pylint: disable=redefined-outer-name

import pytest


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """This fixture is used to setup the database before running tests."""
    print("Setting up database")
    # with django_db_blocker.unblock():
    #     call_command('initial_data')
