

"""
This Python file contains code to calculate a data interpolator.

Author: Paolo Fazzini
Date: 2023-10-24
Doc: on splines, https://docs.scipy.org/doc/scipy/tutorial/interpolate/smoothing_splines.html
This code is released under the MIT license.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import h5py
import random
from scipy import interpolate

# Use Real Data
sample = '2'

# Load the HDF5 file
with h5py.File('PII/Pal5_err.h5', 'r') as h5_file_in:
    # Extract the variables from the HDF5 file
    EQ = h5_file_in[sample].get('equatorial')
    variable_names = list(EQ.keys())  # Get variable names
    RA = np.array(EQ.get('RA'))
    DEC = np.array(EQ.get('DEC'))
    D = np.array(EQ.get('D'))
    PMRA_COSDEC = np.array(EQ.get('PMRA_COSDEC'))
    PMDEC = np.array(EQ.get('PMDEC'))
    RV = np.array(EQ.get('RV'))

    GAL = h5_file_in[sample].get('galactic')
    LONG = np.array(GAL.get('LONG'))
    LAT = np.array(GAL.get('LAT'))
    PML_COSB = np.array(GAL.get('PML_COSB'))
    PMB = np.array(GAL.get('PMB'))

    GALCEN = h5_file_in[sample].get('galactocentric')
    X = np.array(GALCEN.get('X'))
    Y = np.array(GALCEN.get('Y'))
    Z = np.array(GALCEN.get('Z'))
    VX = np.array(GALCEN.get('VX'))
    VY = np.array(GALCEN.get('VY'))
    VZ = np.array(GALCEN.get('VZ'))

    ENERGY = h5_file_in[sample].get('energy')
    tesc = np.array(ENERGY.get('Tescape'))
    phiMW = np.array(ENERGY.get('phiMW'))
    phiGC = np.array(ENERGY.get('phiGC'))

random.seed(42)

data1 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA, DEC, D, PMRA_COSDEC, PMDEC)])
data1 = np.array(random.sample(list(data1), 1000))

# Sort with respect of the first dimension
sorted_indices = np.argsort(data1[:, 4])
data1 = data1[sorted_indices]

# Create a directory to save the images and parameters
output_dir = "out_visualize_segments"
os.makedirs(output_dir, exist_ok=True)

tck, u = interpolate.splprep(data1.T, s=300)
spline_points = interpolate.splev(tck[0], tck)
# Comment out the following two line to have a poly-line
u_fine = np.linspace(0, 1, 200)
spline_points = interpolate.splev(u_fine, tck)
index = 0
name = "Graph\n"
for j in range(5):
    for k in range(j + 1, 5):
        print("Generating plot " + str(index))

        # Create subplots for visualizing clusters
        fig, axes = plt.subplots(1, 1, figsize=(15, 8))
        plt.subplots_adjust(hspace=0.5)

        # Scatter plot of the data points with labels
        axes.scatter(data1[:, j], data1[:, k], marker = '*', s=20)
        #axes.scatter(spline_points[j], spline_points[k], marker = 'o', s=5)
        axes.plot(spline_points[j], spline_points[k], 'g')
        axes.set_title(name + str(variable_names[j]) + str(" vs ") + str(variable_names[k]))

        # Save the figure as an image
        projection_name = name + str(variable_names[j]) + str("-vs-") + str(variable_names[k])
        filename = f"{output_dir}/{projection_name}.png"
        plt.tight_layout()
        plt.xticks()  # Set x-axis ticks to match the n_components
        plt.yticks()  # Set y-axis ticks as needed
        plt.savefig(filename, bbox_inches='tight')
        plt.close()

        index += 1
