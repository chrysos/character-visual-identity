"""Texture diagnostics on a small luminance patch. No person identification."""
from math import hypot, sqrt, atan2, degrees
from statistics import median, pstdev, mean
from PIL import Image, ImageFilter


def diagnostico(im, caixa):
    x,y,w,h = caixa
    if min(w,h) < 32 or max(w,h) < 64:
        return None
    # Use the central 2:1 patch without stretching it or inventing resolution.
    a = min(w//2,h)
    left,top = x+(w-2*a)//2,y+(h-a)//2
    img = im.crop((left,top,left+2*a,top+a)).convert('L').resize((64,32),Image.Resampling.LANCZOS)
    low = img.filter(ImageFilter.GaussianBlur(1.5))
    p,q = img.load(),low.load()
    patches,angles,energy = [],[],[]
    for j in range(4):
        for i in range(8):
            tile = []
            u=v=e=0
            for b in range(j*8,j*8+8):
                for c in range(i*8,i*8+8):
                    tile.append(p[c,b]-q[c,b])
                    dx = p[min(63,c+1),b]-p[max(0,c-1),b]
                    dy = p[c,min(31,b+1)]-p[c,max(0,b-1)]
                    u += dx*dx-dy*dy
                    v += 2*dx*dy
                    e += dx*dx+dy*dy
            norm = hypot(u,v)
            angles.append((u/norm,v/norm) if norm>0.2*e and e>256 else None)
            rms = sqrt(sum(t*t for t in tile)/64)
            energy.append(rms)
            patches.append([t/(8*rms) for t in tile] if rms>=1 else None)
    # Exclude adjacent tiles. Use a median to avoid a single accidental match.
    sims = []
    for i,t in enumerate(patches):
        if t is None:
            continue
        matches = [sum(a*b for a,b in zip(t,s)) for j,s in enumerate(patches)
                   if s and max(abs(i//8-j//8),abs(i%8-j%8))>1]
        if matches:
            sims.append(max(matches))
    flow = [a for a in angles if a]
    if len(sims)<12:
        return None
    u,v = map(mean,zip(*flow)) if flow else (0,0)
    # Gradient normal rotated by 90 degrees. Axial direction, modulo 180.
    gaps=[]
    for horizontal in (True,False):
        for k in range(0,32 if horizontal else 64,3):
            line=[q[i,k] if horizontal else q[k,i] for i in range(64 if horizontal else 32)]
            peaks=[i for i in range(1,len(line)-1) if line[i-1]<line[i]>=line[i+1]]
            gaps.extend(b-a for a,b in zip(peaks,peaks[1:]))
    return {k:round(val,3) if val is not None else None for k,val in dict(
        repeticao=median(sims),direcao=(degrees(atan2(v,u))/2+90)%180 if len(flow)>=8 else None,
        alinhamento=hypot(u,v) if len(flow)>=8 else None,
        intervalos=pstdev(gaps)/mean(gaps) if len(gaps)>=8 else None,
        contraste=pstdev(energy)/mean(energy)).items()}
