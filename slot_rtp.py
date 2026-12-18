"""老虎機 RTP 分析：精確枚舉 + Monte Carlo 驗證 + 轉移矩陣範例
3 輪、每輪 20 格，押注 1 單位。"""
import itertools, random
from collections import Counter

# 每輪符號分布（20 格）
REEL = (["7"]*1 + ["BAR"]*2 + ["BELL"]*3 + ["CHERRY"]*4 + ["LEMON"]*5 + ["BLANK"]*5)
PAY = {("7","7","7"):200, ("BAR","BAR","BAR"):80, ("BELL","BELL","BELL"):25,
       ("CHERRY","CHERRY","CHERRY"):20, ("LEMON","LEMON","LEMON"):8}
ANY_CHERRY = 1   # 任一輪出現 CHERRY（未三連）賠 1

def payout(a,b,c):
    if (a,b,c) in PAY: return PAY[(a,b,c)]
    if "CHERRY" in (a,b,c): return ANY_CHERRY
    return 0

# 1) 精確枚舉 20^3 = 8000 種組合
total = hits = 0; ev = ev2 = 0.0; dist = Counter()
for combo in itertools.product(REEL, repeat=3):
    p = payout(*combo); total += 1; ev += p; ev2 += p*p
    hits += p > 0; dist[p] += 1
ev /= total; var = ev2/total - ev**2
print(f"精確 RTP = {ev:.4%}  命中率 = {hits/total:.2%}  標準差 = {var**0.5:.3f}  組合數 = {total}")
for p in sorted(dist, reverse=True):
    print(f"  賠付 {p:>3} : {dist[p]/total:.3%}")

# 2) Monte Carlo 驗證
random.seed(42); N = 1_000_000; s = h = 0
for _ in range(N):
    p = payout(random.choice(REEL), random.choice(REEL), random.choice(REEL))
    s += p; h += p > 0
print(f"Monte Carlo ({N:,} 次) RTP = {s/N:.4%}  命中率 = {h/N:.2%}")

# 3) 轉移矩陣：一般狀態 -> 免費遊戲狀態（每轉觸發率 1/100，免費遊戲平均 10 轉）
#    狀態 [一般, 免費]，P = [[0.99,0.01],[0.10,0.90]]，穩態分布 pi = pi P
import numpy as np
P = np.array([[0.99,0.01],[0.10,0.90]])
w, v = np.linalg.eig(P.T); pi = np.real(v[:, np.argmin(np.abs(w-1))]); pi /= pi.sum()
print(f"穩態分布：一般 {pi[0]:.2%}、免費遊戲 {pi[1]:.2%}")
