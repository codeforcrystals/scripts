import numpy as np
import matplotlib.pyplot as plt
import re

def plot_directory_vs_e7(filename):
    """
    Plot directory_name vs E7 from energy_forces.dat file
    
    Parameters:
    filename (str): Path to the energy_forces.dat file
    """
    
    # Read the data
    directories = []
    e7_values = []
    
    with open(filename, 'r') as file:
        # Skip the header line
        next(file)
        
        for line in file:
            # Split the line by whitespace
            data = line.strip().split()
            
            if len(data) >= 15:  # Ensure we have enough columns (E7 is column 14)
                directory = data[0]
                
                # Extract E7 value (14th column, index 13)
                try:
                    e7 = float(data[13])
                    directories.append(directory)
                    e7_values.append(e7)
                except (ValueError, IndexError) as e:
                    print(f"Warning: Could not parse E7 value in line: {line.strip()}")
                    continue
    
    if not directories:
        print("No valid data found!")
        return
    
    # Create the plot
    plt.figure(figsize=(12, 8))
    
    # Extract numeric part from directory names for better x-axis ordering
    dir_numbers = []
    for dir_name in directories:
        # Extract numbers from directory names like "perm_001", "perm_002", "swap_0", "swap_200", etc.
        match = re.search(r'\d+', dir_name)
        if match:
            dir_numbers.append(int(match.group()))
        else:
            dir_numbers.append(len(dir_numbers) + 1)  # Fallback: sequential numbering
    
    # Create the plot
    plt.plot(dir_numbers, e7_values, 'o-', linewidth=2.5, markersize=8, 
             markerfacecolor='lightblue', markeredgecolor='darkblue', 
             markeredgewidth=1.5)
    # Customize the plot
    plt.xlabel('Structure Number', fontsize=14, fontweight='bold')
    plt.ylabel('Energy(eV)', fontsize=14, fontweight='bold')
    #plt.title('Directory vs E7 Energy', fontsize=16, fontweight='bold')
    
    # Add grid for better readability
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # Format y-axis to show proper scientific notation if needed
    if max(e7_values) - min(e7_values) < 0.1:  # Small energy differences
        plt.gca().ticklabel_format(useOffset=False)
    
    # Add value labels on points if there are not too many points
    if len(directories) <= 20:
        for i, (x, y) in enumerate(zip(dir_numbers, e7_values)):
            plt.annotate(f'{y:.6f}', (x, y), textcoords="offset points", 
                        xytext=(0,10), ha='center', fontsize=9)
    
    # Adjust layout and show plot
    plt.tight_layout()
    plt.show()


    min_index = np.argmin(e7_values)
    max_index = np.argmax(e7_values)
    
    # Print some statistics
    print(f"Number of data points: {len(e7_values)}")
    print(f"Energy range: {min(e7_values):.8f} to {max(e7_values):.8f}")
    print(f"Average E7: {np.mean(e7_values):.8f}")
    print(f"Standard deviation: {np.std(e7_values):.8f}")
    #print(f"Min Energy: {min(e7_values)}")
    #print(f"Max Energy: {max(e7_values)}")
    print(f"Min Energy: Structure-{dir_numbers[min_index]} ({directories[min_index]})  {e7_values[min_index]:.8f}")
    print(f"Max Energy: Structure-{dir_numbers[max_index]} ({directories[max_index]})  {e7_values[max_index]:.8f}")

# Alternative version with bar chart
def plot_directory_vs_e7_bar(filename):
    """
    Alternative bar chart version
    """
    
    directories = []
    e7_values = []
    
    with open(filename, 'r') as file:
        next(file)  # Skip header
        
        for line in file:
            data = line.strip().split()
            if len(data) >= 15:
                try:
                    directories.append(data[0])
                    e7_values.append(float(data[13]))
                except (ValueError, IndexError):
                    continue
    
    if not directories:
        print("No valid data found!")
        return
    
    plt.figure(figsize=(14, 8))
    
    # Create bar chart
    bars = plt.bar(range(len(directories)), e7_values, 
                  color='skyblue', edgecolor='navy', alpha=0.7)
    
    # Customize
    plt.xlabel('Directory', fontsize=14, fontweight='bold')
    plt.ylabel('E7 Energy', fontsize=14, fontweight='bold')
    plt.title('Directory vs E7 Energy (Bar Chart)', fontsize=16, fontweight='bold')
    plt.xticks(range(len(directories)), directories, rotation=45, ha='right')
    plt.grid(True, alpha=0.3, axis='y')

    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.6f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.show()

# Main execution
if __name__ == "__main__":
    filename = "energy_forces.dat"
    
    try:
        # Create the line plot
        plot_directory_vs_e7(filename)
        
        # Uncomment the line below if you also want to see the bar chart version
        # plot_directory_vs_e7_bar(filename)
        
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found!")
        print("Please make sure the file exists in the current directory.")
    except Exception as e:
        print(f"An error occurred: {e}")
