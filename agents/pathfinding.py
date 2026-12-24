
import heapq


def astar_path(start, goal, world_dimensions, obstacles, step_size=2.5):
    """Find a shortest 3D grid path while avoiding obstacles."""

    def to_grid(point):
        return tuple(round(value / step_size) for value in point)

    def to_position(node):
        return tuple(value * step_size for value in node)

    def is_blocked(node):
        x, y, z = to_position(node)
        dx, dy, dz = world_dimensions

        if not (0 <= x <= dx and 0 <= y <= dy and 0 <= z <= dz):
            return True

        for obstacle in obstacles:
            center = obstacle["center"]
            size = obstacle["size"]

            if all(
                abs(point - middle) <= length / 2
                for point, middle, length in zip(
                    (x, y, z), center, size
                )
            ):
                return True

        return False

    start_node = to_grid(start)
    goal_node = to_grid(goal)

    if is_blocked(goal_node):
        return []

    open_list = [(0, start_node)]
    came_from = {}
    cost = {start_node: 0}

    def heuristic(node):
        return sum(
            abs(a - b)
            for a, b in zip(node, goal_node)
        ) * step_size

    while open_list:
        _, current = heapq.heappop(open_list)

        if current == goal_node:
            path = []

            while current != start_node:
                path.append(to_position(current))
                current = came_from[current]

            path.reverse()
            return path

        x, y, z = current

        neighbors = [
            (x + 1, y, z), (x - 1, y, z),
            (x, y + 1, z), (x, y - 1, z),
            (x, y, z + 1), (x, y, z - 1)
        ]

        for neighbor in neighbors:
            if is_blocked(neighbor):
                continue

            new_cost = cost[current] + step_size

            if new_cost < cost.get(neighbor, float("inf")):
                cost[neighbor] = new_cost
                came_from[neighbor] = current

                priority = new_cost + heuristic(neighbor)
                heapq.heappush(open_list, (priority, neighbor))

    return []
