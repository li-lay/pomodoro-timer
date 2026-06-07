import array
import math

import pygame
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Digits, Footer, Header, Input, ProgressBar, Static

pygame.mixer.init()


def play_beep(freq=880, duration=0.5):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    samples = array.array("h", [
        int(32767 * math.sin(2 * math.pi * freq * i / sample_rate))
        for i in range(n_samples)
    ])
    sound = pygame.mixer.Sound(buffer=samples)
    sound.play()


WORK_MINUTES = 25
BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 30
LAPS_BEFORE_LONG_BREAK = 4


class SetDurationScreen(Screen):
    TITLE = "Pomodoro Timer - Settings"
    CSS = """
    #box {
        width: 100%;
        height: 1fr;
        align: center middle;
        padding: 1 2;
    }
    #label {
        width: auto;
        margin-bottom: 1;
    }
    """
    BINDINGS = [("escape", "dismiss_change", "Back")]

    def __init__(self, title, current_value):
        super().__init__()
        self.screen_title = title
        self.current_value = current_value

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="box"):
            yield Static(f"{self.screen_title}\nCurrent: {self.current_value}", id="label")
            yield Input(placeholder="Enter new value", id="input")
        yield Footer()

    def on_mount(self) -> None:
        self.theme = "gruvbox"

    def action_dismiss_change(self) -> None:
        self.dismiss(None)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.value.isdigit() and int(event.value) > 0:
            self.dismiss(int(event.value))
        else:
            self.dismiss(None)


class Pomodoro(App):

    TITLE = "Pomodoro Timer"
    CSS = """
    Vertical {
        width: 100%;
        height: 100%;
        align: center middle;
    }
    Horizontal {
        width: auto;
        height: auto;
    }
    #counter {
        width: auto;
    }
    #session {
        width: auto;
        text-style: bold;
    }
    #timer {
        width: auto;
    }
    """
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("s", "toggle_time", "Start/Pause"),
        ("r", "reset", "Reset"),
        ("w", "set_work", "Work"),
        ("b", "set_break", "Break"),
        ("l", "set_long", "Long Break"),
    ]

    def __init__(self):
        super().__init__()
        self.work_minutes = WORK_MINUTES
        self.break_minutes = BREAK_MINUTES
        self.long_break_minutes = LONG_BREAK_MINUTES
        self.laps_before_long_break = LAPS_BEFORE_LONG_BREAK
        self.seconds_remaining = self.work_minutes * 60
        self.is_work = True
        self.timer_active = False
        self.lap_count = 0

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            yield Static("WORK TIMER", id="session")
            yield Static(self._format_lap(), id="counter")
            yield Digits(self._format_time(), id="timer")
            yield ProgressBar(total=self.work_minutes * 60, show_eta=False)
            with Horizontal():
                yield Button("Start", id="toggle", variant="success")
                yield Button("Reset", id="reset", variant="default")
        yield Footer()

    def on_mount(self) -> None:
        self.theme = "gruvbox"
        self.set_interval(1, self.tick)

    def tick(self) -> None:
        if not self.timer_active:
            return
        self.seconds_remaining -= 1
        self.query_one("#timer", Digits).update(self._format_time())
        self.query_one(ProgressBar).advance(1)

        if self.seconds_remaining <= 0:
            if self.is_work:
                self.lap_count += 1
                self.is_work = False
                if self.lap_count >= self.laps_before_long_break:
                    play_beep(440, 1.0)
                    self.seconds_remaining = self.long_break_minutes * 60
                    self.lap_count = 0
                else:
                    play_beep(660)
                    self.seconds_remaining = self.break_minutes * 60
            else:
                play_beep(880)
                self.is_work = True
                self.seconds_remaining = self.work_minutes * 60
            self._reset_progress()
            self._update_title()

    def action_toggle_time(self) -> None:
        self.timer_active = not self.timer_active
        btn = self.query_one("#toggle", Button)
        btn.label = "Pause" if self.timer_active else "Start"
        btn.variant = "error" if self.timer_active else "success"
        if self.timer_active:
            play_beep()

    def action_reset(self) -> None:
        self.timer_active = False
        self.is_work = True
        self.lap_count = 0
        self.seconds_remaining = self.work_minutes * 60
        btn = self.query_one("#toggle", Button)
        btn.label = "Start"
        btn.variant = "success"
        self._reset_progress()
        self.query_one("#timer", Digits).update(self._format_time())
        self._update_title()

    def action_set_work(self) -> None:
        def on_result(value):
            if value is not None:
                self.work_minutes = value
                self.action_reset()
        screen = SetDurationScreen("Set Work Minutes", self.work_minutes)
        self.push_screen(screen, on_result)

    def action_set_break(self) -> None:
        def on_result(value):
            if value is not None:
                self.break_minutes = value
                self.action_reset()
        screen = SetDurationScreen("Set Break Minutes", self.break_minutes)
        self.push_screen(screen, on_result)

    def action_set_long(self) -> None:
        def on_result(value):
            if value is not None:
                self.long_break_minutes = value
                self.action_reset()
        screen = SetDurationScreen("Set Long Break Minutes", self.long_break_minutes)
        self.push_screen(screen, on_result)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "toggle":
            self.action_toggle_time()
        elif event.button.id == "reset":
            self.action_reset()

    def _format_time(self) -> str:
        m, s = divmod(self.seconds_remaining, 60)
        return f"{m:02d}:{s:02d}"

    def _format_lap(self) -> str:
        return f"Lap {self.lap_count}/{self.laps_before_long_break}"

    def _reset_progress(self) -> None:
        bar = self.query_one(ProgressBar)
        if self.is_work:
            total = self.work_minutes * 60
        elif self.seconds_remaining == self.long_break_minutes * 60:
            total = self.long_break_minutes * 60
        else:
            total = self.break_minutes * 60
        bar.progress = 0
        bar.total = total

    def _update_title(self) -> None:
        self.query_one("#session", Static).update("WORK TIMER" if self.is_work else "BREAK TIMER")
        self.query_one("#counter", Static).update(self._format_lap())


if __name__ == "__main__":
    app = Pomodoro()
    app.run()
