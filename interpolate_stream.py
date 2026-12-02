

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
from keras.layers import Dense, Dropout, Input
from keras.models import Model
import open_data as OD 

random.seed(42) # Reproducibility

def build_autoencoder(input_dim, encoding_dim):
    # Input placeholder
    input_img = Input(shape=(input_dim,))
    
    # "encoded" is the encoded representation of the input
    encoded = input_img
    for dim in encoding_dim:
        encoded = Dense(dim, activation='elu')(encoded)
    
    # "decoded" is the lossy reconstruction of the input
    decoded = encoded
    for dim in reversed(encoding_dim[:-1]):
        decoded = Dense(dim, activation='elu')(decoded)
    decoded = Dense(input_dim, activation='sigmoid')(decoded)
    
    # This model maps an input to its reconstruction
    autoencoder = Model(input_img, decoded)
    
    # Separate encoder model
    encoder_model = Model(input_img, encoded)
    
    # Separate decoder model
    encoded_input = Input(shape=(encoding_dim[-1],))
    decoder_output = encoded_input
    for layer in autoencoder.layers[-len(encoding_dim):]:
        decoder_output = layer(decoder_output)
    decoder_model = Model(encoded_input, decoder_output)

    return autoencoder, encoder_model, decoder_model



encoding_dim =  [10, 10, 4, 3, 2, 1]


# Fake Data
def generate_spiral_6Ddata1(n_points = 1000, n_turns = 1.5):

    # Create an array for theta values (a spiral)
    theta = np.linspace(0, n_turns*np.pi, n_points)  

    # Create an array for r values
    r = np.linspace(0.1, 1, n_points)  # radii

    # Create 6D spiral
    spiral_6D = np.zeros((n_points, 6))
    for i in range(6):
        spiral_6D[:, i] = r * np.sin(theta + i*np.pi/3) if i % 2 == 0 else r * np.cos(theta + i*np.pi/3)
    spiral_6D += 0.1*np.random.rand(1000, 6)
    return spiral_6D


use_real_data = True

if use_real_data:
    # Real Data
    ts, xs, ys, zs, vxs, vys, vzs = OD.open_stream_orbit()
    id = 0
    points = [xs[id], ys[id], zs[id], vxs[id], vys[id], vzs[id]] # 6 points
    #points = [xs[id], ys[id], zs[id]] # 3 points

    
    data1 = np.array(points).T

    data1 = np.array(random.sample(list(data1), 1000))

    '''
    # Check if each column is sorted
    is_sorted = np.all(data1[:-1, :] <= data1[1:, :], axis=0)

    for i, sorted in enumerate(is_sorted):
        if sorted:
            print(f"Column {i} is sorted in ascending order.")
        else:
            print(f"Column {i} is not sorted in ascending order.")
    '''
else:
    data1 = generate_spiral_6Ddata1(1000)

variable_names = ('xs', 'ys', 'zs', 'vxs', 'vys', 'vzs')
num_var = data1.shape[1]

# Scale in [0, 1]
data1_ = data1.copy()
data1_ = (data1_ - np.min(data1_, axis=0)) / (np.max(data1_, axis=0) - np.min(data1_, axis=0))

autoencoder, encoder, decoder = build_autoencoder(data1_.shape[1], encoding_dim)
# Compile the autoencoder
alpha = 0.5
autoencoder.compile(optimizer='adam', loss='binary_crossentropy')

# Fit to train set
hist_auto = autoencoder.fit(data1_, data1_,
                epochs=25,
                batch_size=256,
                shuffle=True
                )

# Encode and decode our test set
encoded_data1 = encoder.predict(data1_)

decoded_output = decoder.predict(encoded_data1)

# Scale back to the original size
t_data1 = decoded_output * (np.max(data1, axis=0) - np.min(data1, axis=0)) + np.min(data1, axis=0)

# Plot decoded just to make a check
print("\n ***Generating Decoded for Visual Check*** \n")
index = 0
output_dir = "AE_results/n_" + str(encoding_dim) + "_units"
os.makedirs(output_dir, exist_ok=True)
name = "Original (top) and Reconstructed (Bottom) data"
for j in range(num_var):
    for k in range(j + 1, num_var):
        print("Generating plot " + str(index))

        # Create subplots for visualizing clusters
        fig, axes = plt.subplots(2, 1, figsize=(15, 8))
        plt.subplots_adjust(hspace=0.5)

        # Scatter plot of the data points with labels
        axes[0].scatter(data1[:, j], data1[:, k], marker = '*', s=10)
        axes[0].set_title(f"\nOriginal")

        axes[1].scatter(t_data1[:, j], t_data1[:, k], s=10)
        axes[1].set_title(f"\nReconstructed")
        # Set the limits of axes[1] to match axes[0]
        axes[1].set_xlim(axes[0].get_xlim())
        axes[1].set_ylim(axes[0].get_ylim())

        # Save the figure as an image
        projection_name = f"projection_{j + 1}_vs_{k + 1}"
        filename = f"{output_dir}/{projection_name}.png"
        plt.tight_layout()
        plt.xticks()  # Set x-axis ticks to match the n_components
        plt.yticks()  # Set y-axis ticks as needed
        plt.savefig(filename, bbox_inches='tight')
        # Show plots
        # plt.show()
        plt.close()

        index += 1

sorted_indices = np.argsort(np.squeeze(encoded_data1))
#sorted_indices = np.argsort(data1[:, 2]) # This kind of works with Salvatore's data, but it's coincidental

data1 = data1[sorted_indices]
t_data1 = t_data1[sorted_indices]



# Create a directory to save the images and parameters
output_dir = "out_visualize_segments_streams"
os.makedirs(output_dir, exist_ok=True)

# Interpolate with spline
tck, u = interpolate.splprep(data1.T, s=300)
#spline_points = interpolate.splev(tck[0], tck)
# Comment out the following two lines (and comment in this last one) to have a poly-line
u_fine = np.linspace(0, 1, 25) #<--- the last parameter sets the number of splines
spline_points = interpolate.splev(u_fine, tck)

# Save and read it back
'''
spline_points_np = np.array(spline_points)
np.save('spline_points.npy', spline_points_np)
loaded_spline_points = np.load('spline_points.npy', allow_pickle=True)
loaded_spline_points_list = [np.array(x) for x in loaded_spline_points]
'''
# Interpolate with decoded with spline 
tck, u = interpolate.splprep(t_data1.T, s=300)
#spline_points = interpolate.splev(tck[0], tck)
# Comment out the following two lines (and comment in this last one) to have a poly-line
u_fine = np.linspace(0, 1, 25) #<--- the last parameter sets the number of splines
spline_points_dec = interpolate.splev(u_fine, tck)


print("\n*** Generating Interpolation ***\n")
index = 0
name = "Interpolation\n"
for j in range(num_var):
    for k in range(j + 1, num_var):
        print("Generating plot " + str(index))

        # Create subplots for visualizing clusters
        fig, axes = plt.subplots(1, 1, figsize=(15, 8))
        plt.subplots_adjust(hspace=0.5)

        # Scatter plot of the data points with labels
        axes.scatter(data1[:, j], data1[:, k], marker = '*', s=20)
        #axes.scatter(spline_points[j], spline_points[k], marker = 'o', s=5)
        axes.plot(spline_points[j], spline_points[k], 'g', label = "Interpolation")
        axes.plot(spline_points_dec[j], spline_points_dec[k], 'r', label = "AE Interpolation")
        axes.set_title(name + str(variable_names[j]) + str(" vs ") + str(variable_names[k]))
        axes.legend()
        # Save the figure as an image
        projection_name = name + str(variable_names[j]) + str("-vs-") + str(variable_names[k])
        filename = f"{output_dir}/{projection_name}.png"
        plt.tight_layout()
        plt.xticks()  # Set x-axis ticks to match the n_components
        plt.yticks()  # Set y-axis ticks as needed
        plt.savefig(filename, bbox_inches='tight')
        plt.close()

        index += 1
