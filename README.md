# A Certified 1.8883 Lower Bound and Small-Machine Trees for Online Parallel Machine Scheduling

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24930282.svg)](https://doi.org/10.5281/zenodo.24930282)

Yuanhongde Wang · cs.DS preprint · December 7, 2026 · [ORCID 0009-0002-0915-1481](https://orcid.org/0009-0002-0915-1481)

**[Read the paper](paper/main.pdf)** · [Verification transcript](scripts/results.txt) · [Build status](BUILD_STATUS.txt)

For online makespan scheduling on identical machines, the deterministic competitive ratio is at least **18883/10000 = 1.888300** at both 8,192 and 8,193 machines. The improvement over Xiao and Tan's displayed 1.887111 is exactly 0.001189 at 8,192 machines. All 37 phase minima and the final job agree across the two certificates. Combining prefix packings therefore gives the same bound for **every integer m ≥ 67,100,672**. [Xiao and Tan, version 1](https://arxiv.org/abs/2611.32565v1)

| Machines | Exact deterministic lower bound | Maximum jobs | Distinct leaf states |
| ---: | ---: | ---: | ---: |
| 4 | 4304999/2484899 ≈ 1.732464378 | 29 | 1,144 |
| 6 | 26745/15074 ≈ 1.774247048 | 49 | 21,393 |

The exact offline optimum is checked for every leaf. The five-machine rational reproduction falls just below Xiao and Tan's algebraic bound. The oblivious distributions for three, four and five machines also fall below known randomized bounds. Exact ratios in the cases studied remain open.

## Reproduce the certificates

From the repository root, use Bash, Python 3.9 or later, gzip and a C++17 compiler supporting signed 128-bit integers. The replay runs offline with one OpenBLAS thread. It builds its executables and regenerates the trees in a temporary directory.

```bash
mkdir -p .build
./scripts/reproduce.sh > .build/results.txt
diff -u scripts/results.txt .build/results.txt
```

The script compares regenerated trees with the archived graphs before independently verifying the archives. For each large list it reconstructs all class-end packings and the final packing. It also checks the shared minima, exact gains, five-machine and randomized computations, and losing controls on the unmodified four- and six-machine seeds. The expected diff is empty. [Archived certificates](scripts/data/) · [Tree checker](scripts/verify_trees.py) · [Packing checker](scripts/verify_large.cpp)

To regenerate the two large lists from their search parameters as a separate check, run the following from the root.

```bash
mkdir -p .build
g++ -O3 -std=c++17 scripts/large.cpp -o .build/large
for m in 8192 8193; do
  .build/large "$m" 500 888300 37 ".build/replay-$m.txt" &&
    cmp ".build/replay-$m.txt" "scripts/data/certificate_$m.txt" || exit 1
done
```

Each text row records a phase index, an integer size and its multiplicity. Row group 38 holds the one final job. In each JSON tree, the root is node 0. An internal node gives a job and a map from the chosen machine's **pre-placement** load to the next node ID. A leaf gives the exact offline optimum. Shared subtrees have the same issued prefix and sorted loads. The six-machine file uses gzip compression.

## Check the Lean proofs

The proof uses only the Lean standard distribution. With Elan installed, the repository's toolchain file selects Lean 4.33.1. From the repository root run

```bash
export PATH="$HOME/.elan/bin:$PATH"
mkdir -p .build
lean lean/OnlineParallelScheduling.lean > .build/lean.log
diff -u lean/verification.log .build/lean.log
```

The build also used the following command with the existing verification environment.

```bash
PATH="$HOME/.elan/bin:$PATH" lake --dir "$HOME/open-math-agents/.oma/formal-conjectures" env lean lean/OnlineParallelScheduling.lean
```

The Lean file covers the decomposition and its sharp conductor, preservation of phase minima under replication, collision and terminal thresholds, scaling and the three rational comparisons. The last lines print the axioms for every theorem. [Lean source](lean/OnlineParallelScheduling.lean) · [Kernel axiom report](lean/verification.log)

## Build the paper

Use pdfLaTeX, BibTeX and the standard LaTeX packages listed in the preamble.

```bash
cd paper && pdflatex -halt-on-error main.tex && bibtex main && pdflatex -halt-on-error main.tex && pdflatex -halt-on-error main.tex
```

The checked-in BibTeX bibliography and LaTeX reference data give the first pass of a fresh checkout the citation numbers and cross-references. The command regenerates both files. [LaTeX source](paper/main.tex) · [BibTeX entries](paper/references.bib)

## Citation and licenses

Cite the preprint using the preferred citation in [CITATION.cff](CITATION.cff) (Zenodo DOI: [`10.5281/zenodo.24930282`](https://doi.org/10.5281/zenodo.24930282)).

The manuscript, TeX source and PDF carry **CC BY 4.0**. The verification code, Lean proofs and certificates carry the **MIT License**. The paper identifies the prior instances used to construct the new bounds. [Paper license](paper/LICENSE) · [Repository license](LICENSE)
