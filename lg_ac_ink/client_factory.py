from lg_ac_ink import config
from lg_ac_ink.thinq_client import MockThinQClient, ThinQClient


def build_thinq_client() -> ThinQClient:
    if config.THINQ_PAT:
        from lg_ac_ink.real_thinq_client import RealThinQClient

        return RealThinQClient(
            base_url=config.THINQ_BASE_URL,
            pat_token=config.THINQ_PAT,
            country_code=config.THINQ_COUNTRY_CODE,
            client_id=config.THINQ_CLIENT_ID,
        )
    return MockThinQClient()
