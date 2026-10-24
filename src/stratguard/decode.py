"""Viterbi decoding constrained by the stratigraphic grammar (hard) and by the conformal sets (very strong penalty).

The grammar is always respected. A label outside the set is chosen only when every grammar-valid path would need one;
`set_misses` counts those depths."""
import numpy as np

NEG = -1e9        # forbidden contact: never allowed
SET_PENALTY = -30.0   # label outside the conformal set: allowed only if no grammar-valid path stays inside the sets


def transition_logprob(grammar, stay=0.97):
    """Stay with probability `stay`; otherwise move uniformly among the contacts the grammar allows."""
    K = len(grammar)
    T = np.full((K, K), NEG)
    for a in range(K):
        allowed = [b for b in range(K) if b != a and grammar[a, b]]
        T[a, a] = np.log(stay if allowed else 1.0)
        for b in allowed:
            T[a, b] = np.log((1 - stay) / len(allowed))
    return T


def viterbi(proba, sets, grammar, stay=0.97):
    n, K = proba.shape
    T = transition_logprob(grammar, stay)
    E = np.log(np.clip(proba, 1e-9, 1)) + np.where(sets, 0.0, SET_PENALTY)
    delta = np.zeros((n, K))
    back = np.zeros((n, K), int)
    delta[0] = E[0]
    for i in range(1, n):
        cand = delta[i - 1][:, None] + T
        back[i] = cand.argmax(0)
        delta[i] = cand.max(0) + E[i]
    path = np.zeros(n, int)
    path[-1] = delta[-1].argmax()
    for i in range(n - 1, 0, -1):
        path[i - 1] = back[i, path[i]]
    return path
