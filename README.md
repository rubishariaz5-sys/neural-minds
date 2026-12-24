# The Unknown World: Multi-Agent Exploration

**Team Neural Minds.** Three autonomous agents explore an unknown 3D environment.

## Goal

[What the agents must find, what counts as a discovery, what the threats are, how an agent is lost, and which competition or course this is for.]

## How it works

1. A coordinator assigns each agent a different unvisited cell.
2. Agents move toward strong sensor signals.
3. A* plans a route around the obstacles each agent can sense.
4. Move selection penalizes steps toward threat signals.
5. In official mode, the program sends discovery estimates with `report_discovery()`.

## Setup

Requires Python [version].

```bash
pip install -r requirements.txt
```

## Run

Practice mode with the 3D view:

```bash
python main.py --steps 300
```

Practice mode without the browser:

```bash
python main.py --no-browser --steps 300
```

### Official mode

Create a local `config.yaml` first:

```yaml
base_url: "https://example.com"
team_id: "your-team-id"
api_key: "your-api-key"
```

Add `config.yaml` to `.gitignore` and never commit it.

> **Note:** the command below starts a five-run campaign. Check your setup in practice mode first.

```bash
python main.py --mode oracle --steps 300
```

## Files

| File | Purpose |
|---|---|
| `main.py` | Runs the episodes |
| `agents/coordinator.py` | Coordination, movement and signal following |
| `agents/pathfinding.py` | A* pathfinding |
| `metrics.py` | Saves results to `results.csv` |
| `agents/explorer.py`, `agents/sensors.py` | Earlier movement and sensor code, not used by `main.py` |

## Practice result (300 steps)

| Agents lost | Coverage | Strong signal spots | Moves |
|---|---|---|---|
| 0 | 19.8% | 2 | 900 |

A strong signal spot is not a confirmed discovery. Practice mode does not count discoveries.

## Limitations

- A* only knows about obstacles the agent has sensed.
- There is no separate logic for moving objects.
- Weak signals are not reported.

## Team

| Member | Responsibility |
|---|---|
| Member 1 : Naila Mudassar| Setup, environment and API integration |
| Member 2: Yusra Shahzad  | Agents and movement |
| Member 3 : Laiba Irfan | Sensors, obstacle avoidance and discovery |
| Member 4: Rubisha Riaz| Coordination, metrics and results |

## AI assistance

Claude (Anthropic).
