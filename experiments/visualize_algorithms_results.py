import h5py
import matplotlib.pyplot as plt
import numpy as np

sample = '1'

# Load the HDF5 file
with h5py.File('PII/Pal5_err.h5', 'r') as h5_file_in:
    # Extract the variables from the HDF5 file
    EQ = h5_file_in[sample].get('equatorial')
    RA = np.array(EQ.get('RA'))
    DEC = np.array(EQ.get('DEC'))
    D = np .array(EQ.get('D'))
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


# Define pairs of variables to visualize
'''
variable_pairs = [
    (X, Y, 'X vs Y'),
    (X, Z, 'X vs Z'),
    (X, VX, 'X vs VX'),
    (X, VY, 'X vs VY'),
    (X, VZ, 'X vs VZ'),
    (Y, Z, 'Y vs Z'),
    (Y, VX, 'Y vs VX'),
    (Y, VY, 'Y vs VY'),
    (Y, VZ, 'Y vs VZ'),
    (Z, VX, 'Z vs VX')
]
'''


variable_pairs = [
    (RA, DEC, 'RA vs DEC'),
    (RA, D, 'RA vs D'),
    (RA, PMRA_COSDEC, 'RA vs PMRA_COSDEC'),
    (RA, PMDEC, 'RA vs PMDEC'),
    (DEC, D, 'DEC vs D'),
    (DEC, PMRA_COSDEC, 'DEC vs PMRA_COSDEC'),
    (DEC, PMDEC, 'DEC vs PMDEC'),
    (D, PMRA_COSDEC, 'D vs PMRA_COSDEC'),
    (D, PMDEC, 'D vs PMDEC'),
    (PMRA_COSDEC, PMDEC, 'PMRA_COSDEC vs PMDEC')
]

# Create subplots for visualizing variable pairs
fig, axes = plt.subplots(2, 5, figsize=(15, 6))
plt.subplots_adjust(wspace=0.3, hspace=0.4)

for i, (x_var, y_var, title) in enumerate(variable_pairs):
    ax = axes[i // 5, i % 5]
    ax.scatter(x_var, y_var, s=10)
    ax.set_xlabel(title.split(' vs ')[0])
    ax.set_ylabel(title.split(' vs ')[1])
    ax.set_title(title)

# Show plots
plt.tight_layout()
plt.show()

