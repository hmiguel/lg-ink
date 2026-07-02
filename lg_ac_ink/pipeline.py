import json
from datetime import date
from pathlib import Path

from lg_ac_ink.config import ACTIVE_LANGUAGE, DISPLAY_MODE
from lg_ac_ink.cost import build_monthly_cost_summary
from lg_ac_ink.i18n import Language
from lg_ac_ink.inky_display import push_to_display
from lg_ac_ink.palette import DisplayMode
from lg_ac_ink.renderer import render
from lg_ac_ink.serialization import summary_from_dict, summary_to_dict
from lg_ac_ink.thinq_client import ThinQClient

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SUMMARY_JSON_PATH = DATA_DIR / "latest_summary.json"
DEFAULT_SIZE = (800, 480)


def retrieve_data(client: ThinQClient, output_path: Path = SUMMARY_JSON_PATH) -> Path:
    today = date.today()
    summary = build_monthly_cost_summary(client, today.year, today.month)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary_to_dict(summary), indent=2))
    return output_path


def generate_image(
    input_path: Path = SUMMARY_JSON_PATH,
    size: tuple[int, int] = DEFAULT_SIZE,
    language: Language = ACTIVE_LANGUAGE,
    mode: DisplayMode = DISPLAY_MODE,
):
    summary = summary_from_dict(json.loads(input_path.read_text()))
    return render(summary, size, language=language, mode=mode)


def run(client: ThinQClient) -> None:
    retrieve_data(client)
    image = generate_image()
    push_to_display(image)
