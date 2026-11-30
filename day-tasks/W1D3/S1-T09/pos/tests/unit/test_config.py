from pos.config import POSConfig, settings


def test_tdd_section_19_defaults():
    cfg = POSConfig()
    assert cfg.STORE_ID == "S001"
    assert cfg.TILL_ID == "T01"
    assert cfg.OFFLINE_MAX_TXNS == 5000
    assert cfg.OFFLINE_MAX_HOURS == 4
    assert cfg.LINE_DISCOUNT_LIMIT_PCT == 10
    assert cfg.TOTAL_DISCOUNT_LIMIT_PCT == 15
    assert cfg.NO_RECEIPT_DAILY_LIMIT_INR == 2000


def test_config_data_types():
    assert isinstance(settings.STORE_ID, str)
    assert isinstance(settings.TILL_ID, str)
    assert isinstance(settings.OFFLINE_MAX_TXNS, int)
    assert isinstance(settings.OFFLINE_MAX_HOURS, int)
    assert isinstance(settings.LINE_DISCOUNT_LIMIT_PCT, int)
    assert isinstance(settings.TOTAL_DISCOUNT_LIMIT_PCT, int)
    assert isinstance(settings.NO_RECEIPT_DAILY_LIMIT_INR, int)
