from enum import Enum


class Language(Enum):
    EN = "en"
    PT = "pt"


_MONTH_NAMES: dict[Language, list[str]] = {
    Language.EN: [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ],
    Language.PT: [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
    ],
}

_STRINGS: dict[Language, dict[str, str]] = {
    Language.EN: {
        "title": "Air Conditioner",
        "total": "Monthly total",
        "last_month": "Last month",
        "updated": "Updated",
    },
    Language.PT: {
        "title": "Ar Condicionado",
        "total": "total do mês",
        "last_month": "Mês passado",
        "updated": "Atualizado",
    },
}


def month_name(language: Language, month: int) -> str:
    return _MONTH_NAMES[language][month - 1]


def translate(language: Language, key: str) -> str:
    return _STRINGS[language][key]
