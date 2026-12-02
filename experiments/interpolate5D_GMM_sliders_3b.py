import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, davies_bouldin_score
import h5py
from matplotlib.patches import Ellipse
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
from tkinter import simpledialog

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

# Real Data
data1 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA, DEC, D, PMRA_COSDEC, PMDEC)])
data1 = np.array(random.sample(list(data1), 1000))
#data1, _ = make_blobs(n_samples=100, n_features=5, centers=1, cluster_std=1.0, random_state=42)#cluster_std=3.2

# Check optimal number of components
n_components = np.arange(1, 25)
models = [GaussianMixture(n_components=n, covariance_type='full', random_state=0).fit(data1) for n in n_components]
bic_list = [m.bic(data1) for m in models]
id_min = 2# np.argmin(np.array(bic_list)) tmp pao
print("Best indicator with " + str(id_min + 1) + " gaussians")
model = models[id_min]

labels_t = model.predict(data1)


# Check if there are at least two unique labels to compute silhouette score
if len(np.unique(labels_t)) > 1:
    # Calculate silhouette score (a measure of cluster separation)
    silhouette = silhouette_score(data1, labels_t)
    davies_bouldin = davies_bouldin_score(data1, labels_t)
else:
    silhouette = None
    davies_bouldin = None

silhouette_scores = []
davies_bouldin_scores = []
name = "GMM " + str(id_min + 1) + " clusters"

# Create a Tkinter window
root = tk.Tk()
root.title("GMM Cluster Visualization")

# Create a frame for the sliders
frame = ttk.Frame(root)
frame.pack(side=tk.LEFT, padx=20, pady=20)

# Get the variable names
variable_names = ["RA", "DEC", "D", "PMRA_COSDEC", "PMDEC"]

# Add labels and sliders for j and k
label_j = ttk.Label(frame, text=f"X-axis ({variable_names[0]}):")
label_j.pack(padx=10, pady=5)
j_var = tk.IntVar()
j_var.set(0)  # Set an initial value
j_slider = ttk.Scale(frame, from_=0, to=4, variable=j_var, orient=tk.HORIZONTAL)
j_slider.pack(padx=10, pady=5)

label_k = ttk.Label(frame, text=f"Y-axis ({variable_names[1]}):")
label_k.pack(padx=10, pady=5)
k_var = tk.IntVar()
k_var.set(1)  # Set an initial value
k_slider = ttk.Scale(frame, from_=0, to=4, variable=k_var, orient=tk.HORIZONTAL)
k_slider.pack(padx=10, pady=5)

# Create a variable to store the ellipse scale slider value
scale_var = tk.DoubleVar()
scale_var.set(10)  # Set an initial value
scale_slider = ttk.Scale(frame, from_=1, to=50, variable=scale_var, orient=tk.HORIZONTAL)
scale_slider.pack(padx=10, pady=5)

# Add a label for the ellipse scale
label_scale = ttk.Label(frame, text=f"Ellipse Scale: ({scale_var.get()}):")  
label_scale.pack(padx=10, pady=5)

# Create a button to update the plot
update_button = ttk.Button(frame, text="Update Plot")
update_button.pack(padx=10, pady=5)

# Create a button to save the generated image
save_button = ttk.Button(frame, text="Save Image")
save_button.pack(padx=10, pady=5)

# Create a Matplotlib figure for the plot
fig, axes = plt.subplots(1, 1, figsize=(15, 8))
axes.set_aspect('equal')


# Define a function to update the plot based on the sliders

def update_plot():
    j = j_var.get()
    k = k_var.get()
    scale_el = scale_var.get()
    axes.clear()

    # Update the slider labels with variable names
    label_j.config(text=f"X-axis ({variable_names[j]}):")
    label_k.config(text=f"Y-axis ({variable_names[k]}):")
    label_scale.config(text=f"Ellipse Scale: ({scale_var.get():.2f}):")


    # Scatter plot of the data points with labels
    title = f"{name}\nSilhouette: {silhouette:.2f}" if silhouette is not None else f"{name}\nSilhouette: N/A"
    title += f", \nDavies-Bouldin: {davies_bouldin:.2f}" if davies_bouldin is not None else f", \nDavies-Bouldin: N/A"
    axes.scatter(data1[:, j], data1[:, k], c=labels_t, cmap='viridis', s=10)
    axes.set_title(title)

    # Create a legend with labels for all Gaussian components present in this projection
    components_in_plot = set(labels_t)
    for i in components_in_plot:
        legend_label = f'Component {i + 1} (Weight: {model.weights_[i]:.2f})'
        axes.scatter([], [], c='k', marker='o', label=legend_label)
    # Calculate and plot ellipses for each Gaussian component
    for i, (mean, cov, weight) in enumerate(zip(model.means_, model.covariances_, model.weights_)):
        # Compute ellipse parameters using the eigenvalues and eigenvectors
        eigenvalues_, eigenvectors_ = np.linalg.eigh(cov[np.ix_([j, k], [j, k])])
        eigenvs, eigenvecs = np.linalg.eigh(cov)
        eigenvalues, eigenvectors = eigenvs[np.ix_([j, k])], eigenvecs[np.ix_([j, k])]
        eigenvalues_ = eigenvs[j], eigenvs[k]
        eigenvectors_ = eigenvecs[j], eigenvecs[k]

        # Sort the eigenvalues and eigenvectors by decreasing order of eigenvalues
        idx = np.argsort(eigenvalues)[::-1]
        ord_eigenvalues = eigenvalues[idx]
        ord_eigenvectors = eigenvectors[:, idx]

        # Compute the angle of the ordered eigenvector corresponding to the largest eigenvalue
        angle = np.degrees(np.arctan2(*ord_eigenvectors[::-1, 0]))

        width, height = 2 * np.sqrt(2 * ord_eigenvalues)
        #height, width  = 2 * np.sqrt(2 * ord_eigenvalues)

        # Scale the ellipse by the weight
        width *= weight * scale_el*100
        height *= weight * scale_el*100

        # Plot ellipse
        ellipse = Ellipse(xy=mean[[j, k]], width=width, height=height, angle=angle, color='black', alpha=0.2)
        axes.add_patch(ellipse)

    canvas.draw()

# Configure the save_button to save the image

def save_image():
    default_filename = "projection_" + str(variable_names[j_var.get()]) + "_"  + str(variable_names[k_var.get()])  
    filename = simpledialog.askstring("Input", "Enter the filename to save the image:", initialvalue=default_filename)
    output_dir = "gmm5_interpolation_results"
    os.makedirs(output_dir, exist_ok=True)
    if filename is not None:
        filename += ".png"  # Add .png extension
        fig.savefig(output_dir + '/' + filename, bbox_inches='tight')
        print(f"Image saved as {filename}")

# Configure the update_button to update the plot
update_button.config(command=update_plot)
save_button.config(command=save_image)

# Create a Matplotlib canvas for embedding the plot in the Tkinter window
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=1)

# Initial plot
update_plot()

root.mainloop()
