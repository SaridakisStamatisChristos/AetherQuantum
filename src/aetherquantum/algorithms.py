"""Editable educational circuits, not precomputed result tables."""
from dataclasses import replace
from itertools import combinations
from math import pi, asin, sqrt
from .model import Circuit, Operation, integer, number, Parameter
from .errors import ValidationError, ResourceLimit
from . import analysis as analyze
from .reference import simulate, postselect
from .admission import RunSpec
import numpy as np

def bell():
    return Circuit.empty(2,2).h(0).cx(0,1)

def ghz(n=3):
    integer(n,1,24,"GHZ width")
    c=Circuit.empty(n,n).h(0)
    for i in range(1,n): c=c.cx(0,i)
    return c

def qft(c,qubits,inverse=False):
    qs=tuple(qubits); n=len(qs)
    if not qs or len(set(qs))!=n: raise ValidationError("QFT operand list")
    for q in qs: integer(q,0,c.qubits-1,"QFT operand")
    ops=[]
    for j in reversed(range(n)):
        ops.append(("h",(qs[j],),()))
        for k in reversed(range(j)):
            ops.append(("cp",(qs[k],qs[j]),(pi/(1<<(j-k)),)))
    for i in range(n//2): ops.append(("swap",(qs[i],qs[n-i-1]),()))
    if inverse:
        ops=[(name,q,tuple(-v for v in p)) for name,q,p in reversed(ops)]
    for name,q,p in ops: c=c.gate(name,q,*p)
    return c

def phase_estimation(phi=3/8,bits=3):
    integer(bits,1,12,"phase bits"); phi=number(phi,"phase")
    c=Circuit.empty(bits+1,bits).x(bits)
    for k in range(bits):
        c=c.h(k).gate("cp",(k,bits),2*pi*(phi%1)*(1<<k))
    return qft(c,range(bits),inverse=True).measure(range(bits),range(bits))

def phase_distribution(phi,bits):
    integer(bits,1,12,"phase bits"); phi=number(phi,"phase")
    n=1<<bits
    # Geometric series via stable sinc, reducing the phase difference modulo one.
    d=(phi%1-np.arange(n)/n+.5)%1-.5
    return (np.sinc(n*d)/np.sinc(d))**2

def multi_z(c,qs):
    """Phase polynomial: product of bits = signed sum of parity / 2^(m-1)."""
    qs=tuple(qs); m=len(qs)
    if not 1<=m<=6: raise ResourceLimit("educational controlled phase cap six")
    for k in range(1,m+1):
        for subset in combinations(qs,k):
            t=subset[-1]
            for q in subset[:-1]: c=c.cx(q,t)
            c=c.gate("p",(t,),pi*((-1)**(k-1))/(1<<(m-1)))
            for q in reversed(subset[:-1]): c=c.cx(q,t)
    return c

def grover(n=3,marked=(5,),iterations=None):
    integer(n,1,6,"Grover width")
    marked=tuple(marked); N=1<<n
    if not marked or len(set(marked))!=len(marked): raise ValidationError("unique nonempty marked set")
    for x in marked: integer(x,0,N-1,"marked basis")
    theta=asin(sqrt(len(marked)/N))
    r=max(0,int(np.floor(pi/(4*theta)))) if iterations is None else integer(iterations,0,100,"iterations")
    if len(marked)==N and iterations is None: r=0
    # Upper bound before expansion; builder validation cost is also bounded.
    if r*(len(marked)+1)*(2*n*(1<<n)+2*n)+n>10000:
        raise ResourceLimit("Grover expansion exceeds educational work cap")
    c=Circuit.empty(n,n)
    for q in range(n): c=c.h(q)
    for _ in range(r):
        for x in marked:
            zeros=[q for q in range(n) if not ((x>>q)&1)]
            for q in zeros: c=c.x(q)
            c=multi_z(c,range(n))
            for q in zeros: c=c.x(q)
        for q in range(n): c=c.h(q).x(q)
        c=multi_z(c,range(n))
        for q in range(n): c=c.x(q).h(q)
    return replace(c,global_phase_rad=r*pi).measure(range(n),range(n))

def bernstein_vazirani(n=3,mask=5):
    integer(n,1,12,"oracle width"); integer(mask,0,(1<<n)-1,"mask")
    c=Circuit.empty(n+1,n).x(n).h(n)
    for q in range(n): c=c.h(q)
    for q in range(n):
        if (mask>>q)&1: c=c.cx(q,n)
    for q in range(n): c=c.h(q)
    return c.measure(range(n),range(n))

def deutsch_jozsa(n=3,mask=5,constant=0):
    integer(constant,0,1,"constant")
    c=bernstein_vazirani(n,mask)
    if constant: c=replace(c,global_phase_rad=pi)
    return c

def superdense(bits=3):
    integer(bits,0,3,"message")
    c=bell()
    if bits&1: c=c.x(0)
    if bits&2: c=c.z(0)
    return c.cx(0,1).h(0).measure([0,1],[1,0])

def teleportation(theta=1.1,phi=.4):
    c=replace(Circuit.empty(3,2),parameters=(("theta",number(theta,"theta")),("phi",number(phi,"phi")))).ry(0,Parameter("theta")).gate("p",[0],Parameter("phi")).h(1).cx(1,2).cx(0,1).h(0)
    return c.measure([0,1],[0,1]).gate("x",[2],condition=(1,1)).gate("z",[2],condition=(0,1))

def chsh_circuit(a=0,b=0):
    integer(a,0,1,"Alice setting"); integer(b,0,1,"Bob setting")
    return bell().ry(0,-a*pi/2).ry(1,-(1-2*b)*pi/4)

def chsh():
    e=[analyze.expectation(simulate(chsh_circuit(a,b)).statevector,{0:"z",1:"z"}) for a,b in ((0,0),(0,1),(1,0),(1,1))]
    return e[0]+e[1]+e[2]-e[3]

def rotation():
    return replace(Circuit.empty(1,1),parameters=(("theta",0.),)).ry(0,Parameter("theta"))

def ramsey():
    return replace(Circuit.empty(1,1),parameters=(("theta",0.),)).h(0).rz(0,Parameter("theta")).h(0)
