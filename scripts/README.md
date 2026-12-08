# Scripts

This directory is aimed to contain various scripts that can be used by the
build scripts and makefiles in each respective database build folder.


## Python scripts to generate input files for `emu build-database`

### Dependencies

- [biopython](https://biopython.org) (also a dependency of emu)
- [pandas](https://pandas.pydata.org) (also a dependency of emu)
- [emu](https://github.com/treangenlab/emu) - for building the final database

### SBDI Sativa 16S GTDB database for prokaryote identification: `sbdi_for_emu.py`

```
usage: sbdi_for_emu.py [-h] -f INPUT_FASTA -n DB_NAME -o OUTDIR [-a]

Generate input files from the SBDI Sativa curated 16S GTDB database for `emu
build-database`

optional arguments:
  -h, --help            show this help message and exit
  -f INPUT_FASTA, --input-fasta INPUT_FASTA
                        FASTA file from the SBDI Sativa 16S GTDB database
  -n DB_NAME, --db-name DB_NAME
                        database name to be added to the sequence IDs
  -o OUTDIR, --outdir OUTDIR
                        output directory
  -a, --include-archaea
                        include archaea (default = bacteria only)
```

1. Download the input FASTA file from the Swedish Biodiversity Data Infrastructure https://doi.org/10.17044/scilifelab.14869077. The script works with the `assignTaxonomy` type of FASTA file.
2. Prepare input files for database build. Example:
```
python scripts/sbdi_for_emu.py \
    --input-fasta <path/to/*assignTaxonomy*.fna> \
    --db-name <db_name> \
    --outdir <path/to/output_folder>
```
This generates three input files for building the database without NCBI taxonomy: `emu_input.fa`, `seq2tax.map` and `taxonomy.tsv`.

3. Build database:
```
emu build-database <database name> \
    --sequences emu_input.fa \
    --seq2tax seq2tax.map \
    --taxonomy-list taxonomy.tsv
```

### UNITE ITS database for eukaryote identification: `unite_for_emu.py`

```
usage: unite_for_emu.py [-h] -f INPUT_FASTA -n DB_NAME -o OUTDIR [-s]

Generate input files from the UNITE database for `emu build-database`

optional arguments:
  -h, --help            show this help message and exit
  -f INPUT_FASTA, --input-fasta INPUT_FASTA
                        FASTA file from the UNITE general FASTA release
  -n DB_NAME, --db-name DB_NAME
                        database name to be added to the sequence IDs
  -o OUTDIR, --outdir OUTDIR
                        output directory
  -s, --sh              add UNITE species hypotheses accessions to species names
```

1. Download the input FASTA file from https://unite.ut.ee/repository.php
2. Prepare input files for database build. Example:
```
python scripts/unite_for_emu.py \
    --input-fasta <path/to/sh_general_release_dynamic_xx.xx.xxxx_dev.fasta> \
    --db-name <db_name> \
    --outdir <path/to/output_folder>
```
This generates three input files for building the database without NCBI taxonomy: `emu_input.fa`, `seq2tax.map` and `taxonomy.tsv`.

3. Build database:
```
emu build-database <database name> \
    --sequences emu_input.fa \
    --seq2tax seq2tax.map \
    --taxonomy-list taxonomy.tsv
```

#### Notes on usage
The `--sh` option adds UNITE species hypothesis (SH) accessions to taxon names. With SHs added, the `emu abundance` output will look like this:
| species | SH | estimated counts |
| -------- | ------- | ------- |
| Aspergillus_subversicolor_SH1715059.10FU | SH1715059.10FU | 35382.19864661869 |

Compared to the default output:
| species | estimated counts |
| -------- | ------- |
| Aspergillus_subversicolor | 35382.19864661869 |


### References

Abarenkov K. et al. (2024) ‘The UNITE database for molecular identification and taxonomic communication of fungi and other eukaryotes: sequences, taxa and classifications reconsidered.‘ Nucleic Acids Research, https://doi.org/10.1093/nar/gkad1039.

Curry, K.D. et al. (2022) ‘Emu: species-level microbial community profiling of full-length 16S rRNA Oxford Nanopore sequencing data‘, Nature Methods, 19(7), pp. 845–853. https://doi.org/10.1038/s41592-022-01520-4.

Parks, D.H. et al. (2018) ‘A standardized bacterial taxonomy based on genome phylogeny substantially revises the tree of life.‘ Nature Biotechnology, 36: 996-1004. https://doi.org/10.1038/nbt.4229.

Swedish Biodiversity Data Infrastructure (SBDI; 2021). SBDI Sativa curated 16S GTDB database. https://doi.org/10.17044/scilifelab.14869077.
