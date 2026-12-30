# Mathematics

I saw this image floating online:
![Original portal thought experiment, showing two possible outcomes.](../pics/portal-1.jpg){.thought-experiment width=636 height=424}
and wanted to see what this would look like via a relatively rigorous approach,
so I decided to go through the maths and also build out a small applet that
showcases the different reference frames in play here.

Mainly, I wanted to prove to myself that this approach doesn't need to violate
any conservation laws (assuming we use 'realistic' portals, i.e. ones that are
massive). You can view the applet here:

- [Portal laboratory](/applets/portals/)

or proceed to the maths below.

## Problem and initial conditions {#setup}

![Initial positions and velocities.](/diagrams/setup.svg){.setup-diagram
alt="Initial laboratory state: the Orange portal moves down toward a stationary box; the Blue portal is at rest."}

A stationary box of rest mass $m$ lies beneath an Orange portal. The Orange portal
moves downward at speed $V$, and the corresponding Blue portal is initially at rest 
some horizontal distance away, facing upwards. Each portal has initial effective rest 
mass $M \gg m$. Both portals move freely under no forces.

Take upward as positive $y$, and let $t=0$ be the moment that the box moves between
the portals as measured within the laboratory. 
The model identifies entry and exit at this laboratory time.
Write $0^-$ for the limit just before passage and $0^+$ for the limit just after.
These labels identify the same incoming and outgoing states when their components
are expressed in another frame; they do not prescribe simultaneity in that frame.
The Orange and Blue frames below are fixed by the mouths' velocities at $0^-$.
The velocities $\mathbf v(t)$ in the laboratory frame just before passage are:

$$
\mathbf v_{\mathrm{Orange}}(0^-)=-V\hat{\mathbf y},\qquad
\mathbf v_{\mathrm{Blue}}(0^-)=\mathbf 0,\qquad
\mathbf v_{\mathrm{Box}}(0^-)=\mathbf 0.
$$

The Orange portal is directly above the box, and begins at a height $h>0$ above it
at $t=-T$, where $T=h/V$. Before passage, the positions $\mathbf r(t)$ satisfy:

$$
\mathbf r_{\mathrm{Orange}}(t)-\mathbf r_{\mathrm{Box}}(t)
=-Vt\hat{\mathbf y},\qquad -T\le t<0.
$$

At passage, $\mathbf r_{\mathrm{Box}}(0^-)=\mathbf r_{\mathrm{Orange}}(0^-)$ and
$\mathbf r_{\mathrm{Box}}(0^+)=\mathbf r_{\mathrm{Blue}}(0^+)$.

We also assume:

- The box is treated as a point object within the aperture.
- Gravitational acceleration is neglected to isolate the change caused by passage.
  The objects’ velocities therefore change only when the box passes through.

We seek the box’s outgoing velocity and the resulting changes in the portals.

## Boundary conditions at the portals {#model}

We assume the following boundary conditions:

1.  Orange faces downward and Blue faces upward.

2.  We require that the energy of the box is conserved when transferring between the portals.
    We compare the incoming and outgoing energies in the portals’ rest frames, using
    each portal’s velocity just before passage:

    $$
    E_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)
    =E_{\mathrm{Box}}^{[\mathrm{Orange}]}(0^-).
    $$

    The bracketed indices indicate which reference frame is used.

3.  Similarly, we require conservation of momentum between the same portal frames:

    $$
    \mathbf p_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)
    =\mathbf p_{\mathrm{Box}}^{[\mathrm{Orange}]}(0^-).
    $$

## Deriving the outgoing motion {#boosts}

Write a four-momentum as $\boldsymbol P(t)=(E(t)/c,\mathbf p(t))$, where $E$ is total energy ($\gamma m c^2$) and
$\mathbf p$ is three-momentum. Unless specified, quantities are measured in the laboratory. 
Initially the box has energy $mc^2$ and zero momentum.

A Lorentz boost into a frame moving at signed velocity $u$ along $\hat{\mathbf y}$ acts on the
longitudinal components as

$$
\begin{pmatrix}E^{[\mathrm{Frame}]}(t)/c\\p_y^{[\mathrm{Frame}]}(t)\end{pmatrix}
=\Lambda(u)
\begin{pmatrix}E^{[\mathrm{Lab}]}(t)/c\\p_y^{[\mathrm{Lab}]}(t)\end{pmatrix},
\qquad
\Lambda(u)=\frac{1}{\sqrt{1-u^2/c^2}}
\begin{pmatrix}1&-u/c\\-u/c&1\end{pmatrix}.
\tag{1}\label{eq:lorentz-boost}
$$

Here $t$ labels the state by laboratory time, including on the transformed side;
the boost changes its components, not its event or time label.

For the Orange frame, set $u=-V$ in equation $\eqref{eq:lorentz-boost}$.
Writing 

$$
\gamma=\frac{1}{\sqrt{1-\frac{V^2}{c^2}}},
$$

the incoming box therefore has

$$
E_{\mathrm{Box}}^{[\mathrm{Orange}]}(0^-)=\gamma mc^2,\qquad
\mathbf p_{\mathrm{Box}}^{[\mathrm{Orange}]}(0^-)=+\gamma mV\hat{\mathbf y}.
$$

Applying boundary conditions 2 and 3 gives

$$
E_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)=\gamma mc^2,\qquad
\mathbf p_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)=+\gamma mV\hat{\mathbf y}.
$$

The Blue frame defined at $0^-$ corresponds to the laboratory frame, so we set $u=0$ in
equation $\eqref{eq:lorentz-boost}$. This Lorentz transformation has the matrix

$$
\Lambda(0)=\begin{pmatrix}1&0\\0&1\end{pmatrix} = I.
$$

The outgoing energy and momentum in the Blue frame are therefore also the laboratory
values. From $E(t)=\gamma(t)mc^2$ and $\mathbf p(t)=\gamma(t)m\mathbf v(t)$, we have
$E(t)\mathbf v(t)=c^2\mathbf p(t)$. Thus the box’s outgoing laboratory velocity is

$$
\mathbf v_{\mathrm{Box}}^{[\mathrm{Lab}]}(0^+)
=\frac{c^2\mathbf p_{\mathrm{Box}}^{[\mathrm{Lab}]}(0^+)}{E_{\mathrm{Box}}^{[\mathrm{Lab}]}(0^+)}
=\frac{c^2\mathbf p_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)}{E_{\mathrm{Box}}^{[\mathrm{Blue}]}(0^+)}
=+V\hat{\mathbf y}.
$$

Thus the box emerges upward at speed $V$ under boundary conditions 2 and 3.

![The frame transformations used in the solution.](/diagrams/frames.svg){.frames-diagram
alt="Derived box four-momenta: boost the initial laboratory state into the Orange frame, apply boundary conditions 2 and 3, then use the Lorentz transformation at zero relative velocity to return from Blue to the laboratory."}

## Four-momentum conservation {#ledger}

The initial portal four-momenta, together with the box’s incoming and now-derived
outgoing four-momenta, are

$$
\begin{aligned}
  \boldsymbol P_{\mathrm{Orange}}(0^-)&=(\gamma Mc,-\gamma MV\hat{\mathbf y}),&
  \boldsymbol P_{\mathrm{Blue}}(0^-)&=(Mc,\mathbf 0),\\
  \boldsymbol P_{\mathrm{Box}}(0^-)&=(mc,\mathbf 0),&
  \boldsymbol P_{\mathrm{Box}}(0^+)&=(\gamma mc,+\gamma mV\hat{\mathbf y}).
\end{aligned}
$$

Include the energy and momentum stored in
each portal’s field in its four-momentum, and assume the box is the only transfer at
either mouth. Before-and-after conservation at Orange and Blue gives

$$
\begin{aligned}
  \boldsymbol P_{\mathrm{Orange}}(0^-)+\boldsymbol P_{\mathrm{Box}}(0^-)
    &=\boldsymbol P_{\mathrm{Orange}}(0^+),\\
  \boldsymbol P_{\mathrm{Blue}}(0^-)
    &=\boldsymbol P_{\mathrm{Blue}}(0^+)+\boldsymbol P_{\mathrm{Box}}(0^+).
\end{aligned}
$$

Solving for the final portal four-momenta gives

$$
\begin{aligned}
  \boldsymbol P_{\mathrm{Orange}}(0^+)
    &=\boldsymbol P_{\mathrm{Orange}}(0^-)+\boldsymbol P_{\mathrm{Box}}(0^-)\\
    &=\bigl((\gamma M+m)c,-\gamma MV\hat{\mathbf y}\bigr),\\[6pt]
  \boldsymbol P_{\mathrm{Blue}}(0^+)
    &=\boldsymbol P_{\mathrm{Blue}}(0^-)-\boldsymbol P_{\mathrm{Box}}(0^+)\\
    &=\bigl((M-\gamma m)c,-\gamma mV\hat{\mathbf y}\bigr).
\end{aligned}
$$

Consequently,

$$
\begin{aligned}
&\boldsymbol P_{\mathrm{Orange}}(0^+)+\boldsymbol P_{\mathrm{Blue}}(0^+)+\boldsymbol P_{\mathrm{Box}}(0^+)\\
&\qquad=\boldsymbol P_{\mathrm{Orange}}(0^-)+\boldsymbol P_{\mathrm{Blue}}(0^-)+\boldsymbol P_{\mathrm{Box}}(0^-).
\end{aligned}
$$

The Orange mouth’s three-momentum stays constant because the incoming box has zero Lab
momentum (meanwhile, the mass and speed change). 
The Blue mouth gains downward momentum equal and opposite to the outgoing
box’s upward momentum.

## Mouth masses and recoil {#masses}

For an object of rest mass $m_{\mathrm{Object}}$, the energy-momentum invariant is

$$
E(t)^2-c^2\|\mathbf p(t)\|^2=m_{\mathrm{Object}}(t)^2c^4.
$$

Applying this to the final mouth four-momenta yields

$$
\begin{aligned}
  M_{\mathrm{Orange}}(0^+)&=\sqrt{M^2+m^2+2\gamma Mm},\\
  M_{\mathrm{Blue}}(0^+)&=\sqrt{M^2+m^2-2\gamma Mm}.
\end{aligned}
$$

Using $\mathbf v(t)=c^2\mathbf p(t)/E(t)$, their final Lab velocities are

$$
\mathbf v_{\mathrm{Orange}}(0^+)=-\frac{\gamma MV}{\gamma M+m}\hat{\mathbf y},\qquad
\mathbf v_{\mathrm{Blue}}(0^+)=-\frac{\gamma mV}{M-\gamma m}\hat{\mathbf y}.
$$

For $t<0$, each velocity retains its $0^-$ value; for $t>0$, it retains its
$0^+$ value. The momenta and effective rest masses are likewise constant on
each side of the crossing.

The Orange mouth slows as it gains effective rest mass. The Blue mouth loses effective
rest mass and recoils downward. Enforcing that the blue portal must have positive energy and
positive final rest mass, we get:

$$
M>m\left(\gamma+\sqrt{\gamma^2-1}\right).
$$

Writing $\Delta M_{\mathrm{Object}}=M_{\mathrm{Object}}(0^+)-M$, the first-order mass changes for $M\gg\gamma m$ are

$$
\Delta M_{\mathrm{Orange}}\simeq+\gamma m,\qquad
\Delta M_{\mathrm{Blue}}\simeq-\gamma m.
$$

## Energy {#energy}

For each object, write $\Delta E=E(0^+)-E(0^-)$ and
$\Delta K=K(0^+)-K(0^-)$.

Since the box starts at rest, its kinetic-energy change is

$$
\Delta K_{\mathrm{Box}}=(\gamma-1)mc^2
\simeq\frac12mV^2\qquad(V\ll c).
$$

For each mouth, kinetic energy is total energy minus its current rest energy. The
changes are therefore

$$
\begin{aligned}
  \Delta K_{\mathrm{Orange}}&=mc^2-\Delta M_{\mathrm{Orange}}c^2,\\
  \Delta K_{\mathrm{Blue}}&=-\gamma mc^2-\Delta M_{\mathrm{Blue}}c^2.
\end{aligned}
$$

Including the change in mouth rest energy closes the energy balance:

$$
\Delta K_{\mathrm{Box}}+\Delta K_{\mathrm{Orange}}+\Delta K_{\mathrm{Blue}}
+(\Delta M_{\mathrm{Orange}}+\Delta M_{\mathrm{Blue}})c^2=0.
$$

The combined total-energy change of the mouths is exactly

$$
\Delta E_{\mathrm{Orange}}+\Delta E_{\mathrm{Blue}}
=mc^2-\gamma mc^2=-\Delta K_{\mathrm{Box}}.
$$

To first order in $m/M$ at fixed $V$, the mouth rest-energy changes cancel and the
Orange mouth’s kinetic-energy loss supplies the box’s gain. 

In the laboratory frame, the box’s kinetic-energy gain is balanced by a decrease
in the portals’ combined total energy. Orange loses kinetic energy, Blue gains
recoil kinetic energy, and the effective rest-mass changes complete the balance.
