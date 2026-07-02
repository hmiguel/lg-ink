import os

from dotenv import load_dotenv

from lg_ac_ink.i18n import Language
from lg_ac_ink.palette import DisplayMode

load_dotenv()

ACTIVE_LANGUAGE = Language.PT
DISPLAY_MODE = DisplayMode.MONOCHROME

THINQ_BASE_URL = os.environ.get("THINQ_BASE_URL", "https://api-eic.lgthinq.com")
THINQ_PAT = os.environ.get("THINQ_PAT")
THINQ_COUNTRY_CODE = os.environ.get("THINQ_COUNTRY_CODE", "PT")
THINQ_CLIENT_ID = os.environ.get("THINQ_CLIENT_ID")
