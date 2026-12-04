"""Scientific figure model shared by desktop, static export and CPU animation."""
from pathlib import Path
from dataclasses import replace
import math, json, shutil, subprocess, tempfile, os
import numpy as np
from .errors import ResourceLimit, ValidationError, DependencyUnavailable, StorageError, UnsupportedOperation
from .admission import RunSpec
from .reference import simulate, check_cancel, probabilities, trajectory, estimate, readonly
from .analysis import bloch, reduced_density, top_probabilities, entanglement_entropy, schmidt, expectation, entropy, purity
from .model import resolve

def figure(c,result,*,boundary=None,qubit=0,dark=True,camera=(24,35),wire_start=0,gate_start=0):
    try:
        from matplotlib.figure import Figure
        from matplotlib.patches import Rectangle, Circle
    except ImportError as e: raise DependencyUnavailable("install studio or video extra") from e
    state=result.statevector if result.statevector is not None else result.density
    return build_figure(c,state,result.probabilities,result.counts,result.semantics,
                        boundary=result.manifest["boundary"] if boundary is None else boundary,
                        qubit=qubit,dark=dark,camera=camera,wire_start=wire_start,gate_start=gate_start)

def build_figure(c,state,p,counts,semantics,*,boundary,qubit=0,dark=True,camera=(24,35),wire_start=0,gate_start=0):
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle, Circle
    bg="#0b1425" if dark else "#ffffff"; panel="#111f34" if dark else "#edf3fa"
    ink="#e4edf7" if dark else "#142235"; accent="#59d3ef" if dark else "#087d9a"
    orange="#f4b65d" if dark else "#9b5300"; grid="#344b65" if dark else "#bbc9d8"
    fig=Figure(figsize=(16,9),dpi=120,facecolor=bg,layout="constrained")
    unexecuted=state is None and p is None and not counts
    if unexecuted:
        circuit=fig.add_subplot();axes=(circuit,)
    else:
        gs=fig.add_gridspec(3,4,height_ratios=[1.35,1,1])
        circuit=fig.add_subplot(gs[0,:]);hist=fig.add_subplot(gs[1,0:2]);amp=fig.add_subplot(gs[2,0])
        density=fig.add_subplot(gs[2,1]);sphere=fig.add_subplot(gs[1:,2],projection="3d")
        correlations=fig.add_subplot(gs[1,3]);spectrum=fig.add_subplot(gs[2,3]);axes=(circuit,hist,amp,density,sphere,correlations,spectrum)
    for ax in axes:
        ax.set_facecolor(panel); ax.tick_params(colors=ink,labelsize=8); ax.title.set_color(ink)
        ax.xaxis.label.set_color(ink); ax.yaxis.label.set_color(ink)
        for sp in ax.spines.values(): sp.set_color(grid)
    fig.suptitle(f"{c.name}  |  boundary {boundary}/{len(c.operations)}  |  {semantics.replace('_',' ')}",
                 color=ink,fontsize=15,fontweight="bold")
    w0=max(0,min(wire_start,c.qubits-1)); w1=min(c.qubits,w0+8)
    start=max(0,min(gate_start,max(0,len(c.operations)-1))); end=min(len(c.operations),start+26)
    for q in range(w0,w1):
        circuit.hlines(q,-.4,max(1,end-start)+.3,color=grid,lw=1.2)
        circuit.text(-.5,q,f"q{q}",ha="right",va="center",color=ink,fontsize=9)
    for b in range(min(c.classical_bits,4)):
        y=w1+.4+b*.38
        circuit.hlines(y,-.4,max(1,end-start)+.3,color=grid,linestyles="dashed",lw=.8)
        circuit.text(-.5,y,f"c{b}",ha="right",va="center",color=ink,fontsize=7)
    for pos in range(start,end):
        op=c.operations[pos]; x=pos-start
        qs=[q for q in op.qubits if w0<=q<w1]
        if not qs: continue
        color=accent if pos<boundary else grid
        if len(op.qubits)>1:
            circuit.vlines(x,max(w0,min(op.qubits)),min(w1-1,max(op.qubits)),color=color,lw=1.6)
        for q in qs:
            index=op.qubits.index(q)
            if op.gate in ("cx","cz","cp","ccx") and index<len(op.qubits)-1:
                circuit.add_patch(Circle((x,q),.08,color=color,zorder=3))
            else:
                circuit.add_patch(Rectangle((x-.3,q-.22),.6,.44,facecolor=panel,edgecolor=color,lw=1.7,zorder=2))
                label="+" if op.gate in ("cx","ccx") else op.gate.upper() if op.gate else op.kind[0].upper()
                circuit.text(x,q,label,color=ink,ha="center",va="center",fontsize=7,zorder=3)
            if op.kind=="measure":
                b=op.cbits[index]
                if b<4:
                    y=w1+.4+b*.38
                    circuit.plot([x,x],[q,y],ls="--",color=orange,lw=1)
                    circuit.text(x+.08,y,f"c{b}",color=orange,fontsize=6)
        if op.condition: circuit.text(x,min(qs)-.32,f"c{op.condition[0]}={op.condition[1]}",color=orange,ha="center",fontsize=6)
    if start<=boundary<=end: circuit.axvline(boundary-start-.5,color=orange,lw=1.1,ls="--")
    circuit.set_xlim(-1,max(1,end-start)+.5)
    circuit.set_ylim(w1+.4+min(c.classical_bits,4)*.38,w0-.6)
    circuit.set_xticks(range(end-start),[str(i+1) for i in range(start,end)],fontsize=7)
    circuit.set_yticks([]); circuit.set_title(f"Ordered circuit • q{w0}–q{w1-1} • operations {start+1 if end else 0}–{end}",loc="left",fontsize=11)
    if unexecuted:return fig
    if p is None and state is not None: p=probabilities(state)
    if p is not None:
        top,residual=top_probabilities(p,16); ids=[i for i,_ in top]
        labels=[format(i,f"0{c.qubits}b") for i in ids]
        hist.bar(range(len(ids)),[v for _,v in top],color=accent,label="State Born probability")
        hist.set_xticks(range(len(ids)),labels,rotation=35,ha="right")
        hist.set_ylim(0,1.05); hist.set_ylabel("Probability")
        hist.set_title(f"Basis distribution • omitted mass {residual:.3g}",loc="left",fontsize=10)
        if state is not None and state.ndim==1:
            vals=state[ids]; x=np.arange(len(ids))
            amp.bar(x-.18,vals.real,.36,color=accent,label="Real")
            amp.bar(x+.18,vals.imag,.36,color=orange,label="Imag")
            amp.set_ylim(-1.05,1.05); amp.set_xticks(x,labels,rotation=55,ha="right")
            amp.legend(fontsize=7,labelcolor=ink,facecolor=panel)
            amp.set_title("Complex amplitudes",loc="left",fontsize=10)
        else:
            amp.set_title("Pure amplitudes unavailable",loc="left",fontsize=10)
    if counts:
        # Distinguish classical register labels from quantum basis labels.
        ax=hist.inset_axes([.57,.47,.41,.49]); ax.set_facecolor(panel)
        ordered=sorted(counts.items(),key=lambda z:(-z[1],z[0]))[:12]
        ax.bar(range(len(ordered)),[v for _,v in ordered],edgecolor=orange,facecolor="none")
        ax.set_xticks(range(len(ordered)),[k for k,_ in ordered],rotation=45,fontsize=6,color=ink)
        ax.tick_params(colors=ink,labelsize=6); ax.set_title(f"Classical counts • N={sum(counts.values())}",color=ink,fontsize=7)
    if state is not None:
        sub=[qubit] if c.qubits==1 else [qubit,(qubit+1)%c.qubits]
        rho=reduced_density(state,sub)
        d=len(rho);combined=np.concatenate((rho.real,np.full((d,1),np.nan),rho.imag),axis=1)
        img=density.imshow(combined,vmin=-1,vmax=1,cmap="RdBu_r")
        density.set_xticks([.5*(d-1),d+1+.5*(d-1)],["Re","Im"]);density.set_yticks(range(d))
        density.set_title(f"Reduced ρ • {sub}",loc="left",fontsize=10)
        fig.colorbar(img,ax=density,fraction=.04,pad=.03).ax.tick_params(colors=ink,labelsize=7)
        v=bloch(state,qubit)
        u=np.linspace(0,2*np.pi,36); t=np.linspace(0,np.pi,19)
        sphere.plot_wireframe(np.outer(np.cos(u),np.sin(t)),np.outer(np.sin(u),np.sin(t)),np.outer(np.ones(len(u)),np.cos(t)),rstride=3,cstride=3,color=grid,linewidth=.55,alpha=.7)
        sphere.quiver(0,0,0,*v,color=accent,linewidth=2,arrow_length_ratio=.12)
        sphere.scatter([0],[0],[0],color=orange,s=15)
        sphere.set(xlim=(-1,1),ylim=(-1,1),zlim=(-1,1),xlabel="X",ylabel="Y",zlabel="Z")
        sphere.zaxis.label.set_color(ink); sphere.set_box_aspect((1,1,1)); sphere.view_init(*camera)
        if c.qubits>=2:
            # Pair observables on the reduced two-qubit matrix avoid full-system materialization.
            gridvals=np.array([[expectation(rho,{0:x,1:y}) for y in "XYZ"] for x in "XYZ"])
            correlations.imshow(gridvals,cmap="RdBu_r",vmin=-1,vmax=1)
            correlations.set_xticks(range(3),list("XYZ"));correlations.set_yticks(range(3),list("XYZ"))
            for i,j in np.ndindex(3,3):correlations.text(j,i,f"{gridvals[i,j]:.2f}",ha="center",va="center",fontsize=7,color="#202020" if abs(gridvals[i,j])<.6 else "white")
            correlations.set(xlabel=f"q{sub[1]}",ylabel=f"q{sub[0]}");correlations.set_title("Pauli correlations",fontsize=10)
        else:correlations.text(.5,.5,"Two qubits required",ha="center",color=ink,transform=correlations.transAxes);correlations.set_axis_off()
        marginal_rho=reduced_density(state,[qubit])
        if state.ndim==1:
            weights=schmidt(state,[qubit])**2
            spectrum.bar(range(len(weights)),weights,color=accent);spectrum.set_ylim(0,1.05);spectrum.set_title(f"Schmidt weights • S={entanglement_entropy(state,[qubit]):.3g} bits",fontsize=8)
        else:
            spectrum.text(.05,.70,f"Marginal entropy: {entropy(marginal_rho):.3g} bits",color=ink,transform=spectrum.transAxes,fontsize=8)
            spectrum.text(.05,.48,f"Marginal purity: {purity(marginal_rho):.3g}",color=ink,transform=spectrum.transAxes,fontsize=8)
            spectrum.text(.05,.22,"Not an entanglement witness",color=orange,transform=spectrum.transAxes,fontsize=8);spectrum.set_axis_off()
        extra=""
        sphere.set_title(f"Reduced q{qubit}\n({v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f})",fontsize=9,color=ink)
    return fig

def save_figure(c,result,path,*,dark=True):
    path=Path(path)
    if path.exists(): raise StorageError("output exists")
    if path.suffix.lower() not in (".svg",".png"): raise ValidationError("expected SVG or PNG")
    fig=figure(c,result,dark=dark)
    fig.savefig(path,dpi=120,facecolor=fig.get_facecolor())
    return path

def animate(c,spec,path,*,fps=30,duration=6.,cancel=None,progress=None):
    if type(fps) is not int or not 1<=fps<=60 or not math.isfinite(duration) or not 0<duration<=120:
        raise ValidationError("video fps/duration")
    count=round(fps*duration)
    if count<1 or count>3600 or abs(count-fps*duration)>1e-9: raise ResourceLimit("integer frame count <=3600 required")
    ffmpeg=shutil.which("ffmpeg"); probe=shutil.which("ffprobe")
    if not ffmpeg or not probe: raise DependencyUnavailable("FFmpeg and ffprobe required")
    path=Path(path)
    if path.suffix.lower()!=".mp4" or path.exists(): raise StorageError("MP4 path must be new")
    side=path.with_suffix(".frames.json"); captions=path.with_suffix(".srt")
    if side.exists() or captions.exists(): raise StorageError("video sidecar exists")
    est=estimate(c,spec)
    if est.effective_mode=="trajectory": raise UnsupportedOperation("trajectory animation requires qualified branch playback")
    if len(c.operations)>200: raise ResourceLimit("animation operation cap 200")
    n=len(c.operations) if spec.boundary is None else spec.boundary
    if n and count<2:raise ValidationError("nonempty circuit animation needs at least two frames")
    boundaries=[min(n,int(i*(n+1)/count)) for i in range(count)]
    boundaries[-1]=n
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        tmp=Path(tmp); mapping=[]; last=None; frame=None
        output=tmp/"video.mp4"; err=tmp/"encoder.log"
        with err.open("wb") as error:
            proc=subprocess.Popen([ffmpeg,"-v","error","-f","rawvideo","-pix_fmt","rgba","-s","1920x1080","-r",str(fps),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=error)
            try:
                for i,b in enumerate(boundaries):
                    check_cancel(cancel)
                    if b!=last:
                        mode=spec.mode if b==n else ("density" if spec.mode=="density" else "statevector")
                        r=simulate(c,replace(spec,boundary=b,mode=mode))
                        f=figure(c,r,gate_start=max(0,b-13)); canvas=FigureCanvasAgg(f); canvas.draw()
                        frame=bytes(canvas.buffer_rgba()); last=b
                        snapshot=r.manifest["scientific_hash"]
                    proc.stdin.write(frame)
                    mapping.append({"frame":i,"video_seconds":i/fps,"boundary":b,"snapshot_hash":snapshot})
                    if progress: progress(i+1,count)
                proc.stdin.close()
                if proc.wait(timeout=60)!=0: raise StorageError("FFmpeg encode failed")
            except (BrokenPipeError,OSError) as e:
                raise StorageError(f"FFmpeg pipe failed: {e}") from e
            finally:
                if proc.poll() is None: proc.kill(); proc.wait()
                if proc.stdin and not proc.stdin.closed: proc.stdin.close()
        check_cancel(cancel)
        v=json.loads(subprocess.check_output([probe,"-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=width,height,nb_read_frames,duration","-of","json",str(output)],timeout=120))["streams"][0]
        if (v["width"],v["height"],int(v["nb_read_frames"]))!=(1920,1080,count):
            raise StorageError("decoded video dimensions or frame count mismatch")
        if abs(float(v["duration"])-count/fps)>max(.001,1/fps):raise StorageError("decoded video duration mismatch")
        def stamp(t):
            ms=round(t*1000); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
        blocks=[]; i=0
        while i<count:
            j=i+1
            while j<count and boundaries[j]==boundaries[i]: j+=1
            blocks.append(f"{len(blocks)+1}\n{stamp(i/fps)} --> {stamp(j/fps)}\nGate boundary {boundaries[i]} (not physical time)\n")
            i=j
        (tmp/"frames.json").write_text(json.dumps({"fps":fps,"frames":mapping,"decoded":v},indent=2),encoding="utf-8")
        (tmp/"captions.srt").write_text("\n".join(blocks),encoding="utf-8")
        # Same-filesystem exclusive publication; roll back only files created by us.
        published=[]
        try:
            for src,dst in ((tmp/"frames.json",side),(tmp/"captions.srt",captions),(output,path)):
                check_cancel(cancel);os.link(src,dst);published.append(dst)
        except BaseException:
            for dst in reversed(published):dst.unlink(missing_ok=True)
            raise
    return path
