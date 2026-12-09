"""Independent symbolic checks of the identities used in Section 5 of main.tex."""
import sympy as sp

def det2(a, b): return a[0]*b[1] - a[1]*b[0]
def J(w): return sp.Matrix([-w[1], w[0]])
def V2(n): x, y = sp.symbols(f'{n}x {n}y', real=True); return sp.Matrix([x, y])

ok = lambda name, cond: print(('OK   ' if cond else 'FAIL ') + name)

# ---- 5.2: endpoint derivatives of g_X(A,B) = det(X-A, B-A)
A, B, X, Y, Z, H = V2('A'), V2('B'), V2('X'), V2('Y'), V2('Z'), V2('H')
e = sp.symbols('e')
g = lambda X, A, B: det2(X - A, B - A)
dA = sp.diff(g(X, A + e*H, B), e).subs(e, 0)
dB = sp.diff(g(X, A, B + e*H), e).subs(e, 0)
ok('D_A g_X[H] = det(H, X-B)', sp.expand(dA - det2(H, X - B)) == 0)
ok('D_B g_X[H] = det(X-A, H)', sp.expand(dB - det2(X - A, H)) == 0)

def dirder(f, P, H):
    return sp.diff(f(P + e*H), e).subs(e, 0)

# item 1: same edge, vary A and B in direction J v, v = Y - X
v = Y - X
M = sp.Matrix([[dirder(lambda a: g(X, a, B), A, J(v)), dirder(lambda b: g(X, A, b), B, J(v))],
               [dirder(lambda a: g(Y, a, B), A, J(v)), dirder(lambda b: g(Y, A, b), B, J(v))]])
target = (v.dot(v)) * (B - A).dot(v)
# On incidence X, Y lie on line AB; check identity on that locus: X = A + s(B-A), Y = A + r(B-A)
s, r = sp.symbols('s r')
sub = {X[0]: A[0] + s*(B[0]-A[0]), X[1]: A[1] + s*(B[1]-A[1]), Y[0]: A[0] + r*(B[0]-A[0]), Y[1]: A[1] + r*(B[1]-A[1])}
ok('item 1 minor = |v|^2 (B-A).v on incidence (up to sign)',
   sp.simplify(sp.expand(M.det().subs(sub))**2 - sp.expand(target.subs(sub))**2) == 0)
print('      item 1 minor/target on incidence =', sp.simplify(M.det().subs(sub) / target.subs(sub)))

# item 2: disjoint edges (A,B) for X and (C,D) for Y, vary B by J(X-A), D by J(Y-C)
C, D = V2('C'), V2('D')
m11 = dirder(lambda b: g(X, A, b), B, J(X - A)); m22 = dirder(lambda d: g(Y, C, d), D, J(Y - C))
ok('item 2 diagonal = |X-A|^2, |Y-C|^2', sp.expand(m11 - (X-A).dot(X-A)) == 0 and sp.expand(m22 - (Y-C).dot(Y-C)) == 0)

# item 4: edges (A,Z),(Z,B), vary Z by J(X-A) and B by J(Y-Z)
gX = lambda z: g(X, A, z)            # X on (A,Z)
gY = lambda z, b: g(Y, z, b)         # Y on (Z,B)
M4 = sp.Matrix([[dirder(gX, Z, J(X - A)), 0],
                [dirder(lambda z: gY(z, B), Z, J(X - A)), dirder(lambda b: gY(Z, b), B, J(Y - Z))]])
ok('item 4 entries', sp.expand(M4[0, 0] - (X-A).dot(X-A)) == 0 and
   sp.expand(M4[1, 0] - (B - Y).dot(X - A)) == 0 and sp.expand(M4[1, 1] - (Y-Z).dot(Y-Z)) == 0)

# four-row table: unit square, F,G fixed; X between F and Z, Y between G and Z
R = [sp.Matrix([0, 0]), sp.Matrix([1, 0]), sp.Matrix([1, 1]), sp.Matrix([0, 1])]
rows = [((0, 1), (3, 2)), ((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 2), (3, 1))]
allok = True
for (f, gg), (x, y) in rows:
    Fp, Gp, Xp, Yp = R[f], R[gg], R[x], R[y]
    a, b = sp.symbols('a b')
    sol = sp.solve(list(Fp + a*(Xp - Fp) - (Gp + b*(Yp - Gp))), [a, b], dict=True)
    # X strictly between F and Z requires Z = F + a(X-F) with a > 1; similarly b > 1
    feasible = any(sv[a] > 1 and sv[b] > 1 for sv in sol)
    allok &= not feasible
    print(f'      F=R{f} G=R{gg} X=R{x} Y=R{y}: solutions {sol} feasible={feasible}')
ok('shared free endpoint with fixed outer endpoints is infeasible', allok)

# ---- 5.3: four distinct lines example
x0, x1, x2, x3 = sp.symbols('x0:4')
def conic(lines):
    P = [sp.Matrix([xi, m*xi + bb]) for xi, (m, bb) in zip((x0, x1, x2, x3), lines)]
    E = P[0] - P[1] + P[2] - P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
    sol = sp.solve(list(E), [x2, x3], dict=True)[0]
    return sp.expand(K.subs(sol))
q = conic([(0, 0), (1, 0), (2, 1), (3, 4)])
ok('example conic q', sp.expand(q - (3*x0**2 - 10*x0*x1 + 4*x1**2 + 3*x0 - 8*x1)) == 0)
Q = sp.Matrix([[q.coeff(x0, 2), q.coeff(x0, 1).coeff(x1, 1)/2, q.coeff(x0, 1).subs(x1, 0)/2],
               [q.coeff(x0, 1).coeff(x1, 1)/2, q.coeff(x1, 2), q.coeff(x1, 1).subs(x0, 0)/2],
               [q.coeff(x0, 1).subs(x1, 0)/2, q.coeff(x1, 1).subs(x0, 0)/2, q.subs({x0: 0, x1: 0})]])
ok('det Q = 3', Q.det() == 3)

# general four-line discriminant is a nonzero rational function
ms = sp.symbols('m0:4'); bs = sp.symbols('b0:4')
qg = conic(list(zip(ms, bs)))
qg = sp.together(qg)
num, den = sp.fraction(qg)
ok('denominator of reduced K is a power of (m2-m3)', sp.factor(den) in ((ms[2]-ms[3]), (ms[3]-ms[2]), sp.factor((ms[2]-ms[3])**2), sp.factor((ms[3]-ms[2])**2)) or sp.simplify(den/(ms[2]-ms[3])**sp.degree(den, ms[2])).is_constant())

# ---- 5.3 adjacent repetition minor
m2, m3, b2, b3 = sp.symbols('m2 m3 b2 b3')
P = [sp.Matrix([x0, 0]), sp.Matrix([x1, 0]), sp.Matrix([x2, m2*x2 + b2]), sp.Matrix([x3, m3*x3 + b3])]
E = P[0]-P[1]+P[2]-P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
Fv = sp.Matrix([E[0], E[1], K])
Jm = Fv.jacobian([x0, x1, x2])
ok('adjacent minor = m2 (x1-x0) on x3 = x0', sp.expand(Jm.det().subs(x3, x0) - m2*(x1 - x0)) == 0)

# ---- 5.3 opposite repetition minor
u0, u1, v0, v1, y, z = sp.symbols('u0 u1 v0 v1 y z')
P = [sp.Matrix([x0, 0]), sp.Matrix([u0 + u1*y, y]), sp.Matrix([x2, 0]), sp.Matrix([v0 + v1*z, z])]
E = P[0]-P[1]+P[2]-P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
Fv = sp.Matrix([E[0], E[1], K])
d = Fv.jacobian([x0, x2, z]).det()
x2sol = sp.solve(E[0], x2)[0]
ok('opposite minor = x2 - x0 on E_x = 0', sp.expand(d.subs(x2, x2sol) - (x2sol - x0)) == 0)

# ---- 5.4 stationary identity
c0, c1, z0, z1 = sp.symbols('c0 c1 z0 z1')
zeta = z0 + z1*y
p = sp.expand(c1**2*(zeta**2 + y**2) - (z1*zeta + y)**2)
p0, p2 = p.coeff(y, 0), p.coeff(y, 2)
ok('p0/z0^2 - p2/(1+z1^2) = 1', sp.simplify(p0/z0**2 - p2/(1 + z1**2) - 1) == 0)
print('      p0 =', sp.factor(p0), ' p2 =', sp.factor(p2))
# check that stationarity of c + s*sqrt(zeta^2+y^2) gives p = 0
sgn = sp.symbols('sgn')
xr = c0 + c1*y + sgn*sp.sqrt(zeta**2 + y**2)
der = sp.diff(xr, y)
# der = 0  <=> c1 = -sgn (z1 zeta + y)/sqrt(...)  => c1^2 (zeta^2+y^2) = (z1 zeta + y)^2
ok('derivative of repeated vertex', sp.simplify(der - (c1 + sgn*(z1*zeta + y)/sp.sqrt(zeta**2 + y**2))) == 0)
# repeated vertices at c +- sqrt(zeta^2 + y^2): diagonal of P1P3 has half-length sqrt(zeta^2+y^2)
P1 = sp.Matrix([c0 + c1*y + zeta, y]); P3 = sp.Matrix([c0 + c1*y - zeta, -y])
ok('half diagonal of P1P3', sp.simplify(((P1 - P3)/2).dot((P1 - P3)/2) - (zeta**2 + y**2)) == 0)

# ---- 5.4 four lines: leading coefficient
sv, t, lam, mu = sp.symbols('s t lambda mu')
A_, B_, u_, v_ = V2('a'), V2('b'), V2('u'), V2('v')
Xp = A_ + sv*u_; Yp = B_ + (lam*sv + mu)*v_
ok('leading coefficient of X.Y in s is lambda (u.v)', sp.expand(sp.expand(Xp.dot(Yp)).coeff(sv, 2) - lam*u_.dot(v_)) == 0)
nC = V2('n'); cC = sp.symbols('cC')
lin = sp.expand(nC.dot(A_ + B_ + sv*u_ + t*v_) - cC)
lam_expr = -lin.coeff(sv)/lin.coeff(t)
print('      lambda =', lam_expr, '(nonzero iff line C is parallel to neither A nor B)')

# ---- 5.5 face minor
a, tt, qq, dx, dy, cx, cy, Wx, Wy = sp.symbols('a t q d_x d_y c_x c_y W_x W_y')
P = [sp.Matrix([0, 0]), sp.Matrix([a, 0]), sp.Matrix([tt*dx, tt*dy]), sp.Matrix([Wx + qq*cx, Wy + qq*cy])]
E = P[0]-P[1]+P[2]-P[3]; K = (P[1]-P[0]).dot(P[3]-P[0])
Fv = sp.Matrix([E[0], E[1], K])
dd = Fv.jacobian([a, tt, qq]).det()
qsol = sp.solve(Wx + qq*cx, qq)[0]
ok('face minor = -a c_x d_y on P3x = 0', sp.simplify(dd.subs(qq, qsol) - (-a*cx*dy)) == 0)

# ---- dihedral invariance of the constraint system
Ps = [V2(f'P{i}') for i in range(4)]
def Fsys(P): E = P[0]-P[1]+P[2]-P[3]; return sp.Matrix([E[0], E[1], (P[1]-P[0]).dot(P[3]-P[0])])
refl = [Ps[0], Ps[3], Ps[2], Ps[1]]
ok('reflection (P0,P3,P2,P1) leaves F unchanged', sp.expand(Fsys(refl) - Fsys(Ps)) == sp.zeros(3, 1))
