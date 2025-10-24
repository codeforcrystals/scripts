# This script Read file(s) and filter lines with RDF_Value == 1.000000

#Read the file 
filename = "rdf_results.txt"

with open(filename, "r") as f:
    # Read header separately
    header = f.readline().strip()
    print(header)  # keep the header
    
    for line in f:
        parts = line.split()
        if len(parts) == 3:
            poscar_x, poscar_y, rdf_value = parts
            if float(rdf_value) == 1.0:
                print(line.strip())
