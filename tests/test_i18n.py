from lg_ac_ink.i18n import Language, month_name, translate


def test_month_name_translates_by_language():
    assert month_name(Language.EN, 7) == "July"
    assert month_name(Language.PT, 7) == "Julho"


def test_translate_returns_localized_strings():
    assert translate(Language.EN, "title") == "Air Conditioner"
    assert translate(Language.PT, "title") == "Ar Condicionado"
