import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FormatStrFormatter
import itertools

# Read data - using delimiter to handle multiple spaces
data = np.loadtxt('rdf_results.txt', dtype=str, skiprows=1)

# Extract structure pairs and RDF values
structure_pairs = data[:, :2]  # First two columns are the POSCAR pairs
rdf_values = data[:, 2].astype(float)  # Third column is RDF values

# Extract structure indices from the pair names and create labels
x_labels = []
for pair in structure_pairs:
    struct1 = pair[0].replace('POSCAR', '')
    struct2 = pair[1].replace('POSCAR', '')
    x_labels.append(f'{struct1}-{struct2}')

# Create line plot
plt.figure(figsize=(16, 6))
x_positions = np.arange(len(rdf_values))

line = plt.plot(x_positions, rdf_values, 'o-', color='steelblue', linewidth=1.5, markersize=5, markerfacecolor='orange')

# Create x-axis labels with range intervals (e.g., 1-100, 101-200, etc.)
interval = 500  # This will determine how many data points each range covers
custom_xticks = []
custom_xlabels = []

for i in range(0, len(x_positions), interval):
    if i < len(x_positions):
        custom_xticks.append(i)
        # Calculate the range for this interval
        start_range = i + 1
        end_range = min(i + interval, len(x_positions))
        custom_xlabels.append(f'{start_range}-{end_range}')

plt.xticks(custom_xticks, custom_xlabels, rotation=45)

plt.xlabel('Structure Pair Range')
plt.ylabel('$R_{x}$')
plt.title('RDF Values for All POSCAR Pairs')
plt.grid(True, alpha=0.3)

# Highlight minimum and maximum values
min_idx = np.argmin(rdf_values)
max_idx = np.argmax(rdf_values)

# For min/max labels, still show the actual pair names
plt.plot(min_idx, rdf_values[min_idx], 'o', markersize=10, markerfacecolor='green',
         markeredgecolor='black', label=f'Min: {x_labels[min_idx]} = {rdf_values[min_idx]:.3f}')
plt.plot(max_idx, rdf_values[max_idx], 'o', markersize=10, markerfacecolor='red',
         markeredgecolor='black', label=f'Max: {x_labels[max_idx]} = {rdf_values[max_idx]:.3f}')

# Customize the coordinate format - still show actual pair on hover
def format_coord(x, y):
    if 0 <= x < len(x_labels):
        return f'Pair {int(x)+1}: {x_labels[int(x)]}: RDF = {y:.6f}'
    else:
        return f'x={x:.2f}, y={y:.6f}'

#print(f"Pairs with RDF = 1.000000: {[label for label, value in zip(x_labels, rdf_values) if abs(value - 1.0) < 1e-6]}")

plt.gca().format_coord = format_coord

plt.legend()
plt.tight_layout()
plt.show()

# Print diagnostic information
print(f"Number of RDF values: {len(rdf_values)}")
print(f"First few pairs: {x_labels[:5]}")
print(f"First few RDF values: {rdf_values[:5]}")
print(f"Minimum RDF: {rdf_values[min_idx]:.6f} at pair {x_labels[min_idx]}")
print(f"Maximum RDF: {rdf_values[max_idx]:.6f} at pair {x_labels[max_idx]}")
print(f"Pairs with RDF = 1.000000: {[label for label, value in zip(x_labels, rdf_values) if abs(value - 1.0) < 1e-6]}")
#print(f"Pairs with RDF ≥ 0.950000: {[label for label, value in zip(x_labels, rdf_values) if value >= 0.95]}")
#print(f"X-axis will show ranges with interval of {interval} pairs")
