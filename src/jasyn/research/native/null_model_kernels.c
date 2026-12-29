/*
 * Zero-dependency C11 kernels for Stage 6 Closure Null-Model Completion:
 *   - NM-01: Directed degree-preserving rewiring (Maslov-Sneppen)
 *   - NM-03: Bipartite degree-preserving rewiring (author <-> community)
 *
 * Uses exact uint64 open-addressing hash sets for O(1) edge lookup and
 * deterministic splitmix64 + xoshiro256** PRNG seeded per chain.
 * Compiled via: gcc -O3 -shared -fPIC null_model_kernels.c -o null_model_kernels.dll
 */

#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif

/* --- Deterministic PRNG (splitmix64 seed expansion -> xoshiro256**) --- */
typedef struct {
    uint64_t s[4];
} rng_state_t;

static inline uint64_t splitmix64(uint64_t *x) {
    uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static inline void rng_seed(rng_state_t *st, uint64_t seed) {
    uint64_t x = seed;
    st->s[0] = splitmix64(&x);
    st->s[1] = splitmix64(&x);
    st->s[2] = splitmix64(&x);
    st->s[3] = splitmix64(&x);
}

static inline uint64_t rotl(const uint64_t x, int k) {
    return (x << k) | (x >> (64 - k));
}

static inline uint64_t rng_next(rng_state_t *st) {
    const uint64_t result = rotl(st->s[1] * 5, 7) * 9;
    const uint64_t t = st->s[1] << 17;
    st->s[2] ^= st->s[0];
    st->s[3] ^= st->s[1];
    st->s[1] ^= st->s[2];
    st->s[0] ^= st->s[3];
    st->s[2] ^= t;
    st->s[3] = rotl(st->s[3], 45);
    return result;
}

static inline uint32_t rng_bound(rng_state_t *st, uint32_t bound) {
    return (uint32_t)((rng_next(st) >> 16) % (uint64_t)bound);
}

/* --- Open-addressing hash set for packed 64-bit keys (key+1 stored; 0=empty, ~0=tombstone) --- */
#define HT_EMPTY UINT64_MAX
#define HT_TOMB  (UINT64_MAX - 1ULL)

typedef struct {
    uint64_t *keys;
    size_t mask;
    size_t count;
} hashset_t;

static inline uint64_t hash64(uint64_t k) {
    k ^= k >> 33;
    k *= 0xff51afd7ed558ccdULL;
    k ^= k >> 33;
    k *= 0xc4ceb9fe1a85ec53ULL;
    k ^= k >> 33;
    return k;
}

static int hs_init(hashset_t *hs, size_t expected) {
    size_t cap = 16;
    while (cap < expected * 3) cap <<= 1;
    hs->keys = (uint64_t *)malloc(cap * sizeof(uint64_t));
    if (!hs->keys) return -1;
    for (size_t i = 0; i < cap; i++) hs->keys[i] = HT_EMPTY;
    hs->mask = cap - 1;
    hs->count = 0;
    return 0;
}

static void hs_free(hashset_t *hs) {
    free(hs->keys);
    hs->keys = NULL;
    hs->mask = 0;
    hs->count = 0;
}

static inline int hs_contains(const hashset_t *hs, uint64_t key) {
    size_t idx = (size_t)(hash64(key) & hs->mask);
    for (;;) {
        uint64_t cur = hs->keys[idx];
        if (cur == key) return 1;
        if (cur == HT_EMPTY) return 0;
        idx = (idx + 1) & hs->mask;
    }
}

static inline int hs_insert(hashset_t *hs, uint64_t key) {
    size_t idx = (size_t)(hash64(key) & hs->mask);
    size_t first_tomb = SIZE_MAX;
    for (;;) {
        uint64_t cur = hs->keys[idx];
        if (cur == key) return 0;
        if (cur == HT_EMPTY) {
            size_t pos = (first_tomb != SIZE_MAX) ? first_tomb : idx;
            hs->keys[pos] = key;
            hs->count++;
            return 1;
        }
        if (cur == HT_TOMB && first_tomb == SIZE_MAX) first_tomb = idx;
        idx = (idx + 1) & hs->mask;
    }
}

static inline int hs_remove(hashset_t *hs, uint64_t key) {
    size_t idx = (size_t)(hash64(key) & hs->mask);
    for (;;) {
        uint64_t cur = hs->keys[idx];
        if (cur == key) {
            hs->keys[idx] = HT_TOMB;
            hs->count--;
            return 1;
        }
        if (cur == HT_EMPTY) return 0;
        idx = (idx + 1) & hs->mask;
    }
}

static inline void hs_rebuild(hashset_t *hs, const uint32_t *u_arr, const uint32_t *v_arr, uint32_t n, int shift) {
    size_t cap = hs->mask + 1;
    for (size_t i = 0; i < cap; i++) hs->keys[i] = HT_EMPTY;
    hs->count = 0;
    for (uint32_t i = 0; i < n; i++) {
        uint64_t k = (((uint64_t)u_arr[i]) << shift) | (uint64_t)v_arr[i];
        hs_insert(hs, k);
    }
}

/*
 * NM-01 Single Rewire (for reference-equivalence testing against Python).
 * Rewrites out_u, out_v in place from in_u, in_v. Returns 0 on success.
 */
EXPORT int nm01_single_rewire(
    const uint32_t *in_u,
    const uint32_t *in_v,
    uint32_t n_edges,
    int shift,
    uint64_t swaps,
    uint64_t seed,
    uint32_t *out_u,
    uint32_t *out_v,
    uint64_t *out_accepted,
    uint64_t *out_rejected,
    double *out_changed_frac
) {
    if (n_edges < 2) return -1;
    memcpy(out_u, in_u, n_edges * sizeof(uint32_t));
    memcpy(out_v, in_v, n_edges * sizeof(uint32_t));

    hashset_t orig_hs, work_hs;
    if (hs_init(&orig_hs, n_edges) != 0) return -2;
    if (hs_init(&work_hs, n_edges) != 0) { hs_free(&orig_hs); return -2; }
    for (uint32_t i = 0; i < n_edges; i++) {
        uint64_t k = (((uint64_t)in_u[i]) << shift) | (uint64_t)in_v[i];
        hs_insert(&orig_hs, k);
        hs_insert(&work_hs, k);
    }

    rng_state_t rng;
    rng_seed(&rng, seed);
    uint64_t accepted = 0, rejected = 0;
    uint64_t max_attempts = swaps * 6ULL;
    if (max_attempts < 200ULL) max_attempts = 200ULL;

    while (accepted < swaps && (accepted + rejected) < max_attempts) {
        uint32_t i = rng_bound(&rng, n_edges);
        uint32_t j = rng_bound(&rng, n_edges);
        if (i == j) { rejected++; continue; }
        uint32_t u = out_u[i], v = out_v[i];
        uint32_t x = out_u[j], y = out_v[j];
        if (u == y || x == v) { rejected++; continue; }
        uint64_t k1 = (((uint64_t)u) << shift) | (uint64_t)y;
        uint64_t k2 = (((uint64_t)x) << shift) | (uint64_t)v;
        if (k1 == k2 || hs_contains(&work_hs, k1) || hs_contains(&work_hs, k2)) {
            rejected++;
            continue;
        }
        hs_remove(&work_hs, (((uint64_t)u) << shift) | (uint64_t)v);
        hs_remove(&work_hs, (((uint64_t)x) << shift) | (uint64_t)y);
        hs_insert(&work_hs, k1);
        hs_insert(&work_hs, k2);
        out_v[i] = y;
        out_v[j] = v;
        accepted++;
    }

    uint64_t overlap = 0;
    for (uint32_t i = 0; i < n_edges; i++) {
        uint64_t k = (((uint64_t)out_u[i]) << shift) | (uint64_t)out_v[i];
        if (hs_contains(&orig_hs, k)) overlap++;
    }
    *out_accepted = accepted;
    *out_rejected = rejected;
    *out_changed_frac = 1.0 - ((double)overlap / (double)(2ULL * n_edges - overlap));
    hs_free(&orig_hs);
    hs_free(&work_hs);
    return 0;
}

/*
 * NM-01 Markov-chain retention batch for one monthly transition (m -> m+1).
 * Runs one independent chain initialized from (cur_u, cur_v), performs burn_swaps,
 * then n_samples steps each separated by thin_swaps, recording retained count vs
 * next_month hash set and changed_fraction vs original month.
 * Rebuilds tombstone-free hash table every rebuild_every samples to preserve O(1) lookup.
 */
EXPORT int nm01_chain_retention_batch(
    const uint32_t *cur_u,
    const uint32_t *cur_v,
    uint32_t n_cur,
    const uint32_t *next_u,
    const uint32_t *next_v,
    uint32_t n_next,
    int shift,
    uint64_t burn_swaps,
    uint64_t thin_swaps,
    uint32_t n_samples,
    uint64_t seed,
    uint32_t *out_retained,
    double *out_changed_frac,
    uint64_t *out_accepted,
    uint64_t *out_rejected
) {
    if (n_cur < 2 || n_samples == 0) return -1;
    uint32_t *wl_u = (uint32_t *)malloc(n_cur * sizeof(uint32_t));
    uint32_t *wl_v = (uint32_t *)malloc(n_cur * sizeof(uint32_t));
    if (!wl_u || !wl_v) { free(wl_u); free(wl_v); return -2; }
    memcpy(wl_u, cur_u, n_cur * sizeof(uint32_t));
    memcpy(wl_v, cur_v, n_cur * sizeof(uint32_t));

    hashset_t orig_hs, work_hs, next_hs;
    if (hs_init(&orig_hs, n_cur) != 0 || hs_init(&work_hs, n_cur) != 0 || hs_init(&next_hs, n_next + 4) != 0) {
        free(wl_u); free(wl_v); hs_free(&orig_hs); hs_free(&work_hs); hs_free(&next_hs);
        return -2;
    }
    for (uint32_t i = 0; i < n_cur; i++) {
        uint64_t k = (((uint64_t)cur_u[i]) << shift) | (uint64_t)cur_v[i];
        hs_insert(&orig_hs, k);
        hs_insert(&work_hs, k);
    }
    for (uint32_t i = 0; i < n_next; i++) {
        uint64_t k = (((uint64_t)next_u[i]) << shift) | (uint64_t)next_v[i];
        hs_insert(&next_hs, k);
    }

    rng_state_t rng;
    rng_seed(&rng, seed);
    uint64_t total_acc = 0, total_rej = 0;
    uint64_t ops_since_rebuild = 0;
    uint64_t rebuild_thresh = (uint64_t)n_cur;
    if (rebuild_thresh < 20000ULL) rebuild_thresh = 20000ULL;

    /* Burn-in */
    uint64_t acc = 0, rej = 0;
    uint64_t max_att = burn_swaps * 6ULL;
    while (acc < burn_swaps && (acc + rej) < max_att) {
        uint32_t i = rng_bound(&rng, n_cur);
        uint32_t j = rng_bound(&rng, n_cur);
        if (i == j) { rej++; continue; }
        uint32_t u = wl_u[i], v = wl_v[i], x = wl_u[j], y = wl_v[j];
        if (u == y || x == v) { rej++; continue; }
        uint64_t k1 = (((uint64_t)u) << shift) | (uint64_t)y;
        uint64_t k2 = (((uint64_t)x) << shift) | (uint64_t)v;
        if (k1 == k2 || hs_contains(&work_hs, k1) || hs_contains(&work_hs, k2)) { rej++; continue; }
        hs_remove(&work_hs, (((uint64_t)u) << shift) | (uint64_t)v);
        hs_remove(&work_hs, (((uint64_t)x) << shift) | (uint64_t)y);
        hs_insert(&work_hs, k1);
        hs_insert(&work_hs, k2);
        wl_v[i] = y;
        wl_v[j] = v;
        acc++;
        if (++ops_since_rebuild >= rebuild_thresh) {
            hs_rebuild(&work_hs, wl_u, wl_v, n_cur, shift);
            ops_since_rebuild = 0;
        }
    }
    total_acc += acc;
    total_rej += rej;

    /* Sampling */
    for (uint32_t s = 0; s < n_samples; s++) {
        acc = 0; rej = 0;
        max_att = thin_swaps * 6ULL;
        while (acc < thin_swaps && (acc + rej) < max_att) {
            uint32_t i = rng_bound(&rng, n_cur);
            uint32_t j = rng_bound(&rng, n_cur);
            if (i == j) { rej++; continue; }
            uint32_t u = wl_u[i], v = wl_v[i], x = wl_u[j], y = wl_v[j];
            if (u == y || x == v) { rej++; continue; }
            uint64_t k1 = (((uint64_t)u) << shift) | (uint64_t)y;
            uint64_t k2 = (((uint64_t)x) << shift) | (uint64_t)v;
            if (k1 == k2 || hs_contains(&work_hs, k1) || hs_contains(&work_hs, k2)) { rej++; continue; }
            hs_remove(&work_hs, (((uint64_t)u) << shift) | (uint64_t)v);
            hs_remove(&work_hs, (((uint64_t)x) << shift) | (uint64_t)y);
            hs_insert(&work_hs, k1);
            hs_insert(&work_hs, k2);
            wl_v[i] = y;
            wl_v[j] = v;
            acc++;
            if (++ops_since_rebuild >= rebuild_thresh) {
                hs_rebuild(&work_hs, wl_u, wl_v, n_cur, shift);
                ops_since_rebuild = 0;
            }
        }
        total_acc += acc;
        total_rej += rej;

        uint32_t ret = 0;
        uint64_t overlap = 0;
        for (uint32_t i = 0; i < n_cur; i++) {
            uint64_t k = (((uint64_t)wl_u[i]) << shift) | (uint64_t)wl_v[i];
            if (hs_contains(&next_hs, k)) ret++;
            if (hs_contains(&orig_hs, k)) overlap++;
        }
        out_retained[s] = ret;
        out_changed_frac[s] = 1.0 - ((double)overlap / (double)(2ULL * n_cur - overlap));
    }

    *out_accepted = total_acc;
    *out_rejected = total_rej;
    free(wl_u); free(wl_v);
    hs_free(&orig_hs); hs_free(&work_hs); hs_free(&next_hs);
    return 0;
}

/*
 * NM-03 Bipartite Markov-chain batch: preserves exact per-author community degree
 * and per-community author count. Uses CSR offset array (auth_pos_off, auth_pos_idx)
 * for O(n_authors + n_mapped) primary community draw & cross-community count.
 */
EXPORT int nm03_chain_cross_share_batch(
    const uint32_t *in_a,
    const uint32_t *in_c,
    uint32_t n_bip,
    uint32_t n_authors,
    const uint32_t *auth_pos_off,
    const uint32_t *auth_pos_idx,
    const uint32_t *map_u,
    const uint32_t *map_v,
    uint32_t n_mapped,
    int shift,
    uint64_t burn_swaps,
    uint64_t thin_swaps,
    uint32_t n_samples,
    uint64_t seed,
    double *out_shares,
    double *out_changed_frac,
    uint64_t *out_accepted,
    uint64_t *out_rejected
) {
    if (n_bip < 2 || n_samples == 0 || n_mapped == 0) return -1;
    uint32_t *wl_a = (uint32_t *)malloc(n_bip * sizeof(uint32_t));
    uint32_t *wl_c = (uint32_t *)malloc(n_bip * sizeof(uint32_t));
    uint32_t *rand_comm = (uint32_t *)malloc(n_authors * sizeof(uint32_t));
    if (!wl_a || !wl_c || !rand_comm) {
        free(wl_a); free(wl_c); free(rand_comm); return -2;
    }
    memcpy(wl_a, in_a, n_bip * sizeof(uint32_t));
    memcpy(wl_c, in_c, n_bip * sizeof(uint32_t));

    hashset_t orig_hs, work_hs;
    if (hs_init(&orig_hs, n_bip) != 0 || hs_init(&work_hs, n_bip) != 0) {
        free(wl_a); free(wl_c); free(rand_comm);
        hs_free(&orig_hs); hs_free(&work_hs);
        return -2;
    }
    for (uint32_t i = 0; i < n_bip; i++) {
        uint64_t k = (((uint64_t)in_a[i]) << shift) | (uint64_t)in_c[i];
        hs_insert(&orig_hs, k);
        hs_insert(&work_hs, k);
    }

    rng_state_t rng;
    rng_seed(&rng, seed);
    uint64_t total_acc = 0, total_rej = 0;
    uint64_t ops_since_rebuild = 0;
    uint64_t rebuild_thresh = (uint64_t)n_bip;
    if (rebuild_thresh < 20000ULL) rebuild_thresh = 20000ULL;

    /* Burn-in */
    uint64_t acc = 0, rej = 0;
    uint64_t max_att = burn_swaps * 6ULL;
    while (acc < burn_swaps && (acc + rej) < max_att) {
        uint32_t i = rng_bound(&rng, n_bip);
        uint32_t j = rng_bound(&rng, n_bip);
        if (i == j) { rej++; continue; }
        uint32_t a1 = wl_a[i], c1 = wl_c[i], a2 = wl_a[j], c2 = wl_c[j];
        if (a1 == a2 || c1 == c2) { rej++; continue; }
        uint64_t k1 = (((uint64_t)a1) << shift) | (uint64_t)c2;
        uint64_t k2 = (((uint64_t)a2) << shift) | (uint64_t)c1;
        if (hs_contains(&work_hs, k1) || hs_contains(&work_hs, k2)) { rej++; continue; }
        hs_remove(&work_hs, (((uint64_t)a1) << shift) | (uint64_t)c1);
        hs_remove(&work_hs, (((uint64_t)a2) << shift) | (uint64_t)c2);
        hs_insert(&work_hs, k1);
        hs_insert(&work_hs, k2);
        wl_c[i] = c2;
        wl_c[j] = c1;
        acc++;
        if (++ops_since_rebuild >= rebuild_thresh) {
            hs_rebuild(&work_hs, wl_a, wl_c, n_bip, shift);
            ops_since_rebuild = 0;
        }
    }
    total_acc += acc;
    total_rej += rej;

    /* Sampling */
    for (uint32_t s = 0; s < n_samples; s++) {
        acc = 0; rej = 0;
        max_att = thin_swaps * 6ULL;
        while (acc < thin_swaps && (acc + rej) < max_att) {
            uint32_t i = rng_bound(&rng, n_bip);
            uint32_t j = rng_bound(&rng, n_bip);
            if (i == j) { rej++; continue; }
            uint32_t a1 = wl_a[i], c1 = wl_c[i], a2 = wl_a[j], c2 = wl_c[j];
            if (a1 == a2 || c1 == c2) { rej++; continue; }
            uint64_t k1 = (((uint64_t)a1) << shift) | (uint64_t)c2;
            uint64_t k2 = (((uint64_t)a2) << shift) | (uint64_t)c1;
            if (hs_contains(&work_hs, k1) || hs_contains(&work_hs, k2)) { rej++; continue; }
            hs_remove(&work_hs, (((uint64_t)a1) << shift) | (uint64_t)c1);
            hs_remove(&work_hs, (((uint64_t)a2) << shift) | (uint64_t)c2);
            hs_insert(&work_hs, k1);
            hs_insert(&work_hs, k2);
            wl_c[i] = c2;
            wl_c[j] = c1;
            acc++;
            if (++ops_since_rebuild >= rebuild_thresh) {
                hs_rebuild(&work_hs, wl_a, wl_c, n_bip, shift);
                ops_since_rebuild = 0;
            }
        }
        total_acc += acc;
        total_rej += rej;

        for (uint32_t a = 0; a < n_authors; a++) {
            uint32_t lo = auth_pos_off[a];
            uint32_t hi = auth_pos_off[a + 1];
            uint32_t deg = hi - lo;
            if (deg == 1) {
                rand_comm[a] = wl_c[auth_pos_idx[lo]];
            } else if (deg > 1) {
                uint32_t pick = lo + rng_bound(&rng, deg);
                rand_comm[a] = wl_c[auth_pos_idx[pick]];
            } else {
                rand_comm[a] = UINT32_MAX;
            }
        }

        uint32_t cross = 0;
        for (uint32_t k = 0; k < n_mapped; k++) {
            if (rand_comm[map_u[k]] != rand_comm[map_v[k]]) cross++;
        }
        out_shares[s] = (double)cross / (double)n_mapped;

        uint64_t overlap = 0;
        for (uint32_t i = 0; i < n_bip; i++) {
            uint64_t k = (((uint64_t)wl_a[i]) << shift) | (uint64_t)wl_c[i];
            if (hs_contains(&orig_hs, k)) overlap++;
        }
        out_changed_frac[s] = 1.0 - ((double)overlap / (double)(2ULL * n_bip - overlap));
    }

    *out_accepted = total_acc;
    *out_rejected = total_rej;
    free(wl_a); free(wl_c); free(rand_comm);
    hs_free(&orig_hs); hs_free(&work_hs);
    return 0;
}
