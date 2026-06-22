"""Generate the README dashboard preview from reproducible scheduler results."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from carbon_aware_scheduler.config import PROJECT_ROOT, settings  # noqa: E402
from carbon_aware_scheduler.data.load_data import load_carbon_intensity, load_jobs  # noqa: E402
from carbon_aware_scheduler.simulation.simulate_workloads import run_simulation  # noqa: E402


def main() -> None:
    jobs = load_jobs(settings.raw_data_dir / "synthetic_jobs.csv")
    forecast = load_carbon_intensity(
        settings.raw_data_dir / "synthetic_carbon_intensity.csv", settings.region
    )
    _, comparison = run_simulation(jobs, forecast, settings.compute_capacity)
    aware = comparison.loc[comparison["scheduler"] == "carbon_aware"].iloc[0]
    baseline = comparison.loc[comparison["scheduler"] == "baseline"].iloc[0]

    plt.style.use("dark_background")
    figure = plt.figure(figsize=(14, 8), facecolor="#07110e")
    grid = figure.add_gridspec(3, 4, height_ratios=[0.7, 1.8, 1.5], hspace=0.55, wspace=0.4)
    figure.suptitle(
        "Carbon-Aware ML Scheduler",
        x=0.06,
        y=0.97,
        ha="left",
        fontsize=25,
        fontweight="bold",
        color="#effaf6",
    )

    cards = [
        ("CARBON REDUCTION", f"{aware['carbon_reduction_vs_baseline_percent']:.2f}%"),
        ("CARBON-AWARE EMISSIONS", f"{aware['total_estimated_emissions_kgco2e']:.1f} kg"),
        ("BASELINE EMISSIONS", f"{baseline['total_estimated_emissions_kgco2e']:.1f} kg"),
        ("AVERAGE DELAY", f"{aware['average_delay_hours']:.1f} h"),
    ]
    for index, (label, value) in enumerate(cards):
        axis = figure.add_subplot(grid[0, index])
        axis.set_facecolor("#10201c")
        axis.set_xticks([])
        axis.set_yticks([])
        for spine in axis.spines.values():
            spine.set_color("#203c34")
        axis.text(0.06, 0.68, label, transform=axis.transAxes, color="#9eb8ae", fontsize=9)
        axis.text(
            0.06,
            0.2,
            value,
            transform=axis.transAxes,
            color="#45d69e",
            fontsize=21,
            fontweight="bold",
        )

    carbon_axis = figure.add_subplot(grid[1, :])
    carbon_axis.set_facecolor("#10201c")
    carbon_axis.plot(
        forecast["timestamp"],
        forecast["carbon_intensity_gco2_per_kwh"],
        color="#45d69e",
        linewidth=2,
    )
    carbon_axis.fill_between(
        forecast["timestamp"],
        forecast["carbon_intensity_gco2_per_kwh"],
        color="#45d69e",
        alpha=0.08,
    )
    carbon_axis.set_title("Grid carbon intensity: seven-day forecast", loc="left", pad=12)
    carbon_axis.set_ylabel("gCO2 / kWh", color="#9eb8ae")
    carbon_axis.tick_params(colors="#9eb8ae", labelsize=8)
    carbon_axis.grid(alpha=0.1)

    emissions_axis = figure.add_subplot(grid[2, :2])
    emissions_axis.set_facecolor("#10201c")
    emissions_axis.barh(
        comparison["scheduler"].str.replace("_", " ").str.title(),
        comparison["total_estimated_emissions_kgco2e"],
        color=["#80978f", "#f1b75a", "#45d69e"],
    )
    emissions_axis.set_title("Estimated emissions by strategy", loc="left", pad=12)
    emissions_axis.set_xlabel("kgCO2e", color="#9eb8ae")
    emissions_axis.tick_params(colors="#9eb8ae")

    insight_axis = figure.add_subplot(grid[2, 2:])
    insight_axis.set_facecolor("#10201c")
    insight_axis.set_xticks([])
    insight_axis.set_yticks([])
    insight_axis.set_title("What the result means", loc="left", pad=12)
    insight_axis.text(
        0.05,
        0.68,
        "Flexible jobs move into cleaner electricity windows.\n"
        f"Emissions fall by {aware['carbon_reduction_vs_baseline_percent']:.2f}%, while "
        f"average delay rises to {aware['average_delay_hours']:.2f} hours.\n\n"
        "The live dashboard lets you replay every decision.",
        transform=insight_axis.transAxes,
        color="#d3e6df",
        fontsize=12,
        linespacing=1.5,
        va="top",
    )

    output = PROJECT_ROOT / "docs" / "dashboard.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=150, bbox_inches="tight", facecolor=figure.get_facecolor())
    plt.close(figure)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
