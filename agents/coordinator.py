import math

from agents.pathfinding import astar_path

CELL = 5.0


class Coordinator:
    def __init__(self, world):
        self.world = world
        self.counts = [max(1, math.ceil(d / CELL)) for d in world]
        nx, ny, nz = self.counts
        self.free = {(i, j, k) for i in range(nx) for j in range(ny) for k in range(nz)}
        self.total = len(self.free)
        self.visited = set()
        self.claimed = {}
        self.tries = {}
        self.found = []
        self.reports = []

    def cell(self, point):
        return tuple(min(int(v // CELL), n - 1) for v, n in zip(point, self.counts))

    def center(self, cell):
        return tuple(min((c + 0.5) * CELL, d) for c, d in zip(cell, self.world))

    def target(self, agent_id, pos):
        cell = self.claimed.get(agent_id)
        if cell is not None and cell not in self.visited and self.tries[agent_id] < 10:
            self.tries[agent_id] += 1
            return self.center(cell)
        if cell is not None and cell not in self.visited:
            self.free.discard(cell)
        options = self.free - self.visited - set(self.claimed.values())
        if not options:
            return pos
        cell = min(sorted(options), key=lambda c: math.dist(self.center(c), pos))
        self.claimed[agent_id] = cell
        self.tries[agent_id] = 0
        return self.center(cell)

    def choose(self, agent_id, obs, step_size=1.0):
        pos = tuple(obs.own_position)
        self.visited.add(self.cell(pos))
        goal = self.target(agent_id, pos)
        near_found = any(math.dist(pos, f) < 10 for f in self.found)
        if obs.sensor_readings and not near_found:
            best = max(obs.sensor_readings, key=lambda r: r.signal_strength)
            if best.signal_strength >= 0.8:
                self.found.append(pos)
                estimate = tuple(
                    min(max(p + 3 * d, 0), w)
                    for p, d, w in zip(pos, best.estimated_direction, self.world)
                )
                self.reports.append((agent_id, estimate))
                print(f"{agent_id}: strong signal near {pos}")
            goal = tuple(p + 10 * d for p, d in zip(pos, best.estimated_direction))
        moves = []
        for axis in range(3):
            for sign in (1, -1):
                p = list(pos)
                p[axis] += sign * step_size
                if not 0 <= p[axis] <= self.world[axis]:
                    continue
                blocked = any(
                    all(abs(p[i] - o["center"][i]) <= o["size"][i] / 2 for i in range(3))
                    for o in obs.nearby_obstacles
                )
                if not blocked:
                    moves.append(tuple(p))
        # A* plans a route around obstacles; its first point is the next waypoint.
        path = astar_path(pos, goal, self.world, obs.nearby_obstacles, step_size)
        if path:
            goal = path[0]

        def cost(p):
            step = [(a - b) / step_size for a, b in zip(p, pos)]
            danger = sum(
                t.signal_strength * max(0, sum(s * d for s, d in zip(step, t.estimated_direction)))
                for t in obs.threat_signals
            )
            return math.dist(p, goal) + 20 * danger

        return min(moves, key=cost) if moves else pos
    