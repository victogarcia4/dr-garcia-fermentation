import os
import sys
import json
import time
import subprocess
import functools
import imageio_ffmpeg
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
from models import *
os.chdir(Path(__file__).resolve().parent)
sc = json.loads(Path('cache/scenes.json').read_text())
preview = 'render' not in sys.argv
W = 960 if preview and 'bench' not in sys.argv else 1920
H = W*9//16
fps = 24
gl.init(W, H)
mit = mito()
env = environment()
rod = microbe(True)
oval = microbe(False)
pumps = [pump(c, j) for j, c in enumerate(['5096b4', 'a27bad', '4bac98'])]
bilayer = lipids()
iso = enzyme('1U0F', '588bbb')
ldh = enzyme('1I0Z', '59b4b7')
adh = enzyme('4W6Z', 'a78cae')


def step(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def drawgroup(group, *args):
    for o in group:
        o.draw(*args)


def atom(p, r, c, g=0):
    if r > .001:
        atoms.append([*p, r, *c, g])


def co2(pos, s, t):
    atom(pos, s, gold)
    for m in [-1, 1]:
        atom(pos+gl.rot(t*.5, 0, t)@np.array([m*s*1.55, 0, 0]), s*.87, red)


def atp(pos, s, t, n=3):
    R = gl.rot(t, .5*t, .22)
    for i in range(n):
        atom(pos+R@np.array([s*(1.55*i-.24), s*.32*(-1)**i, 0]), s, color("b899ff"), .44)
    for i in range(9):
        atom(pos+R@np.array([s*(-2.46+1.05*cos(.7*i)), s*sin(.7*i), .08*cos(1.7*i)]), .72*s, mint)


def yeast(p, s, t, angle):
    R = gl.rot(.18*sin(t*.3), .22*cos(t*.31), angle)
    drawgroup(oval, p, s, R)
    drawgroup(oval, p+R@np.array([1.57*s, .16*s, 0]), s*(.52+.032*sin(t*.27)), R@gl.rot(-.59, .15, .12))


def field(t):
    for i in range(14):
        p = np.array([10.1*sin(i*5.31+t*.025), 5.4*cos(i*3.88+t*.034), -5.1-5.3*(i % 4)/4])
        if i % 3 == 0:
            yeast(p, 1.27, t+i, t*.047+i)
        else:
            drawgroup(rod, p, .51+.19*(i % 3), gl.rot(.32*i, .12*t, .46*i+.038*t))


def nad(p, t, full=1, size=1):
    R = gl.rot(.29*sin(t), .23*cos(t), .16*sin(t))
    for i in range(14):
        a = i*pi/7
        atom(p+R@np.array([.56*cos(a), .52*sin(a), .17*sin(3*a)])*size, .194*size, blue)
    atom(p+np.array([0, 0, .15]), .29*size*full, mint, 1)


def metabolite(p, n, t, s=.51, reduction=0):
    # Carbon skeleton with a white hydrogen marker after reduction.
    R = gl.rot(.32*sin(t*.82), .36*cos(t), .18*sin(t*.59))
    for i in range(n):
        atom(p+R@np.array([(i-(n-1)*.5)*s*1.58, (-1)**i*.15, 0]), s, gold, .1)
    if reduction:
        atom(p+R@np.array([.07, -s*1.22, .17]), s*.55*reduction, white)


def frame(t):
    global atoms
    atoms = []
    k = next((i for i, c in enumerate(sc) if t < c['end']), 8)
    c = sc[min(k, 7)]
    u = t-c['start']
    v = u/(c['end']-c['start'])
    line = sum(t >= l[0] for l in c['lines'][1:])

    def cue(i, start=0, end=1):
        x, y, _ = c['lines'][i]
        return step(((t-x)/(y-x)-start)/(end-start))
    gl.begin()
    dark = 0
    if k < 8:
        drift(t)
        if k in (0, 7):
            field(t)
        else:
            drawgroup(env, (.4*sin(t*.25), .38*cos(t*.28), 0), 1, gl.rot(.08*sin(t*.18), .07*cos(t*.25)))
    if k == 0:
        dark = .91
        yeast(np.array([3.01+.23*sin(u*.42), .69+.18*sin(u*.5), .11]), 1.57+.16*v, u, .54+.11*sin(.26*u))
        for i in range(2):
            drawgroup(rod, (1.82+i*3.25+.23*cos(u*.52+i), -1.83+.46*i+.19*sin(u*.44+i),
                      1.16), .62, gl.rot(.16*u, .051*u, .39-.74*i+.21*cos(u*.3)))
    elif k == 1:
        for i in range(4):
            iso.draw((6.8*(-1)**i, 2.9*(-1)**(i//2), -2.43), .069, gl.rot(.18*u, i, .4*i))
        spread = cue(1, .19, .93)
        for i in range(6):
            j = 1 if i >= 3 else -1
            b = pi/3*i
            p = np.array([1.42*cos(b), 1.42*sin(b), .35*cos(3*b)])
            target = np.array([(i % 3-1)*.96+2.13*j, .21*(-1)**i, .1*sin(u+i)])
            atom(gl.rot(.28*sin(.53*u), .22*cos(.31*u), .11*sin(.39*u)) @
                 (p*(1-spread)+target*spread), .76-.19*spread, gold, .07)
        q = cue(2, 0, .49)
        g = cue(2, .33, .87)
        for j in [-1, 1]:
            if 0 < q < 1:
                atp(np.array([j*(4.1-2*q), 2.4-1.95*q, 1]), .23*sin(pi*q), .24*u)
            for side in [-1, 1]:
                atp(np.array([2.31*j+1.14*side, -1.89*g+.14*sin(u+j), .91]), .203*g, sin(u*.46)*.54)
            if t > c['lines'][3][0]:
                r = cue(3, .22, .86)
                p = np.array([j*2.4, 1.98+.09*cos(u), .82])
                nad(p, u, r, .88*cue(3, 0, .22))
                if 0 < r < 1:
                    atom(p+[0, -1.96*(1-r), .17], .15, mint, 1)
    elif k == 2:
        drawgroup(mit, (0, .05, -.4), .94+.14*v, gl.rot(-.27+.42*v, -.22+.23*v, .14-.17*v))
        for i in range(4):
            q = ((u/4)+i*.25) % 1
            if line == 1:
                atom([-3.95+7.6*q, .55*sin(9*q), 1.02], .14, mint, 1)
        if line == 1:
            r = cue(1, .52, .95)
            for j in [-1, 1]:
                p = np.array([3.91+j*(.28+.54*r), .2-1.14*r, 1.53])
                atom(p, .34, red)
                for l in [-1, 1]:
                    atom(p+[l*.31, -.28, 0], .228*r, white)
        if line >= 2:
            for i in range(8):
                p = np.array([(i-3.5)*1.63, 1.46*sin(u*.6+i*.9), 1.29])
                atp(p, .194*cue(2, 0, .53), i+.51*u)
    elif k == 3:
        for i in [-1, 1]:
            ldh.draw((i*6.67, .44, -3.24), .078, gl.rot(i*u*.19, .12*u, i*2))
        r = cue(2, .14, .87)
        a = .13*sin(u*.79)
        p = np.array([-2.83+.31*sin(.6*u), a, .52])
        q = np.array([2.43+.22*cos(.76*u), -a, .48])
        nad(p, u, 1-step(r*5), 2.11)
        metabolite(q, 3, u, .7, step(5*r-4))
        if 0 < r < 1:
            atom(p*(1-r)+q*r+[0, 1.33*sin(pi*r), .43], .34, mint, 1)
    elif k in (4, 5):
        lac = k == 4
        z = cue(1, -.08, .26)
        if z < 1:
            for i in [-1, 1]:
                p = np.array([i*(2.39+7*z), .32*i, -3*z])
                if lac:
                    drawgroup(rod, p, 1.17, gl.rot(i*u*.26, .11*u, .87+i*.31+.1*u))
                else:
                    yeast(p, 1.34, u, .76*i+.14*sin(u))
        if z > 0:
            enzyme_obj = ldh if lac else adh
            for j in [-1, 1]:
                p = np.array([j*2.66, .04+.11*sin(.64*u+j), 1.1])
                enzyme_obj.draw((j*(4.99+4*(1-z)), .63, -3.25), .062, gl.rot(j*u*.22, .31*j))
                drop = 0 if lac else cue(1, .26, .81)
                r = cue(1 if lac else 2, .36, .87)
                for i in range(3):
                    if i == 2 and not lac:
                        q = p+np.array([j*(.83+1.62*drop), -.13+1.62*drop+.24*sin(u)*drop, 0])
                        co2(q, (.53-.216*drop)*z, u*.67)
                    else:
                        q = p+np.array([j*(i-1+drop*.5)*.83, (-1)**i*.15, .025*sin(u+i)])
                        atom(q, .54*z, gold, .08)
                if r > 0:
                    atom(p+[0, -.72, .13], .29*r, white)
                start = cue(1 if lac else 2, .04, .28)
                org = p+np.array([-.38*j, 1.78+.12*cos(.58*u), 0])
                nad(org, u+j, 1-step(5*r), start*.79)
                if r > 0 and r < 1:
                    atom(org*(1-r)+p*r+[0, 0, .55], .166, mint, 1)
    elif k == 6:
        z = cue(0, .38, 1)
        if z < 1:
            drawgroup(rod, (0, 0, -.45), 1.6+2.82*z, gl.rot(.19*u, .13*u, .3-.23*z))
        if z > 0:
            y = -7*(1-z)
            bilayer.draw((0, y, 0), 1, gl.rot(.06*sin(u*.53), .03))
            for i, obj in enumerate(pumps):
                x = -4.68+i*3.52
                obj.draw((x, y, .76), .95, gl.rot(.19*u+.53*i))
                r = (u*.51+i*.44) % 1
                atom([x+.14*sin(7*r), y-1.9+3.89*r, 2.19], .11*sin(pi*r), gold, .96)
            for j in range(4):
                f = (u*.23+j*.25) % 1
                atom([-5.38+9.76*f, y+.24*sin(12*f), 2.58], .17, mint, 1)
            if line >= 2:
                p = np.array([4.87, y+.16*sin(u), 1.78])
                atom(p, .34, blue)
                for i in range(3):
                    a = i*2*pi/3+.2*u
                    atom(p+[.56*cos(a), .56*sin(a), .01], .28, red)
    elif k == 7:
        for i in [-1, 1]:
            p = np.array([3.63*i, -.72+.13*sin(.56*u+i), .5])
            if i < 0:
                drawgroup(rod, (-3.62, 1.15, -.22), .69, gl.rot(.15*u, .17*u, .24))
            else:
                yeast(np.array([3.21, 1.12, 0]), .91, u, .58)
            for side in [-1, 1]:
                pos = p+np.array([1.097*side, .055, 0])
                metabolite(pos+np.array([-.37*(i > 0), 0, 0]), 3 if i < 0 else 2, u, .32, 1)
                if i > 0:
                    co2(pos+[.62, .02, .04], .197, .4*sin(.54*u))
            atp(np.array([i*.76, -.35, .6]), .17, sin(u*.32))
    gl.show(atoms)
    label(k, line)
    fade = step(min(u, c['end']-t)/.35) if k < 8 else step(min(t-c['end'], c['end']+4-t)/.48)
    return gl.end(0, .68, fade, dark)


last = None


def label(k, line):
    global last
    if last == (k, line):
        return
    last = k, line
    im = Image.new('RGBA', (1920, 1080))
    d = ImageDraw.Draw(im)

    def txt(x, y, s, size=46, col='#ffffff', bold=True, anchor='lm'):
        f = ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf', size)
        d.text((x+2, y+3), s, font=f, fill='#071827', anchor=anchor, stroke_width=3, stroke_fill='#071827')
        d.text((x, y), s, font=f, fill=col, anchor=anchor)

    def tag(x, y, s, col='#ffffff', size=34):
        f = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', size)
        width = d.textlength(s, font=f)+44
        d.rounded_rectangle((x-width/2, y-33, x+width/2, y+33), 14, '#071827ed')
        txt(x, y-2, s, size, col, True, 'mm')
    teal = '#83f6de'
    tan = '#ffd288'
    if k == 8:
        im.paste('#05233e', (0, 0, 1920, 1080))
        logo = Image.open('../app/assets/lsc-north-harris.png').convert('RGBA')
        logo.thumbnail((290, 220))
        d.rectangle((960-logo.width//2-52, 108, 960+logo.width//2+52, 212+logo.height), 'white')
        im.alpha_composite(logo, (960-logo.width//2, 160))
        pic = ImageOps.fit(Image.open(
            '../app/assets/author-victor-garcia.png').convert('RGB'), (230, 230), centering=(.5, .25))
        mask = Image.new('L', pic.size)
        ImageDraw.Draw(mask).ellipse((0, 0, 229, 229), 255)
        d.ellipse((285, 490, 531, 736), '#C7EAFB')
        im.paste(pic, (293, 498), mask)
        txt(590, 498, 'CREATED BY', 30, tan)
        txt(590, 574, 'Dr. Victor Garcia Martinez, MSN-FNP, RN', 50)
        txt(590, 651, 'Associate Professor', 41, teal, False)
        txt(590, 710, 'Lone Star College-North Harris', 41, 'white', False)
        txt(960, 926, 'Narration   /   Kokoro · af_heart       •       Molecular models   /   RCSB PDB',
            31, '#C7EAFB', False, 'mm')
    elif k == 0:
        d.rectangle((108, 329, 196, 336), teal)
        txt(108, 391, 'CELLULAR METABOLISM', 34, teal)
        txt(102, 511, 'Fermentation', 106)
        txt(108, 633, 'Lactic acid and alcohol', 49, tan, False)
        if line == 2:
            txt(109, 750, 'Follow the carbon and electrons', 36, 'white', False)
    else:
        txt(84, 77, f'0{k+1}   /   '+sc[k]['loc'].upper(), 30, teal)
        txt(80, 148, sc[k]['title'], 61)
        info = [
            [],
            ['Glucose   •   6 carbons', '2 pyruvates   •   3 carbons each',
                '4 ATP made   −   2 invested   =   2 net ATP', '2 NAD⁺ accept electrons   →   2 NADH'],
            ['Human cell   /   mitochondrion', 'Oxygen accepts electrons and forms water',
                'Proton flow powers ATP synthase', 'About 30–32 ATP per glucose   •   human cell'],
            ['NADH carries electrons', 'Glycolysis needs NAD⁺',
                'NADH donates electrons   →   NAD⁺ is restored', 'Recycled NAD⁺ lets glycolysis continue'],
            ['Homolactic fermentation   •   yogurt bacteria', 'Pyruvate + NADH + H⁺   →   lactate + NAD⁺',
                '2 lactate   •   6 carbons retained   •   no CO₂', 'Muscle can form lactate even with oxygen present'],
            ['Baker’s yeast   •   Saccharomyces cerevisiae',
                'Pyruvate (3C)   →   acetaldehyde (2C) + CO₂', 'Acetaldehyde + NADH + H⁺   →   ethanol + NAD⁺', '2 ethanol + 2 CO₂   •   carbon dioxide makes dough rise'],
            ['Without oxygen, some bacteria still respire', 'A membrane chain transfers electrons',
                'Nitrate can act as the final electron acceptor', 'ATP yield varies with the pathway'],
            ['Both examples   /   2 net ATP per glucose from glycolysis', 'All six carbons accounted for in each pathway',
                'A species may use more than one pathway', 'Which molecule accepts the electrons?']
        ][k][line]
        tag(960, 857, info, tan, 37)
        if k == 1:
            tag(1624, 108, 'Gold sphere  =  carbon', tan, 31)
        if k == 3:
            tag(596, 244, 'NADH' if line < 3 else 'NAD⁺', teal)
            tag(1246, 244, 'Pyruvate' if line < 3 else 'Lactate', tan)
        if k in [4, 5] and line >= 1:
            if k == 4:
                tag(1596, 98, 'Lactate dehydrogenase', teal, 30)
            if k == 5 and line >= 2:
                tag(1596, 98, 'Alcohol dehydrogenase', teal, 30)
            if k == 5 and line >= 2:
                tag(1619, 228, 'CO₂', tan, 30)
            if (k == 4 and line >= 2) or (k == 5 and line == 3):
                for x in (621, 1299):
                    tag(x, 714, 'Lactate  •  3C' if k == 4 else 'Ethanol  •  2C', size=31)
        if k == 6 and line >= 1:
            tag(296, 748, 'Cytoplasm', size=31)
            tag(1560, 99, 'Electron flow   →', teal)
            if line >= 2:
                tag(1600, 333, 'Nitrate  •  NO₃⁻', tan, 31)
        if k == 7:
            tag(515, 740, '2 lactate', teal)
            tag(1405, 740, '2 ethanol + 2 CO₂', tan)
            tag(960, 416, '2 net ATP', size=33)

    if W != 1920:
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    gl.overlay.write(im.tobytes())


def still(t):
    im = Image.frombytes('RGBA', (W, H), frame(t)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
    im.save(f'cache/test{t}.jpg', quality=92)


if __name__ == '__main__':
    start = time.time()
    if preview:
        for t in [3, 11, 17, 31, 40, 50, 63, 68, 74, 79, 85, 90, 104, 111, 115, 121, 129, 140, 156, 173]:
            still(t)
        if 'bench' in sys.argv:
            for j in range(90):
                frame([2, 19, 99][j//30]+(j % 30)/24)
        print(time.time()-start)
    else:
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        total = round((sc[-1]['end']+4)*fps)
        pipe = subprocess.Popen([exe, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(
            fps), '-i', '-', '-vf', 'vflip,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-threads', '5', 'cache/clean.mp4'], stdin=subprocess.PIPE)
        for i in range(total):
            pipe.stdin.write(frame(i/fps))
            if i % 96 == 0:
                print(i, total, round(time.time()-start, 1), flush=True)
        pipe.stdin.close()
        assert pipe.wait() == 0
