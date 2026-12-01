
from pos.config import POSConfig, settings


def test_config_default_values():
    config = POSConfig()

    assert config.STORE_ID == "S001"
    assert config.TILL_ID == "T01"
    assert config.OFFLINE_MAX_TXNS == 5000
    assert config.OFFLINE_MAX_HOURS == 4
    assert config.LINE_DISCOUNT_LIMIT_PCT == 10
    assert config.TOTAL_DISCOUNT_LIMIT_PCT == 15
    assert config.NO_RECEIPT_DAILY_LIMIT_INR == 2000


def test_config_data_types():
    assert isinstance(settings.STORE_ID, str)
    assert isinstance(settings.TILL_ID, str)
    assert isinstance(settings.OFFLINE_MAX_TXNS, int)
    assert isinstance(settings.OFFLINE_MAX_HOURS, int)
    assert isinstance(settings.LINE_DISCOUNT_LIMIT_PCT, int)
    assert isinstance(settings.TOTAL_DISCOUNT_LIMIT_PCT, int)
    assert isinstance(settings.NO_RECEIPT_DAILY_LIMIT_INR, int)
