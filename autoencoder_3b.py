"""
This Python file contains code to calculate an autoencoder of 5D data.

Author: Paolo Fazzini
Date: 2023-10-24

This code is released under the MIT license.
"""

#----------------------------------Import modules------------------------------
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from keras.models import Sequential, Model
from keras.layers import Activation, Dense, Dropout, Input
from keras import optimizers, regularizers
from sklearn.metrics import confusion_matrix, accuracy_score, roc_curve, auc
from sklearn import preprocessing
import random
import h5py
import os
import copy
sns.set_style("whitegrid")
from keras.utils.vis_utils import plot_model
import seaborn as sns
from scipy.stats import norm
from scipy.signal import convolve
from sklearn.datasets import make_blobs

np.random.seed(2697)
random.seed(242)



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


#encoding_dim =  [10, 3, 3, 2, 2, 1]
encoding_dim =  [10, 10, 4, 3, 2, 1]

if __name__ == "__main__":

    output_dir = "AE_results/n_" + str(encoding_dim) + "_units"
    os.makedirs(output_dir, exist_ok=True)


    # Use Real Data
    sample = '2'

    # Load the HDF5 file
    with h5py.File('PII/Pal5_err.h5', 'r') as h5_file_in:
        # Extract the variables from the HDF5 file
        EQ_r = h5_file_in[sample].get('equatorial')
        RA_r = np.array(EQ_r.get('RA'))
        DEC_r = np.array(EQ_r.get('DEC'))
        D_r = np.array(EQ_r.get('D'))
        PMRA_COSDEC_r = np.array(EQ_r.get('PMRA_COSDEC'))
        PMDEC_r = np.array(EQ_r.get('PMDEC'))
        RV_r = np.array(EQ_r.get('RV'))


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

    # Simulated Data
    data1 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA, DEC, D, PMRA_COSDEC, PMDEC)])
    data1 = np.array(random.sample(list(data1), 1000))

    # Real Data
    #data2 = np.array([(a, b, c, d, e) for a, b, c, d, e in zip(RA_r, DEC_r, D_r, PMRA_COSDEC_r, PMDEC_r)])
    #data2 = np.array(random.sample(list(data2), 10000))
    data2, _ = make_blobs(n_samples=1000, n_features=5, centers=5, cluster_std=1.0, random_state=42)#cluster_std=3.2

    # Scale in [0, 1]
    data1 = (data1 - np.min(data1, axis=0)) / (np.max(data1, axis=0) - np.min(data1, axis=0))
    data2 = (data2 - np.min(data2, axis=0)) / (np.max(data2, axis=0) - np.min(data2, axis=0))

    # Build the autoencoder model
    input_data = Input(shape=(data1.shape[1],))
    autoencoder, encoder, decoder = build_autoencoder(data1.shape[1], encoding_dim)

    # Plot Model
    plot_model(autoencoder, to_file=output_dir + '/model_plot.png', show_shapes=True, show_layer_names=True)

    # Compile the autoencoder
    alpha = 0.5
    autoencoder.compile(optimizer='adam', loss='binary_crossentropy')

    # Fit to train set
    hist_auto = autoencoder.fit(data1, data1,
                    epochs=2500,
                    batch_size=256,
                    shuffle=True
                    )

    # Summarize history for loss
    plt.figure()
    plt.plot(hist_auto.history['loss'])
    plt.title('Autoencoder model loss')
    plt.ylabel('loss')
    plt.xlabel('epoch')
    plt.legend(['train', 'test'], loc='upper right')
    plt.savefig(f"{output_dir}/loss.png", bbox_inches='tight')
    #plt.show()



    # Encode and decode our test set
    encoded_data1 = encoder.predict(data1)
    encoded_data2 = encoder.predict(data2)

    decoded_output = decoder.predict(encoded_data1)
    #decoded_output = autoencoder.predict(data1)
    # Scale back to the original size
    t_data1 = decoded_output * (np.max(data1, axis=0) - np.min(data1, axis=0)) + np.min(data1, axis=0)

    index = 0
    output_dir = "AE_results/n_" + str(encoding_dim) + "_units"
    os.makedirs(output_dir, exist_ok=True)
    name = "Original (top) and Reconstructed (Bottom) data"
    for j in range(5):
        for k in range(j + 1, 5):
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

    # Create an XY graph
    plt.figure(figsize=(10, 6))

    # Generate points along the X-axis for visualization
    x_points = np.linspace(np.min(encoded_data1), np.max(encoded_data1), 500)

    # Generate points along the X-axis for visualization
    x_points2 = np.linspace(np.min(encoded_data2), np.max(encoded_data2), 500)


    # Compute the histogram of the X points
    hist, bins = np.histogram(encoded_data1, bins=40, range=(x_points.min(), x_points.max()))
    hist2, bins2 = np.histogram(encoded_data2, bins=40, range=(x_points2.min(), x_points2.max()))

    # Create an array of points to evaluate the PDF
    x_eval = 0.5 * (bins[1:] + bins[:-1])
    x_eval2 = 0.5 * (bins2[1:] + bins2[:-1])


    # Compute the PDF (probability density function) using KDE
    pdf = np.zeros(len(x_eval))
    for i, x in enumerate(x_eval):
        kernel = norm(x, 0.05)  # Adjust the bandwidth as needed
        pdf += hist[i] * kernel.pdf(x_eval)

    pdf2 = np.zeros(len(x_eval2))
    for i, x in enumerate(x_eval2):
        kernel = norm(x, 0.05)  # Adjust the bandwidth as needed
        pdf2 += hist[i] * kernel.pdf(x_eval)


    # Normalize the PDFs
    pdf /= pdf.sum()
    pdf2 /= pdf2.sum()

    # Plot the histogram
    plt.hist(encoded_data1, bins=100, range=(x_points.min(), x_points.max()), density=True, alpha=0.6, color='r', label='Encoded Data')

    # Plot the interpolating line
    fact = 20
    plt.plot(x_eval, fact*pdf, 'r-', lw=2, label='Simulation Data')
    plt.plot(x_eval2, fact*pdf2, 'b-', lw=2, label='Real Data')

    # Display the encoded_data1 values along the Y = -1 axis
    plt.scatter(encoded_data1, -np.ones_like(encoded_data1), s=5, color='red', label='Simulated Data', alpha=0.5)
    plt.scatter(encoded_data2, -1.5*np.ones_like(encoded_data1), s=5, color='blue', label='Real Data', alpha=0.5)

    # Set labels and titles
    plt.xlabel('Encoded Data')
    plt.ylabel('Frequency')
    plt.title('Histogram of Encoded Data')
    plt.legend(loc='upper right')

    # Save the histogram plot as an image
    plt.savefig(f"{output_dir}/histogram.png", bbox_inches='tight')

    # Show the histogram
    plt.show()