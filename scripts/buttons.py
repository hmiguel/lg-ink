"""Long-running listener for the Inky Impression's 4 side buttons.

Run under systemd (see scripts/lg-ink-buttons.service) so it starts on
boot and restarts automatically if it crashes.
"""
import subprocess

from gpiozero import Button

from lg_ac_ink.client_factory import build_thinq_client
from lg_ac_ink.pipeline import run

# BCM pin numbers for the Inky Impression's A/B/C/D buttons.
BUTTON_A = 5
BUTTON_B = 6
BUTTON_C = 16
BUTTON_D = 24


def refresh(button: Button) -> None:
    print("Button A pressed: refreshing display")
    try:
        run(build_thinq_client())
    except Exception as exc:
        print(f"Refresh failed: {exc}")


def shutdown(button: Button) -> None:
    print("Button B pressed: shutting down")
    subprocess.run(["sudo", "shutdown", "-h", "now"], check=False)


def button_c(button: Button) -> None:
    print("Button C pressed (unassigned)")


def button_d(button: Button) -> None:
    print("Button D pressed (unassigned)")


def main() -> None:
    a = Button(BUTTON_A, pull_up=True, bounce_time=0.1)
    b = Button(BUTTON_B, pull_up=True, bounce_time=0.1)
    c = Button(BUTTON_C, pull_up=True, bounce_time=0.1)
    d = Button(BUTTON_D, pull_up=True, bounce_time=0.1)

    a.when_pressed = refresh
    b.when_pressed = shutdown
    c.when_pressed = button_c
    d.when_pressed = button_d

    print("Listening for button presses (A=refresh, B=shutdown, C/D=unassigned)")
    from signal import pause

    pause()


if __name__ == "__main__":
    main()
