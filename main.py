import argparse
import time

from abdullah_unknown_world import Action, DemoOracle, OracleClient, OracleError
from abdullah_unknown_world.config import load_config
from agents.coordinator import Coordinator
from metrics import Metrics


def run_episode(oracle, episode, steps, step_size, pause=0.0):
    metrics = Metrics()
    agents = oracle.register_agents(3)
    agent_ids = [agent.agent_id for agent in agents]
    observations = {
        observation.agent_id: observation
        for observation in oracle.step(observe_agent_ids=agent_ids).observations
    }
    coord = Coordinator(observations[agent_ids[0]].world_dimensions)

    for _ in range(steps):
        actions = []
        for agent in agents:
            observation = observations.get(agent.agent_id)
            if observation is None:
                continue
            if observation.agent_destroyed:
                metrics.lost.add(agent.agent_id)
                coord.claimed.pop(agent.agent_id, None)
                continue
            actions.append(
                Action(
                    agent.agent_id,
                    coord.choose(agent.agent_id, observation, step_size),
                    observation.timestamp + 1,
                )
            )
        if not actions:
            break

        result = oracle.step(
            actions,
            observe_agent_ids=[action.agent_id for action in actions],
        )
        metrics.moves += len(actions)
        observations.update(
            (observation.agent_id, observation)
            for observation in result.observations
        )
        tick = result.observations[0].timestamp
        lost = sum(item.agent_destroyed for item in observations.values())
        print(f"Step {tick:03d} | agents lost {lost} | strong signal spots {len(coord.found)}")
        if pause:
            time.sleep(pause)

    metrics.lost.update(
        agent_id for agent_id, item in observations.items() if item.agent_destroyed
    )
    metrics.save(episode["episode_id"], steps, coord)


def run_demo(steps, no_browser):
    with DemoOracle(max_steps=steps) as oracle:
        episode = oracle.reset()
        viewer_url = oracle.start_viewer(open_browser=not no_browser)
        print("LOCAL PRACTICE MODE: no Oracle server or credentials used.")
        print(f"Interactive 3D view: {viewer_url}")
        run_episode(oracle, episode, steps, 2.5, 0 if no_browser else 0.45)
        print("Practice summary:", oracle.finish())
        if not no_browser:
            print("Close the 3D browser tab to end this demo.")
            oracle.wait_for_viewer_close()


def run_oracle(steps):
    config = load_config("config.yaml")
    if any(
        not value or value.startswith("replace-with")
        for value in (config.base_url, config.team_id, config.api_key)
    ):
        raise ValueError(
            "Fill in config.yaml with the Oracle URL, team ID, and API key from your instructor."
        )

    with OracleClient(config.base_url, config.team_id, config.api_key, config.timeout) as oracle:
        while True:
            episode = oracle.reset()
            print(
                f"OFFICIAL RUN {episode['stage_number']}/{episode['stage_count']} "
                f"| {episode['difficulty']} | {episode['episode_id']}"
            )
            run_episode(oracle, episode, steps, 1.0)
            summary = oracle.finish()
            print("Run summary:", summary)
            if summary["campaign_complete"]:
                break


def main():
    parser = argparse.ArgumentParser(description="Unknown World student team runner")
    parser.add_argument("--mode", choices=("demo", "oracle"), default="demo")
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive.")
    try:
        if args.mode == "demo":
            run_demo(args.steps, args.no_browser)
        else:
            run_oracle(args.steps)
    except (OSError, ValueError, OracleError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()