/* Transfer scorer of score.py (issue #24). No state, no randomness.
 *
 * A draw is 67 element currents in units of one nominal cell: 63 unary
 * elements in turn-on order, then binary bits 0..3. Output p at code c holds
 * unary elements 0..(c>>4)-1 and the set bits of c&15; output n holds the
 * rest. J_side(k) is that side's current with k cells selected (k = c for p,
 * k = 1023 - c for n), times divider[k] = 1 / (1 + 50 k / Z_u).
 */
#include <math.h>

#define CODES 1024
#define ELEMS 67

/* stats: max INL (signed, largest magnitude), max DNL, min DNL */
static int grade(const double *s, const double *divider, double *stats)
{
    double j[CODES];
    for (int k = 0; k < CODES; k++) {
        j[k] = s[k] * divider[k];
        if (!isfinite(j[k]))
            return 1;
    }
    double span = j[CODES - 1] - j[0];
    if (!(isfinite(span) && span > 0))
        return 1;
    double per_lsb = (CODES - 1) / span;
    double hi = 0, lo = 0, dhi = -1e300, dlo = 1e300, prev = 0;
    for (int k = 0; k < CODES; k++) {
        double y = (j[k] - j[0]) * per_lsb;
        double inl = y - k;
        hi = inl > hi ? inl : hi;
        lo = inl < lo ? inl : lo;
        if (k) {
            double dnl = y - prev - 1;
            dhi = dnl > dhi ? dnl : dhi;
            dlo = dnl < dlo ? dnl : dlo;
        }
        prev = y;
    }
    stats[0] = hi >= -lo ? hi : lo;
    stats[1] = dhi;
    stats[2] = dlo;
    return 0;
}

/* S(k) of both sides for one draw. */
static void sums(const double *e, double *sp, double *sn)
{
    double cum[64], bin[16], total;
    cum[0] = 0;
    for (int u = 0; u < 63; u++)
        cum[u + 1] = cum[u] + e[u];
    for (int b = 0; b < 16; b++) {
        bin[b] = 0;
        for (int i = 0; i < 4; i++)
            if (b >> i & 1)
                bin[b] += e[63 + i];
    }
    total = cum[63] + bin[15];
    for (int c = 0; c < CODES; c++) {
        sp[c] = cum[c >> 4] + bin[c & 15];
        sn[CODES - 1 - c] = total - sp[c];
    }
}

/* elements: n x 67. dividers: nz x 1024. out: nz x n x 6 doubles, the three
 * statistics of output p and then of output n. Returns nonzero, leaving out
 * unusable, if any output cannot be graded. */
int score(int n, const double *elements, int nz, const double *dividers,
           double *out)
{
    double sp[CODES], sn[CODES];
    for (int d = 0; d < n; d++) {
        sums(elements + (long)d * ELEMS, sp, sn);
        for (int z = 0; z < nz; z++) {
            double *o = out + ((long)z * n + d) * 6;
            if (grade(sp, dividers + (long)z * CODES, o) ||
                grade(sn, dividers + (long)z * CODES, o + 3))
                return 1;
        }
    }
    return 0;
}
