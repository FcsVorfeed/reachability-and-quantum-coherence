# How Does Reachability Limit the Observability of Quantum Coherence?

**Two predictions for the same observation region and the sample complexity of quantum state discrimination**

[Paper · PDF, 29 pages](paper_ver1.0/论文.pdf) · [中文导读](paper_ver1.0/README.md) · [Markdown](paper_ver1.0/论文.md) · [Offline HTML](paper_ver1.0/阅读版.html) · [Reproduction guide](paper_ver1.0/核验/核验说明.md)

*可达性如何限制相干性的可观测性？* · Research preprint v1.0 · 30 December 2026 · The manuscript is in Chinese. It has not undergone journal peer review.

A single light travels through a chain of diamonds. At the last junction it can take just one branch. Yet the equations for the final wire values allow **any odd number** of final branches. How much does that difference matter to an observer who can see only part of the network?

![Two diamonds in region A feed three parallel branches in region B. The orange route takes the upper path, then the lower path, then the middle branch.](paper_ver1.0/构建/接线.svg)

Consider two preparations. One uses the terminal states the light can reach. The other uses every solution of the static equations. **The observer knows which set was used.** In each case the task is to distinguish an equal-amplitude coherent superposition with known phases from its fully dephased mixture, with equal prior probabilities.

## Which region would you observe?

In [Theorem 1](paper_ver1.0/论文.pdf#page=4), 14 diamonds and 28 final branches give two regions of 56 wires each. Keep the wiring and all 40 controlled-Z gates fixed. In the absence of noise, the optimal success probabilities with one copy are

| Known set of terminal states | A · diamonds | B · final branches |
| --- | ---: | ---: |
| Dynamically reachable | **8185/8192** | 1/2 |
| All static solutions | 1/2 | **16383/16384** |

The better of the two regions switches. At each entry equal to 1/2 the two reduced states coincide, so even arbitrarily many copies leave the observer guessing.

## How many copies does the same region need?

[Theorem 7](paper_ver1.0/论文.pdf#page=14) uses a different family with $4d$ diamonds and $d$ final branches. Draw a public quadratic phase program from the Hankel family in Eq. (3) before sampling the visible wires. Each wire is independently visible with probability $a$. Each visible wire undergoes an independent phase flip with probability $p$ on each copy. The two sources in each test have equal prior probabilities. Both tests use the same program and the same visible region. The observer may measure all copies jointly.

For each fixed $0<p<1/2$ there is an open interval of visibility probabilities. Fix $a$ in this interval and a target success probability strictly between 1/2 and 1. For almost every sequence of programs, with probability tending to one over regions, **one copy suffices on the reachable set** while the static set requires exponentially many copies. The paper gives the exponent and the Gaussian fluctuations of the logarithm of the copy count across regions.

**A finite guarantee.** Take $d=2^{21}$, $a=0.63$, $p=0.10$ and a target of $2/3$. [Corollary 9](paper_ver1.0/论文.pdf#page=20) gives one copy versus **at least 122,167,958,642 copies**. The probability of an exceptional program is at most one in a million. For each remaining program the conditional probability of an exceptional region is also at most one in a million. The count is a mathematical lower bound.

[Corollary 8](paper_ver1.0/论文.pdf#page=18) compares two ways of sampling the region. Resampling strictly lowers the static exponent throughout the interval. At the same visibility and noise rates, the limiting values of $\log_2(n_*)/d$ are

| Observation protocol | Static exponent, bits per final branch |
| --- | ---: |
| Draw the region once and reuse it | 0.00005982186011 |
| Redraw independently for each copy, reveal its region and count every request | 0.00003876291317 |

The program matters. With all phases set to zero, one copy eventually suffices with high probability for both sets. The model assumes no extra environment record of the path beyond the specified noise. [Section 7.2](paper_ver1.0/论文.pdf#page=21) discusses these limits.

## Reproduce the results

With Python 3.11 or later, run these commands from the repository root. Both use only the standard library.

```sh
python -B -X utf8 paper_ver1.0/核验/example.py
python -B -X utf8 verify.py --stdlib
```

The [example](paper_ver1.0/核验/example.py) counts characters by parity to reproduce the four fractions. The second command checks the [file hashes](paper_ver1.0/SHA256SUMS.txt), reruns the example and checks the visibility thresholds, finite bounds and exponents. Use `--checksums-only` to check the distribution alone.

For the additional density matrix tests, run the following in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -B -X utf8 verify.py
```

- [Numerical tests](paper_ver1.0/核验/矩阵对照.txt) include 15,552 small network matrices, 9,344 cases with irregular tables and complex records, and 65,536 fourth-order phase products. [Corollary 9 calculations](paper_ver1.0/核验/有限份数.py) use exact rational comparisons.
- [Lean 4.27.0](paper_ver1.0/核验/Sample.lean) and an [independent Nanoda replay](paper_ver1.0/核验/随稿重放.txt) cover three algebraic lemmas. The quantum and asymptotic arguments are mathematical proofs in the paper. See the [verification guide](paper_ver1.0/核验/核验说明.md) for the precise statements and optional tools.
- [Section 8](paper_ver1.0/论文.pdf#page=22) and the [AI-assisted technical review](paper_ver1.0/核验/独立审查.md) compare the argument with partial decoupling, quantum soft covering and existing sample bounds. The earlier [network manuscript](https://github.com/FcsVorfeed/path-independent-final-readings/tree/7592c4406ec6dee80a6ef07bf4f40908d9c89992/可达性如何限制相干性的可观测性_ver1.0) contains the original construction. This version retains the bounds of Eq. (17) and the scope stated in Appendix C.
