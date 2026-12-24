import csv
import os
import time


class Metrics:
    def __init__(self):
        self.start = time.time()
        self.moves = 0
        self.lost = set()

    def save(self, map_name, steps, coord, path="results.csv"):
        row = {
            "map": map_name,
            "step_limit": steps,
            "strong_signal_spots": len(coord.found),
            "time_sec": round(time.time() - self.start, 2),
            "agents_lost": len(self.lost),
            "coverage_%": round(100 * len(coord.visited) / coord.total, 1),
            "moves": self.moves,
        }
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=row.keys())
            if new:
                writer.writeheader()
            writer.writerow(row)
        print("Metrics:", row)