
#----------------------------------Import modules------------------------------
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from keras.models import Sequential, Model
from keras.layers import Activation, Dense, Dropout, Input
from keras import optimizers, regularizers
from sklearn.metrics import confusion_matrix,accuracy_score, roc_curve, auc
from sklearn import preprocessing
import random
import h5py
import os
sns.set_style("whitegrid")

np.random.seed(697)
random.seed(42)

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

# Scale in [0, 1]
data1 = (data1 - np.min(data1, axis=0)) / (np.max(data1, axis=0) - np.min(data1, axis=0))





#------------------------------------Build the AutoEncoder------------------------------------

# Choose size of our encoded representations (we will reduce our initial features to this number)
encoding_dim = 1

# Define input layer
input_data = Input(shape=(data1.shape[1],))
# Define encoding layer
encoded = Dense(encoding_dim, activation='elu')(input_data)
# Define decoding layer
decoded = Dense(data1.shape[1], activation='sigmoid')(encoded)
# Create the autoencoder model
autoencoder = Model(input_data, decoded)
#Compile the autoencoder model
alpha = 0.5
autoencoder.compile(optimizer='adam',
                    #loss=['binary_crossentropy','mse'],loss_weights=[alpha,1-alpha])
                    loss='binary_crossentropy')





#Fit to train set, validate with dev set and save to hist_auto for plotting purposes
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
plt.show()



# Create a separate model (encoder) in order to make encodings (first part of the autoencoder model)
encoder = Model(input_data, encoded)

# Create a placeholder for an encoded input
encoded_input = Input(shape=(encoding_dim,))
# Retrieve the last layer of the autoencoder model
decoder_layer = autoencoder.layers[-1]
# Create the decoder model
decoder = Model(encoded_input, decoder_layer(encoded_input))

# Encode and decode our test set (compare them vizually just to get a first insight of the autoencoder's performance)
encoded_x = encoder.predict(data1)
decoded_output = decoder.predict(encoded_x)

# Scale back to the origian size
t_data1 = decoded_output * (np.max(data1, axis=0) - np.min(data1, axis=0)) + np.min(data1, axis=0)

index = 0
output_dir = "AE_results/n_"+ str(encoding_dim) + "_units"
os.makedirs(output_dir, exist_ok=True)
name = "Original (top) and Reconstructed (Bottom) data"
for j in range(5):
    for k in range(j + 1, 5):
        print("Generating plot " + str(index))

        # Create subplots for visualizing clusters
        fig, axes = plt.subplots(2, 1, figsize=(15, 8))
        plt.subplots_adjust(hspace=0.5)

        # Scatter plot of the data points with labels
        axes[0].scatter(data1[:, j], data1[:, k], s=10)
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
        #plt.show()
        plt.close()

        index += 1

