# Final Exam Studying Timer

A desktop app with one stopwatch per class, built for studying for finals. It shows how long you've studied today, the time spent on each class, and what percentage of your time each class got.

## Themes
Pick a theme from the **Theme ▾** button at the top right:
- **Modern**: plain and minimal
- **Frutiger Aero**: 2000s glossy glass, sky and bubbles
- **Christmas**: snowy night with a tree, snowman, gingerbread house, cookies, candy canes, and Santa
- **Night Drive**: 80s synthwave with a neon grid, striped sun, city skyline, and palm trees
- **Surrealist**: a dreamlike desert with melting clocks and long-legged elephants
- **UT Austin**: burnt orange, with the Tower at dusk, bats, and bluebonnets

## Features
- One stopwatch per class. Starting one class pauses the others.
- Today's total, plus the time and percentage for each class.
- A breakdown donut chart for a single day, the last 7 days, or all time.
- A "Last 7 days" bar chart. Click a bar, or use the ◀ ▶ arrows, to see any earlier day.
- A study day rolls over at 4 AM, so late-night sessions count toward the day you started them.
- **New semester** archives your classes and starts the app empty. You can restore an archived semester later.
- Keyboard shortcuts: `1`–`9` start or pause a class, `Space` pauses or resumes, `Ctrl+N` adds a class.

## Run it
```
pip install -r requirements.txt
python study_timer.py
```

## Build a Windows .exe
```
pip install pyinstaller
pyinstaller --onefile --windowed --name "Study Timer" --icon icon.ico study_timer.py
```
Put the .exe next to `study_data.json`. Your data is saved in the same folder as the app.
