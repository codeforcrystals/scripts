#!/bin/bash

# Create the output directory
mkdir -p rdf_structures

# Output file for RDF results
output_file="rdf_results.txt"

# Write header to the output file
echo "POSCAR_X    POSCAR_Y    RDF_Value" > "$output_file"

# Get total number of POSCAR files from user
echo "Enter the number of POSCAR files:"
read num_poscars

# Get starting index from user
echo "Enter the starting index of POSCAR files (0 or 1):"
read start_index

# Calculate total number of combinations for progress tracking
total_combinations=$(( (num_poscars * (num_poscars - 1)) / 2 ))
current_count=0

# Calculate end index
end_index=$((start_index + num_poscars - 1))

echo "Total POSCAR files: $num_poscars (from POSCAR$start_index to POSCAR$end_index)"
echo "Total combinations to process: $total_combinations"

# Create a safe working directory
safe_dir="maise_temp_workdir"
mkdir -p "$safe_dir"

# Loop through all combinations systematically
for i in $(seq $start_index $end_index); do
    for j in $(seq $start_index $end_index); do
        # Skip when i == j (same file)
        if [ $i -eq $j ]; then
            continue
        fi
        
        # Only process each pair once (i < j)
        if [ $i -lt $j ]; then
            current_count=$((current_count + 1))
            
            # Define source filenames
            source_x="POSCAR$i"
            source_y="POSCAR$j"
            
            echo "Processing combination $i-$j ($current_count/$total_combinations)..."
            echo "Files: $source_x and $source_y"
            
            # Check if both source files exist
            if [ ! -f "$source_x" ]; then
                echo "Error: $source_x not found, skipping combination $i-$j..."
                continue
            fi
            
            if [ ! -f "$source_y" ]; then
                echo "Error: $source_y not found, skipping combination $i-$j..."
                continue
            fi

            # Clean up the safe working directory completely
            rm -rf "$safe_dir"/*
            
            # Copy original files to safe working directory
            cp "$source_x" "$safe_dir/POSCAR0"
            cp "$source_y" "$safe_dir/POSCAR1"
            
            # Store original file permissions and sizes for verification
            original_size_x=$(stat -f%z "$source_x" 2>/dev/null || stat -c%s "$source_x" 2>/dev/null)
            original_size_y=$(stat -f%z "$source_y" 2>/dev/null || stat -c%s "$source_y" 2>/dev/null)

            # Change to safe directory and run maise
            cd "$safe_dir"
            
            echo "Running maise -cxc in safe directory..."
            maise_output=$(maise -cxc 2>&1)
            maise_exit_code=$?
            
            echo "Maise exit code: $maise_exit_code"
            
            # Extract the RDF value from the maise output
            rdf_value=$(echo "$maise_output" | grep -E '^[0-9]+\.?[0-9]*$' | head -1)
            
            # If not found, try other common formats
            if [ -z "$rdf_value" ]; then
                rdf_value=$(echo "$maise_output" | grep -oE '[0-9]+\.[0-9]+' | head -1)
            fi
            
            # If still not found, look for RDF in the output
            if [ -z "$rdf_value" ]; then
                rdf_value=$(echo "$maise_output" | grep -i 'rdf' | grep -oE '[0-9]+\.[0-9]+' | head -1)
            fi

            # If still not found, try to get the last number in output
            if [ -z "$rdf_value" ]; then
                rdf_value=$(echo "$maise_output" | tr ' ' '\n' | grep -E '^[0-9]+\.[0-9]+$' | tail -1)
            fi

            echo "Extracted RDF value: $rdf_value"

            # Return to original directory
            cd ..

            # Check if RDF files were generated in safe directory
            if [ -f "$safe_dir/RDF0.dat" ] && [ -f "$safe_dir/RDF1.dat" ]; then
                echo "RDF files generated successfully"
                
                # Create directory for this structure combination
                #combination_dir="rdf_structures/combination_${i}_${j}"
                #mkdir -p "$combination_dir"

                # Copy all relevant files to the structure directory FROM SAFE DIR
                #cp "$safe_dir/POSCAR0" "$combination_dir/"
                #cp "$safe_dir/POSCAR1" "$combination_dir/"
                #cp "$safe_dir/RDF0.dat" "$combination_dir/"
                #cp "$safe_dir/RDF1.dat" "$combination_dir/"
                
                # Also copy the original POSCAR files with their original names
                #cp "$source_x" "$combination_dir/"
                #cp "$source_y" "$combination_dir/"
                
                echo "Created combination directory: $combination_dir"
            else
                echo "Warning: RDF files not generated for combination $i-$j"
                if [ -z "$rdf_value" ]; then
                    rdf_value="N/A"
                    echo "No RDF value extracted, setting to N/A"
                fi
            fi

            # If we still don't have a value, set to N/A
            if [ -z "$rdf_value" ]; then
                rdf_value="N/A"
            fi

            # Append result to output file
            result_line="${source_x}    ${source_y}    ${rdf_value}"
            echo "$result_line" >> "$output_file"
            echo "Saved to results: $result_line"

            # Verify original files are still intact
            current_size_x=$(stat -f%z "$source_x" 2>/dev/null || stat -c%s "$source_x" 2>/dev/null)
            current_size_y=$(stat -f%z "$source_y" 2>/dev/null || stat -c%s "$source_y" 2>/dev/null)
            
            if [ ! -f "$source_x" ] || [ "$current_size_x" -ne "$original_size_x" ]; then
                echo "CRITICAL ERROR: $source_x was modified or deleted! Please restore from backup."
                exit 1
            fi
            
            if [ ! -f "$source_y" ] || [ "$current_size_y" -ne "$original_size_y" ]; then
                echo "CRITICAL ERROR: $source_y was modified or deleted! Please restore from backup."
                exit 1
            fi

            echo "Verified original files are intact"
            echo "Completed processing combination $i-$j, RDF value: $rdf_value"
            
            # Show progress every 10 combinations for better monitoring
            if (( current_count % 10 == 0 )); then
                echo "Progress: $current_count/$total_combinations combinations processed"
                echo "Last entry:"
                tail -n 1 "$output_file"
                echo "---"
            fi
        fi
    done
done

# Move the output file to the results directory
mv "$output_file" "rdf_structures/"

# Clean up safe directory
rm -rf "$safe_dir"

echo "All calculations completed. Results stored in rdf_structures/"
echo "Total combinations processed: $current_count/$total_combinations"
echo "RDF values summary: rdf_structures/$output_file"
