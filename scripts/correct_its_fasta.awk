# This script applies taxonomy corrections to a UNITE-styled FASTA file using
# a CSV file containing accession IDs, expected original taxonomies, and
# replacement taxonomies. It checks that the expected original taxonomy
# matches before applying a correction, replaces the taxonomy lineage, and
# updates the sequence name to the new species name while preserving all
# other header fields and sequence lines.
#
# Corrections that cannot be applied are reported as warnings:
#   - Accession IDs not found in the FASTA file.
#   - Accession IDs where the expected original taxonomy does not match.
#
# Required arguments:
#   -v corrections_file=CORRECTIONS.csv  CSV file containing taxonomy corrections
#       with three columns:
#           search_for: NCBI Accession ID to search for (second pipe-separated header field).
#           search:     Expected original taxonomy lineage.
#           replace:    Replacement taxonomy lineage.
# 
# Required input files:
#   input.fasta:    FASTA file to apply corrections to.
#
# Usage:
#   awk -v corrections_file=CORRECTIONS.csv -f correct-its-fasta.awk input.fasta

BEGIN {
    if (corrections_file == "") {
        print "Usage: awk -v corrections_file=CORRECTIONS.csv -f correct-its-fasta.awk input.fasta"
        exit 1
    }

    # Read corrections from CSV file
    line_number = 0
    while ((getline line < corrections_file) > 0) {
        line_number++

        # Skip CSV header and empty lines
        if (line_number == 1 || line == "") {
            continue # Skip the remaining loop body and read the next CSV row
        }

        # Split the CSV row by ',' and store the resulting fields in the columns array
        split(line, columns, ",")

        # Remove optional quotes and surrounding whitespace
        for (i = 1; i <= 3; i++) {
            gsub(/^[ \t]*"/, "", columns[i])
            gsub(/^[ \t]*$/, "", columns[i])
            gsub(/^[ \t]+|[ \t]+$/, "", columns[i])
            sub(/\r$/, "", columns[i])
        }

        search_for = columns[1]
        search = columns[2]
        replace = columns[3]

        corrections[search_for] = search
        replacements[search_for] = replace
    }
    close(corrections_file)
}

# Process FASTA headers
/^>/ {
    # Split FASTA header into fields and store the number of fields in n_fasta_headers
    n_fasta_headers = split($0, fields, /\|/)

    # Extract accession ID (second pipe-separated field)
    accession = fields[2]

    if (accession in corrections) {
        found[accession] = 1 # Track that the accession exists in the FASTA

        old_taxonomy = corrections[accession]
        new_taxonomy = replacements[accession]

        # Check that the expected old taxonomy exists
        position = index(fields[5], old_taxonomy)
        
        if (position) {
            # Replace the old taxonomy substring with the new one while preserving the rest of the field
            fields[5] = substr(fields[5], 1, position -1) \
                new_taxonomy \
                substr(fields[5], position + length(old_taxonomy))

            # Split the new taxonomy by ';' and store the resulting ranks in the ranks array
            rank_count = split(new_taxonomy, ranks, ";") #

            # Replace the original sequence name with the species name from the last rank
            fields[1] = ranks[rank_count]

            # Remove the species rank prefix
            sub(/^s__/, "", fields[1])

            # Restore the FASTA header marker (>) before the new sequence name
            fields[1] = ">" fields[1]

            print "Corrected " accession > "/dev/stderr"
        } else {
            print "WARNING: Skipping " accession \
            ": expected taxonomy not found" > "/dev/stderr"
        }
    }

    # Reconstruct header, preserving all other fields
    header = fields[1]

    for (i = 2; i <= n_fasta_headers; i++) {
        header = header "|" fields[i]
    }

    print header
    next # Prevent the header from being printed again by the general rule
}

# Print all non-header lines unchanged
{
    print
}

END {
    # Report corrections whose accession IDs were never found in the FASTA
    for (accession in corrections) {
        if (!(accession in found)) {
            print "WARNING: Accession " accession \
            " not found in FASTA" > "/dev/stderr"
        }
    }
}
