"""Independent checks of Sections 2 and 3 of main.tex."""
import sympy as sp, numpy as np

ok = lambda name, cond: print(('OK   ' if cond else 'FAIL ') + name)

def cof(M):
    return [(-1)**i * M[:, [j for j in range(4) if j != i]].det() for i in range(4)]

# ---- Section 2: V defined by cofactors lies in the kernel of DF
a = sp.Matrix(3, 4, sp.symbols('a0:12'))
V = sp.Matrix(cof(a))
ok('DF * V = 0 (Laplace expansion)', sp.expand(a*V) == sp.zeros(3, 1))

# ---- Section 2: cyclic relabeling preserves the orientation (numerical, random rectangles on random lines)
rng = np.random.default_rng(1)
def Fnum(P):
    E = P[0]-P[1]+P[2]-P[3]; return np.array([E[0], E[1], (P[1]-P[0]) @ (P[3]-P[0])])
def DF(P, tang):
    h = 1e-7; J = np.zeros((3, 4))
    for i in range(4):
        Pp = [p.copy() for p in P]; Pp[i] = Pp[i] + h*tang[i]
        Pm = [p.copy() for p in P]; Pm[i] = Pm[i] - h*tang[i]
        J[:, i] = (Fnum(Pp) - Fnum(Pm))/(2*h)
    return J
def cofn(J): return np.array([(-1)**i*np.linalg.det(np.delete(J, i, axis=1)) for i in range(4)])
good = True
for trial in range(200):
    # random ccw rectangle, random tangent directions at its vertices
    p = rng.normal(size=2); u = rng.normal(size=2); hh = rng.uniform(0.2, 2)
    Ju = np.array([-u[1], u[0]])
    P = [p, p+u, p+u+hh*Ju, p+hh*Ju]
    tang = [rng.normal(size=2) for _ in range(4)]
    V0 = cofn(DF(P, tang))
    # relabel cyclically: new tuple (P1,P2,P3,P0) with the same tangents
    Pc = [P[1], P[2], P[3], P[0]]; tc = [tang[1], tang[2], tang[3], tang[0]]
    Vc = cofn(DF(Pc, tc))
    # V0 components indexed by old labels; new label j is old label j+1
    V0_in_new = np.array([V0[(j+1) % 4] for j in range(4)])
    # same physical tangent vector up to a positive factor?
    ratio = Vc @ V0_in_new / (np.linalg.norm(Vc)*np.linalg.norm(V0_in_new))
    if ratio < 0.999999: good = False
ok('cyclic relabeling gives the same oriented tangent (200 random cases)', good)

# rotation invariance of the orientation
good = True
for trial in range(100):
    p = rng.normal(size=2); u = rng.normal(size=2); hh = rng.uniform(0.2, 2)
    Ju = np.array([-u[1], u[0]]); P = [p, p+u, p+u+hh*Ju, p+hh*Ju]
    tang = [rng.normal(size=2) for _ in range(4)]
    th = rng.uniform(0, 2*np.pi); Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    V0 = cofn(DF(P, tang)); V1 = cofn(DF([Rm@x for x in P], [Rm@t for t in tang]))
    if V0 @ V1 / (np.linalg.norm(V0)*np.linalg.norm(V1)) < 0.999999: good = False
ok('plane rotation preserves the orientation (100 random cases)', good)

# ---- Section 3.1: two-corner kernel and distance expansion
ep, eq, al, be, ga, de, d = sp.symbols('eta_p eta_q alpha beta gamma delta d')
r = sp.symbols('r0:4')
P = [sp.Matrix([ep*r[0], al*r[0]]), sp.Matrix([ep*r[1], be*r[1]]),
     sp.Matrix([d + eq*r[2], ga*r[2]]), sp.Matrix([d + eq*r[3], de*r[3]])]
E = P[0]-P[1]+P[2]-P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
Fv = sp.Matrix([E[0], E[1], K]); DF0 = Fv.jacobian(r).subs({ri: 0 for ri in r})
c = [sp.expand(x).subs({ep**2: 1, eq**2: 1}) for x in cof(DF0)]
kp, kq = al - be, de - ga
ok('two-corner cofactor = -d eta_p eta_q (k_q,k_q,k_p,k_p)',
   all(sp.simplify(c[i] - (-d*ep*eq*w)) == 0 for i, w in enumerate([kq, kq, kp, kp])))
s_, t_, m_, n_ = sp.symbols('s t m n')
pp = sp.Matrix([ep*s_, m_*s_]); qq = sp.Matrix([d + eq*t_, n_*t_])
phi = (qq-pp).dot(qq-pp)/2 - d**2/2
ok('two-corner distance expansion', sp.expand(phi - (d*(eq*t_ - ep*s_) + ((eq*t_-ep*s_)**2 + (n_*t_-m_*s_)**2)/2)) == 0)

# ---- Section 3.2: corner and edge interior
eta, y2, y3, h = sp.symbols('eta y2 y3 h')
k = al - be
P = [sp.Matrix([eta*r[0], al*r[0]]), sp.Matrix([eta*r[1], be*r[1]]), sp.Matrix([d, y2]), sp.Matrix([d, y3])]
E = P[0]-P[1]+P[2]-P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
Fv = sp.Matrix([E[0], E[1], K])
br = {r[0]: h, r[1]: h, y2: be*h, y3: al*h}
ok('branch solves F = 0', sp.simplify(Fv.subs(br).subs(eta**2, 1)) == sp.zeros(3, 1))
Ksub = sp.expand(K.subs({r[0]: h, r[1]: h, y3: y2 + k*h}).subs(eta**2, 1))
ok('on E = 0, K = -k h (y3 - alpha h)', sp.expand(Ksub - (-k*h*(y2 + k*h - al*h))) == 0)
J = Fv.jacobian([r[0], r[1], y2, y3])
cc = [sp.factor(sp.expand(x.subs(br)).subs(eta**2, 1)) for x in cof(J)]
target = [eta*k*h*w for w in (1, 1, be, al)]
ok('corner-edge cofactor = eta k h (1,1,beta,alpha)', all(sp.simplify(cc[i] - target[i]) == 0 for i in range(4)))
print('      cofactors:', cc)
pp = sp.Matrix([eta*s_, m_*s_]); qq = sp.Matrix([d, sp.Symbol('y')])
phi = (qq-pp).dot(qq-pp)/2 - d**2/2
ok('corner-edge distance expansion', sp.expand(sp.expand(phi).subs(eta**2, 1) - (-d*eta*s_ + s_**2/2 + (sp.Symbol('y') - m_*s_)**2/2)) == 0)

# ---- Section 3, orientation signs: numerical check of the inward sign along the exact branch
# corner-edge: Omega = -kappa dr0^dr1^dy2^dy3, so V is proportional to -cof; inward tangent is (1,1,beta,alpha)
for etav in (-1, 1):
    vals = {eta: etav, al: 0.7, be: -0.4, h: 0.01, d: 1}
    Vv = [-float(x.subs(vals)) for x in cc]
    inward = [1, 1, -0.4, 0.7]
    sgn = np.sign(np.dot(Vv, inward))
    print(f'      eta={etav}: inward sign {sgn:+.0f}  (expected {-etav:+d})')
