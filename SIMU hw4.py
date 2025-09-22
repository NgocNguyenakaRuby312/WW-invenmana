import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

# Create x-values from -4 to 4
x = np.linspace(-4, 4, 100)

# Calculate the normal densities with different standard deviations
y1 = norm.pdf(x, loc=0, scale=1/4)
y2 = norm.pdf(x, loc=0, scale=1/2)
y3 = norm.pdf(x, loc=0, scale=1)
y4 = norm.pdf(x, loc=0, scale=2)

# Plot the densities
plt.plot(x, y1, color='red', linewidth=2, label='sd=1/4')
plt.plot(x, y2, color='blue', linewidth=2, label='sd=1/2')
plt.plot(x, y3, color='green', linewidth=2, label='sd=1')
plt.plot(x, y4, color='purple', linewidth=2, label='sd=2')

# Add labels and title
plt.xlabel('x')
plt.ylabel('Density')
plt.title('Normal Density Functions')

# Add legend
plt.legend(loc='upper right')

# Show plot
plt.show()