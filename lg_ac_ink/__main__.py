from lg_ac_ink.client_factory import build_thinq_client
from lg_ac_ink.pipeline import run


def main() -> None:
    run(build_thinq_client())


if __name__ == "__main__":
    main()
