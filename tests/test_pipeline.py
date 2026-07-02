from pathlib import Path

from lg_ac_ink.pipeline import generate_image, retrieve_data
from lg_ac_ink.thinq_client import MockThinQClient


def test_retrieve_data_writes_json_file(tmp_path: Path):
    client = MockThinQClient()
    output_path = tmp_path / "summary.json"

    result_path = retrieve_data(client, output_path=output_path)

    assert result_path == output_path
    assert output_path.exists()
    assert "previous_month_total_cost" in output_path.read_text()


def test_generate_image_reads_json_and_renders(tmp_path: Path):
    client = MockThinQClient()
    json_path = tmp_path / "summary.json"
    retrieve_data(client, output_path=json_path)

    image = generate_image(input_path=json_path, size=(800, 480))

    assert image.size == (800, 480)
