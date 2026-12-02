import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, davies_bouldin_score
import h5py
from matplotlib.patches import Ellipse
from matplotlib.widgets import Slider
import random

# Generate two sets of 5D blobs
data1, _ = make_blobs(n_samples=100000, n_features=5, centers=3, cluster_std=1.0, random_state=42)
data2, _ = make_blobs(n_samples=100000, n_features=5, centers=3, cluster_std=1.0, random_state=42)#cluster_std=3.2


# Use Real Data
sample = '2'

# Load the HDF5 file
with h5py.File('PII/Pal5.h5', 'r') as h5_file_in:
    # Extract the variables from the HDF5 file
    EQ = h5_file_in.get('equatorial')
    RA = np.array(EQ.get('RA'))
    DEC = np.array(EQ.get('DEC'))
    D = np.array(EQ.get('D'))
    PMRA_COSDEC = np.array(EQ.get('PMRA_COSDEC'))
    PMDEC = np.array(EQ.get('PMDEC'))
    RV = np.array(EQ.get('RV'))

    GAL = h5_file_in.get('galactic')
    LONG = np.array(GAL.get('LONG'))
    LAT = np.array(GAL.get('LAT'))
    PML_COSB = np.array(GAL.get('PML_COSB'))
    PMB = np.array(GAL.get('PMB'))

    GALCEN = h5_file_in.get('galactocentric')
    X = np.array(GALCEN.get('X'))
    Y = np.array(GALCEN.get('Y'))
    Z = np.array(GALCEN.get('Z'))
    VX = np.array(GALCEN.get('VX'))
    VY = np.array(GALCEN.get('VY'))
    VZ = np.array(GALCEN.get('VZ'))

    ENERGY = h5_file_in.get('energy')
    tesc = np.array(ENERGY.get('Tescape'))
    phiMW = np.array(ENERGY.get('phiMW'))
    phiGC = np.array(ENERGY.get('phiGC'))

# Real Data
data1 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA, DEC, D, PMRA_COSDEC, PMDEC)])
data2 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA, DEC, D, PMRA_COSDEC, PMDEC)])
data1 = np.array(random.sample(list(data1), 1000))
data2 = np.array(random.sample(list(data2), 1000))

# Add noise
'''
data_noise1 = np.array([
    np.random.uniform(-80, 20, 100000),
    np.random.uniform(-80, 20, 100000),
    np.random.uniform(-80, 20, 100000),
    np.random.uniform(-80, 20, 100000),
    np.random.uniform(-80, 20, 100000),
]).T
data1 += data_noise1
'''

# Create a directory to save the images and parameters
output_dir = "out_gmm_20_simdata_no_noise_0"
os.makedirs(output_dir, exist_ok=True)

# Check optimal number of components
n_components = np.arange(1, 2)
models = [GaussianMixture(n_components=n, covariance_type='full', random_state=0).fit(data1) for n in n_components]
bic_list = [m.bic(data1) for m in models]
aic_list = [m.aic(data1) for m in models]
id_min = np.argmin(np.array(bic_list))
print("Best indicator with " + str(id_min + 1) + " gaussians")
model = models[id_min]

labels_t = model.predict(data1)

# Predict clusters on the 5D data and perform label mapping
labels_v = model.predict(data2)

# Check if there are at least two unique labels to compute silhouette score
if len(np.unique(labels_v)) > 1:
    # Calculate silhouette score (a measure of cluster separation)
    silhouette = silhouette_score(data2, labels_v)
    davies_bouldin = davies_bouldin_score(data2, labels_v)
else:
    silhouette = None
    davies_bouldin = None

name = "GMM " + str(id_min + 1) + " clusters"

index = 0
for j in range(5):
    for k in range(j + 1, 5):
        print("Generating plot " + str(index))

        # Create subplots for visualizing clusters
        fig, axes = plt.subplots(2, 1, figsize=(15, 8))
        plt.subplots_adjust(hspace=0.5)

        # Scatter plot of the data points with labels
        axes[0].scatter(data1[:, j], data1[:, k], c=labels_t, cmap='viridis', s=10)
        axes[0].set_title(f"{name}\nTraining")

        title = f"{name}\nSilhouette: {silhouette:.2f}" if silhouette is not None else f"{name}\nSilhouette: N/A"
        title += f", \nDavies-Bouldin: {davies_bouldin:.2f}" if davies_bouldin is not None else f", \nDavies-Bouldin: N/A"
        axes[1].scatter(data2[:, j], data2[:, k], c=labels_v, cmap='viridis', s=10)
        axes[1].set_title(title)

        # Create a legend with labels for all Gaussian components present in this projection
        components_in_plot = set(labels_v)
        for i in components_in_plot:
            component_mask = (labels_v == i)
            legend_label = f'Component {i + 1} (Weight: {model.weights_[i]:.2f})'
            axes[1].scatter([], [], c='k', marker='o', label=legend_label)
        axes[1].legend(loc='best', fontsize=8)

        # Calculate and plot ellipses for each Gaussian component
        for i, (mean, cov, weight) in enumerate(zip(model.means_, model.covariances_, model.weights_)):
            # Compute ellipse parameters using the eigenvalues and eigenvectors
            eigenvalues, eigenvectors = np.linalg.eigh(cov[np.ix_([j,k],[j,k])])
            
            # Sort the eigenvalues and eigenvectors by decreasing order of eigenvalues
            idx = np.argsort(eigenvalues)[::-1]
            ord_eigenvalues = eigenvalues[idx]
            ord_eigenvectors = eigenvectors[:, idx]
            
            # Compute the angle of the ordered eigenvector corresponding to the largest eigenvalue
            angle = np.degrees(np.arctan2(*ord_eigenvectors[::-1, 0]))
            
            width, height = 2 * np.sqrt(5.991 * ord_eigenvalues)

            # Scale the ellipse by the weight
            scale_el = 10
            width *= weight*scale_el
            height *= weight*scale_el

            # Plot ellipse
            ellipse = Ellipse(xy=mean[[j,k]], width=width, height=height, angle=angle, color='black', alpha=0.2)
            axes[1].add_patch(ellipse)

        # Save the figure as an image
        projection_name = f"projection_{j + 1}_vs_{k + 1}"
        filename = f"{output_dir}/{projection_name}.png"
        plt.tight_layout()
        plt.xticks()  # Set x-axis ticks to match the n_components
        plt.yticks()  # Set y-axis ticks as needed
        plt.savefig(filename, bbox_inches='tight')
        plt.close()

        index += 1

# Write out parameters of the Gaussian components
with open(f"{output_dir}/gmm_parameters.txt", "w") as param_file:
    for i, (mean, cov, weight) in enumerate(zip(model.means_, model.covariances_, model.weights_)):
        param_file.write(f"Component {i + 1}:\n")
        param_file.write(f"Mean: {mean}\n")
        param_file.write(f"Covariance: {cov}\n")
        param_file.write(f"Weight: {weight}\n\n")
        
# Plot BIC and AIC
plt.figure()
plt.plot(n_components, bic_list, label='BIC')
plt.plot(n_components, aic_list, label='AIC')
plt.legend(loc='best')
plt.xlabel('Number of GMM Components (best BIC with ' + str(id_min + 1) + " gaussians)")  # Add x-axis label
plt.ylabel('BIC/AIC Value')  # Add y-axis label
plt.savefig(f"{output_dir}/bic-aic.png")
plt.close()
