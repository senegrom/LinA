"""R471 probe 4: sanity-check the hand-rolled hypergeom_sf against scipy-free
reference values + edge cases. Throwaway."""
import sys, math
sys.stdout.reconfigure(encoding="utf-8")

def log_choose(n, k):
    if k < 0 or k > n: return float("-inf")
    return (math.lgamma(n+1) - math.lgamma(k+1) - math.lgamma(n-k+1))

def hypergeom_sf(k, N, K, n):
    if k <= 0: return 1.0
    lo = max(0, n - (N - K)); hi = min(K, n)
    if k > hi: return 0.0
    logden = log_choose(N, n)
    terms = [log_choose(K, x) + log_choose(N-K, n-x) - logden
             for x in range(int(max(k, lo)), int(hi)+1)]
    m = max(terms)
    return math.exp(m + math.log(sum(math.exp(tt-m) for tt in terms)))

def hypergeom_pmf(x, N, K, n):
    return math.exp(log_choose(K,x)+log_choose(N-K,n-x)-log_choose(N,n))

# Check 1: full distribution sums to 1
N,K,n = 224,4,4
total = sum(hypergeom_pmf(x,N,K,n) for x in range(0, min(K,n)+1))
print(f"PMF sum over support (N={N},K={K},n={n}): {total:.10f} (should be 1.0)")

# Check 2: SF(k=1) == 1 - PMF(0)
sf1 = hypergeom_sf(1,N,K,n); p0 = hypergeom_pmf(0,N,K,n)
print(f"SF(>=1)={sf1:.6f}  1-PMF(0)={1-p0:.6f}  match={abs(sf1-(1-p0))<1e-9}")

# Check 3: the DI-NA-U / *306-TU AROM case (k=2 of n=4 docs, K=4 AROM, N=224)
p = hypergeom_sf(2,224,4,4)
print(f"AROM case SF(>=2 | N=224,K=4,n=4) = {p:.3e} (report shows 1.42e-3)")

# Check 4: known textbook value -- urn N=50,K=5,n=10, P(X>=2)
# reference (computed): P(X>=2) for Hypergeom(50,5,10)
p2 = hypergeom_sf(2,50,5,10)
ref = sum(hypergeom_pmf(x,50,5,10) for x in range(2, min(5,10)+1))
print(f"Textbook Hypergeom(50,5,10) P(X>=2): sf={p2:.6f}  direct={ref:.6f}")

# Check 5: SF(k) where k exceeds max possible -> 0
print(f"SF(>=5 | N=224,K=4,n=4) = {hypergeom_sf(5,224,4,4)} (should be 0; K=4)")
