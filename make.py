# Setup test: Blender picture + Piper voice. Runs on GitHub Actions.
import bpy, math, subprocess, sys, os, wave
from mathutils import Vector
LINE = "In this town, my family has one rule. Never open the basement door after midnight."
def run(*a): subprocess.run(a, check=True)
run(sys.executable,'-m','piper.download_voices','en_US-joe-medium')
run(sys.executable,'-m','piper','-m','en_US-joe-medium','-f','voice.wav','--',LINE)
with wave.open('voice.wav') as w: DUR = w.getnframes()/w.getframerate() + 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(rgb, glow=0, rough=0.6):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = [(v/255)**2.2 for v in rgb] + [1]
    b.inputs['Base Color'].default_value = c
    b.inputs['Roughness'].default_value = rough
    if glow:
        b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = glow
    return m
def box(loc, size, m, bevel=0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc; o.data.materials.append(m); o.parent = parent
    md = o.modifiers.new('b','BEVEL'); md.width = bevel; md.segments = 4
    return o
def ball(loc, size, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
    o = bpy.context.object; o.scale = size; o.location = loc
    o.data.materials.append(m); o.parent = parent; bpy.ops.object.shade_smooth()
    return o
def empty(loc, parent=None):
    o = bpy.data.objects.new('e', None); sc.collection.objects.link(o)
    o.location = loc; o.parent = parent; return o
skin, teal, orange = mat((238,200,165)), mat((30,150,150)), mat((245,135,40))
hair, pants, black, white = mat((135,35,40)), mat((45,48,70)), mat((20,15,15)), mat((235,235,235))
wood, wood2, wall = mat((125,75,45)), mat((90,52,35)), mat((135,115,145), rough=0.9)
# hallway (Blender: Z is up, the door is at +Y)
for i in range(10):
    box((-2.25+i*0.5,4,-0.05),(0.49,14,0.1), wood if i%2 else wood2, 0.01)
for x in (-2.6,2.6): box((x,4,2.2),(0.2,14,4.4),wall)
box((0,10.1,2.2),(5.4,0.2,4.4),wall)
box((0,9.95,1.75),(2.1,0.12,3.5),wood2); box((0,9.87,1.7),(1.75,0.12,3.3),wood)
for z in (0.9,2.4): box((0,9.8,z),(1.25,0.05,1.1),wood2)
ball((0.62,9.74,1.65),(0.11,0.11,0.11),mat((230,190,90),rough=0.2))
box((0,9.78,0.03),(1.7,0.05,0.05),mat((150,220,255),glow=8))
for x,y in ((-2.47,2),(2.47,4.5),(-2.47,7)):
    box((x,y,2.4),(0.06,0.9,1.1),wood2); box((x*0.98,y,2.4),(0.05,0.7,0.9),mat((180,160,130)))
# character
root = empty((-0.4,0,0))
box((0,0,1.4),(0.95,0.5,0.98),teal,0.1,root); box((0,0,1.45),(0.97,0.52,0.16),orange,0.02,root)
legs, arms = [], []
for x in (-0.23,0.23):
    p = empty((x,0,0.95),root); legs.append(p)
    box((0,0,-0.46),(0.41,0.43,0.9),pants,0.08,p); box((0,0.06,-0.87),(0.43,0.55,0.18),white,0.07,p)
for x in (-0.66,0.66):
    p = empty((x,0,1.8),root); arms.append(p)
    box((0,0,-0.35),(0.34,0.4,0.82),teal,0.12,p); box((0,0,-0.82),(0.3,0.34,0.22),skin,0.09,p)
head = empty((0,0,2.32),root)
box((0,0,0),(0.82,0.74,0.76),skin,0.26,head)
ball((0,-0.04,0.27),(0.5,0.47,0.28),hair,head)
for i,x in enumerate((-0.3,-0.12,0.08,0.26)):
    ball((x,0.3,0.31-(i%2)*0.04),(0.17,0.13,0.12),hair,head)
for x in (-0.15,0.15):
    ball((x,0.375,0),(0.055,0.02,0.08),black,head)
    box((x,0.385,0.15),(0.18,0.02,0.04),hair,0.008,head)
box((0,0.38,-0.19),(0.19,0.02,0.035),black,0.01,head)
def light(kind, loc, power, color, size=0.2):
    d = bpy.data.lights.new('l',kind); d.energy = power; d.color = color
    if kind=='POINT': d.shadow_soft_size = size
    else: d.size = size
    o = bpy.data.objects.new('l',d); sc.collection.objects.link(o); o.location = loc
light('POINT',(0,2,4),260,(1,0.7,0.45),0.4)
light('POINT',(0,9,0.5),70,(0.3,0.65,1))
light('AREA',(-1.5,-3,3.5),90,(0.5,0.6,1),3)
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.015,0.015,0.04,1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam)
cam.data.lens = 35; sc.camera = cam
aim = empty((0,0,0)); t = cam.constraints.new('TRACK_TO'); t.target = aim
t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
FPS = 12; N = int(DUR*FPS); os.makedirs('frames', exist_ok=True)
for i in range(N):
    p = i/(N-1); walking = p < 0.7
    y = min(p,0.7)*8.5; step = math.sin(y*3.6)*0.6 if walking else 0
    root.location = (-0.4,y,abs(step)*0.08)
    legs[0].rotation_euler.x, legs[1].rotation_euler.x = step, -step
    arms[0].rotation_euler.x, arms[1].rotation_euler.x = -step*0.8, step*0.8
    k = min(1,max(0,(p-0.72)/0.2)); k = k*k*(3-2*k)
    head.rotation_euler.z = k*2.6   # looks back over the shoulder
    cam.location = (1.6-p, y-4.6+p, 3.0-0.5*p)
    aim.location = (-0.2, y+1.2, 1.7)
    sc.render.filepath = os.path.abspath(f'frames/{i:04d}.png')
    bpy.ops.render.render(write_still=True)
words = LINE.split(); total = sum(len(w)+2 for w in words); s = 0.0; cap = []
for w in words:
    e = s + (len(w)+2)/total*(DUR-1.0)
    w = w.strip('.,')
    cap.append(f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{w}':fontsize=96:fontcolor=white:borderw=8:bordercolor=black:x=(w-tw)/2:y=h*0.7:enable='between(t,{s:.2f},{e:.2f})'")
    s = e
steps = '+'.join(f'between(t,{a*0.5:.2f},{a*0.5+0.07:.2f})' for a in range(1,int(DUR*0.7*2)))
af = ("[1:a]aresample=44100[v];"
      f"sine=f=110:r=44100:d={DUR},volume=0.5,tremolo=f=0.5:d=0.6[m];"
      f"anoisesrc=c=brown:r=44100:d={DUR},volume=0.12[a];"
      f"anoisesrc=c=pink:r=44100:d={DUR},lowpass=f=300,volume='if(gt({steps},0),2,0)':eval=frame[f];"
      "[v][m][a][f]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.9[out]")
run('ffmpeg','-y','-framerate',str(FPS),'-i','frames/%04d.png','-i','voice.wav',
    '-filter_complex',"[0:v]scale=1080:1920:flags=lanczos,"+','.join(cap)+"[vid];"+af,
    '-map','[vid]','-map','[out]','-r','24','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-t',str(DUR),'test.mp4')
