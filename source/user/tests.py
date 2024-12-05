from core import settings


# Create your tests here.


def test_1():
    if settings.DEBUG:
        assert True
    else:
        assert False


def test_2():
    assert False
