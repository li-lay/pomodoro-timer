# Pomodoro Timer TUI

A terminal-based Pomodoro timer built with [Textual](https://textual.textualize.io/).

## Features

- 25-min work / 5-min break / 30-min long break cycles
- Audio beep notifications (via pygame)
- Progress bar and lap counter
- Customizable durations at runtime

## Install

Requires Python 3.12+

```bash
uv sync
```

## Run

```bash
uv run pomodoro.py
```

## Keybindings

| Key | Action          |
|-----|-----------------|
| `s` | Start/Pause     |
| `r` | Reset           |
| `w` | Set work mins   |
| `b` | Set break mins  |
| `l` | Set long break  |
| `q` | Quit            |
