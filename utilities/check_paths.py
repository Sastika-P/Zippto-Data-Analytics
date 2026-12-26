from pathlib import Path

for file in Path("data/cleaned").glob("*.csv"):
    print(file.resolve())

