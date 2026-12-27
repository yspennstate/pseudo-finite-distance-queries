# An infinite compact space on which finitely many noisy distance queries are optimal

[Paper (PDF)](paper/main.pdf)

Yitzchak Shmalo, December 2026. Zenodo: https://doi.org/10.5281/zenodo.24791731

Moran and Nesterova (Reconstruction and secrecy under approximate distance queries, arXiv:2511.06461, NeurIPS 2025)
study a game in which a reconstructor locates a hidden point of a metric space from answers to distance queries with
multiplicative error epsilon and additive error delta. A space is (epsilon,delta)-pseudo-finite if finitely many
queries already achieve the best possible error. They asked whether a totally bounded space that is
(epsilon,delta)-pseudo-finite for all epsilon, delta >= 0 must be finite. It need not be: the compact set
{0} u {2^-j : j >= 0} is, and the number of queries needed depends on epsilon but not on delta. A totally bounded
space is finite exactly when one number of queries works for all noise levels. Conversely, a totally bounded space
that is (epsilon,0)-pseudo-finite for one epsilon > 0 has an empty Cantor-Bendixson derived set of finite order, and
so is countable; {0} u {1/n : n >= 1} shows that countability alone is not enough. Section 8 gives a compact
ultrametric space with empty second derived set that is not (epsilon,0)-pseudo-finite, and shows that a positive
optimal error after T queries with additive error 0 forces a nested family of sets (an M-scheme) of depth T for
every M > 1 + epsilon.

Files:

- `paper/main.tex`, `paper/main.pdf`: the paper.
- `check_q11.py`: exact rational-arithmetic checks of the finite statements behind the proofs: the error profile of
  the dyadic example, the common legal replies, the dyadic counting bounds, the tree of Proposition 1.8, the counts
  of Proposition 1.9 and the ultrametric space of Proposition 8.1. With `--neg`, a negative control tightens the
  profile, the counting bounds, the upper bound of eq. (2), the leaf size and the number of points the responder
  keeps, and must report failures; the other checks have no control. It needs only the Python standard library.
- `checks_output.txt`: the output of `python check_q11.py`.
- `SHA256SUMS`: checksums of the files above.

To run: `python check_q11.py` (exit code 0, failures 0) and `python check_q11.py --neg` (exit code 1, 18019
failures), with Python 3.9 or later.
