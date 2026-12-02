import matplotlib.pyplot as plt
import seaborn as sns; sns.set()
import numpy as np
from sklearn import mixture


# Generate some data
from sklearn.datasets import make_blobs
X, y_true = make_blobs(n_samples=1000, centers=4,
                        cluster_std=1.0, random_state=0)
X = X[:, ::-1] # flip axes for better plotting


X2=[np.random.uniform(-10,10,10000),np.random.uniform(-7,7,10000)]
X2 = np.array(X2).T

# replace X2 ----------------------------------------
'''
from NPerlinNoise import *

noise = Noise(
    seed=1,#None,
    frequency=64,
    waveLength=128,
    warp=None,
    _range=None,
    octaves=8,
    persistence=0.5,
    lacunarity=2
)



h, _ = perlinGenerator(noise,
                                (0, 10000),
                                (0, 2),
                            )
h = 20*h/(np.max(h) - np.min(h))
X2 = h

import noise

N = 2  # Number of dimensions
width, height = 2, 10000  # Size of the grid

# Create an empty N-dimensional array to store the noise values
shape = (height, width) + (1,) * (N - 2)
perlin_data = np.empty(shape)

# Generate Perlin noise for each point in the grid
for y in range(height):
    for x in range(width):
        # Generate Perlin noise value for the current point (x, y)
        point = (x / width, y / height)
        perlin_value = noise.snoise2(*point, octaves=6, persistence=0.5, lacunarity=2.0, repeatx=1024, repeaty=1024, base=0)
        perlin_data[y, x] = perlin_value    

X2 = 30*perlin_data
'''
# Set the dimensions and number of points
import noise
num_points = 10000

# Generate random 2D points with Perlin-distributed coordinates
def generate_perlin_points(num_points, scale=1.0, seed=0, repeat = 10240):
    np.random.seed(seed)
    points = np.random.rand(num_points, 2)
    
    for i in range(num_points):
        x, y = points[i]
        perlin_x = noise.snoise2(x * scale, y * scale, octaves=6, persistence=0.5, lacunarity=2.0, repeatx=repeat, repeaty=repeat, base=0)
        perlin_y = noise.snoise2(x * scale + 1000, y * scale + 1000, octaves=6, persistence=0.5, lacunarity=2.0, repeatx=repeat, repeaty=repeat, base=0)
        points[i] = [perlin_x, perlin_y]
    
    return points

perlin_points = 20*generate_perlin_points(num_points)
X2 = perlin_points
# ---------------------------------------------------

plt.figure()
plt.subplot(211)
plt.xlim([-14,14])
plt.ylim([-7,7])
plt.title("training sample")
plt.scatter(X[:,0],X[:,1],color='k',s=2)
plt.subplot(212)
plt.xlim([-14,14])
plt.ylim([-7,7])
plt.title("Second sample")
plt.scatter(X2[:,0],X2[:,1],color='k',s=2)
plt.tight_layout()

#Check optimal number of components
plt.figure()
n_components = np.arange(1, 21)
models = [mixture.GaussianMixture(n_components=n, covariance_type='full', random_state=0).fit(X) for n in n_components]

plt.plot(n_components, [m.bic(X) for m in models], label='BIC')
plt.plot(n_components, [m.aic(X) for m in models], label='AIC')
plt.legend(loc='best')
plt.xlabel('n_components');

# Model for optimal number of components
ncomp = 3
model = mixture.GaussianMixture(n_components=ncomp, covariance_type='full')
gmm = model.fit(X)


""" on X """
labels = gmm.predict(X)
densities = gmm.score_samples(X) # these are the likelihoods
density_threshold = np.percentile(densities, 10)
good = X[densities >= density_threshold] # points of the training sample above the threshold
anomalies = X[densities < density_threshold] # outliers of the training sample (given the threshold)
anomalies_std = X[densities < np.mean(densities)-np.std(densities)] # outliers of the training sample (given a definition  based on the std devitation)

""" on X2 """
labels2 = gmm.predict(X2)
densities2 = gmm.score_samples(X2) # these are the likelihoods
good2 = X2[densities2 >= density_threshold] # points of the second sample compatible with the X distribution, given the threshold
anomalies2 = X2[densities2 < density_threshold] # outliers of the second sample given the distribution defined by the training sample X
anomalies_std2 = X2[densities2 < np.mean(densities)-np.std(densities)] #outliers with a definition based on the stdard deviation



plt.figure()
plt.subplot(211)
plt.xlim([-14,14])
plt.ylim([-7,7])

plt.title("training sample")
probs = gmm.predict_proba(X)
size = 50 * probs.max(1) ** 2  # square emphasizes differences
plt.scatter(X[:, 0], X[:, 1], c=labels, cmap='viridis',
facecolor="None", s=5, alpha=1.,label="all");
plt.scatter(anomalies[:, 0], anomalies[:, 1], facecolor='None',
edgecolor='k', s=15, label="outliers")
#plt.scatter(anomalies_std[:, 0], anomalies_std[:, 1], edgecolor='blue',facecolor="None", s=15)
plt.legend()


plt.subplot(212)
plt.xlim([-14,14])
plt.ylim([-7,7])
plt.title("second sample")
probs2 = gmm.predict_proba(X2)
size2 = 50 * probs2.max(1) ** 2  # square emphasizes differences
plt.scatter(X2[:, 0], X2[:, 1], c=labels2, cmap='viridis', facecolor="None", s=5, alpha=0.5,label='all');
plt.scatter(good2[:, 0], good2[:, 1],  edgecolor="red", facecolor="None", s=5,alpha=1,label='good')
plt.legend()
plt.tight_layout()

plt.show()