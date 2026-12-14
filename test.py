from glmpy import simulation, plots, morphometry
import utils
import matplotlib.pyplot as plt
import json
import pandas as pd

GLM_PATH = 'tools/bin/glm'

with open('locations.json', 'r') as file:
    locations = json.load(file)

with open('base-nml.json', 'r') as file:
    glm_nml = json.load(file)

for loc_name, loc_vals in locations.items():
    bcs = pd.read_csv(f'met-files/{loc_name}.csv')

    sim = simulation.GLMSim(
        sim_name=loc_name,
        glm_nml=glm_nml,
        bcs={loc_name: bcs},
        sim_dir_path='sims'

    )

    num_depths = sim.get_param('glm', 'init_profiles', 'num_depths')
    the_temps = utils.get_the_temps(bcs, num_depths)

    sim.set_param(
        'glm', 'morphometry', 'latitude', locations[loc_name]['lat']
    )
    sim.set_param(
        'glm', 'morphometry', 'longitude', locations[loc_name]['lon']
    )
    sim.set_param(
        'glm', 'meteorology', 'meteo_fl', f'bcs/{loc_name}.csv'
    )
    sim.set_param(
        'glm', 'init_profiles', 'the_temps', the_temps
    )

    outputs = sim.run(glm_path=GLM_PATH)

    utils.profile_video(sim, outputs, f'{sim.get_sim_dir()}/{loc_name}.mp4')
