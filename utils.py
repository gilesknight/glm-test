import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation

from tqdm import tqdm
from glmpy import plots, morphometry, simulation

warnings.filterwarnings(
    'ignore',
    message='Duplicate dimension names present',
    category=UserWarning,
)


def get_the_temps(met_pd: pd.DataFrame, n_vals: int):
    mean_temp = met_pd['AirTemp'].mean()
    the_temps = []
    for i in range(0, n_vals):
        the_temps.append(mean_temp)
    return the_temps

def profile_video(
    glm_sim: simulation.GLMSim,
    outputs: simulation.GLMOutputs,
    video_fname: str
):

    # Get hypsographic cruve
    bsn_len = glm_sim.get_param('glm', 'morphometry', 'bsn_len')
    bsn_wid = glm_sim.get_param('glm', 'morphometry', 'bsn_wid')
    heights = glm_sim.get_param('glm', 'morphometry', 'h')
    height = abs(max(heights) - min(heights))
    surface_area = bsn_len * bsn_wid
    imboden = morphometry.ImbodenLake(height, surface_area, 1, 10)
    morph_x, morph_y = imboden.get_xsection()

    nc = plots.NCPlotter(outputs.get_nc_path())

    # Create Figure and Axes
    plt.style.use('dark_background')
    fig, axs = plt.subplot_mosaic(
        [["profile", "profile", "xsection"],
         ["cbar",    "cbar",    "ice"]],
        width_ratios=[1, 1, 1],
        height_ratios=[1, 0.05],
        figsize=(16, 9),
    )

    # profile panel and a vline marking the current timestep
    profile = nc.plot_profile(axs['profile'], 'temp', 'bottom', {'vmin': 0, 'vmax': 30})
    fills = nc.plot_snowice_profile(axs['profile'], 'bottom')
    x_dates = nc.get_time()
    vline = axs['profile'].axvline(x_dates[0], color='white', lw=1)

    # cross-section panel
    nc.plot_morphometry_xsection(axs['xsection'], morph_x, morph_y)
    img = nc.plot_xsection(axs['xsection'], 'temp', 0, surface_area, {'vmin': 0, 'vmax': 30})
    ice = nc.plot_snowice_xsection(axs['xsection'], 0, surface_area)

    # match the profile's height range
    axs['xsection'].set_ylim(axs['profile'].get_ylim())
    axs['xsection'].get_yaxis().set_visible(False)

    # horizontal colorbar and snowice legend along the bottom row
    colbar = fig.colorbar(profile, cax=axs['cbar'], orientation='horizontal')
    colbar.set_label("Temperature (celsius)")
    axs['ice'].legend(handles=fills, loc='center', ncol=len(fills), frameon=False)
    axs['ice'].axis('off')

    # top = axs['profile'].get_position().y1  # top edge of the plots, in figure fractions
    # fig.suptitle('Falling Creek Reservoir', fontsize=16, y=top + 0.01, va='bottom')

    plt.tight_layout(rect=(0, 0.15, 1.0, 0.85))

    def update(frame):
        nonlocal img, ice
        img.remove()
        for fill in ice:
            fill.remove()
        img = nc.plot_xsection(
            axs['xsection'], 'temp', frame, surface_area, {'vmin': 0, 'vmax': 30}
        )
        ice = nc.plot_snowice_xsection(axs['xsection'], frame, surface_area)
        vline.set_xdata([x_dates[frame], x_dates[frame]])
        return [img, *ice, vline]

    frames = len(x_dates)
    ani = animation.FuncAnimation(fig=fig, func=update, frames=frames, interval=1)
    writer = animation.FFMpegWriter(fps=60, bitrate=1800)
    with tqdm(total=frames, desc='Rendering') as pbar:
        ani.save(video_fname, writer, progress_callback=lambda i, n: pbar.update(1))
