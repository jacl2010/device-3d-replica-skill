# The MIT License
#
# Copyright (c) 2026 jacl2010
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
"""Shared Blender primitives, millimetre coordinates, studio and GLB export."""
import bpy, bmesh
from math import pi, sin, cos, radians, atan2, sqrt
from mathutils import Vector, geometry, Matrix
from pathlib import Path
from collections import defaultdict

# Use in an isolated background process only. Never reset an existing scene.
if bpy.context.scene.objects or bpy.data.filepath:
    raise RuntimeError("Start with a new empty scene before importing device_mesh")
sc = bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'

M={}
def finish(name,hexcode,metal,rough,alpha=1):
    m=bpy.data.materials.new(name)
    c=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(alpha,)
    m.diffuse_color=c;m.metallic=metal;m.roughness=rough;m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Metallic',metal),('Roughness',rough),('Alpha',alpha)]:
        bs.inputs[k].default_value=v
    if name in ('Titanium','Leather','Chrome'):
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=190 if name=='Leather' else 1300
        noise.inputs['Detail'].default_value=3
        bump=m.node_tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.36 if name=='Leather' else .115
        bump.inputs['Distance'].default_value=.066 if name=='Leather' else .009
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    M[name]=m
    return m
ti=finish('Titanium','c2b8b0',.87,.365)
chrome=finish('Chrome','e3ded7',.97,.205)
steel=finish('Steel','777574',.85,.29)
ink=finish('Ink','16161d',.1,.52)
dark=finish('Graphite','303038',.72,.36)
blk=finish('Black','0d0d10',.16,.53)
rubber=finish('Leather','212027',.02,.72)
brass=finish('Brass','c8964a',.92,.26)
copper=finish('Flex','99441b',.51,.36)
foil=finish('Trace','ec9044',.74,.32)
red=finish('Red','dd221a',.25,.27)
jade=finish('Green','0f675a',.26,.31)
ivory=finish('Ivory','dddcd5',.15,.3)
glass=finish('Window','364455',.55,.105,.23)
blue=finish('Coating','282933',.49,.086)
lensmat=finish('LensGlass','333560',.28,.09,.23)
lcd=finish('LCD','939e95',.18,.39)
bulb=finish('Bulb','fafbff',.25,.25)
lamp=finish('Lamp','60180d',.32,.18)
def xyz(v):
    return Vector((v[0],-v[2],v[1]))
centers={None:Vector((0,0,0))}
def node(name,parent=None,p=(0,0,0),ctrl=None,offset=None,title=None):
    ob=bpy.data.objects.new(name,None)
    sc.collection.objects.link(ob);ob.parent=parent
    centers[ob]=xyz(p);ob.location=centers[ob]-centers[parent]
    ob.empty_display_size=.65
    if ctrl:ob['control']=ctrl
    if title:ob['title']=title;ob['explode']=offset
    return ob
root=node('Device')
def part(name,title,x,y,z):
    return node(name,root,offset=[float(x),float(y),float(z)],title=title)

def make(g,m,pts,faces,b=0,name=None):
    me=bpy.data.meshes.new(name or m.name)
    me.from_pydata([xyz(v)-centers[g] for v in pts],[],faces)
    me.materials.append(m)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if b:
        # Dissolve coplanar triangle fans so the bevel can reach its intended width.
        bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
    bm.normal_update()
    for e in bm.edges:
        e.smooth=e.is_manifold and e.calc_face_angle()<.81
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name or m.name+' detail',me)
    sc.collection.objects.link(ob);ob.parent=g
    if b:
        bevel=ob.modifiers.new('Machined edge','BEVEL')
        bevel.width=b;bevel.segments=5;bevel.limit_method='ANGLE';bevel.angle_limit=.55
        bevel.harden_normals=True;bevel.use_clamp_overlap=True
        w=ob.modifiers.new('Flat face normals','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=75
    return ob
tau=2*pi
def arc(x,y,r,a,b,n):
    return [(x+r*cos(a+(b-a)*i/n),y+r*sin(a+(b-a)*i/n)) for i in range(n+1)]
def circle(x,y,r,n=64):return arc(x,y,r,0,tau,n)[:-1]
def rect(x,y,w,h,r=0,n=7):
    if not r:return [(x+i*w/2,y+j*h/2) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    r=min(r,w*.499,h*.499)
    return sum([arc(x+i*(w/2-r),y+j*(h/2-r),r,a*pi/2,(a+1)*pi/2,n) for a,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])],[])
def orient(p,axis):
    x,y,z=p
    return (x,z,-y) if axis=='Y' else (z,y,-x) if axis=='X' else p
def plate(g,m,outline,z,d,b=0,holes=(),axis='Z',name=None):
    loops=[outline]+list(holes)
    for i,l in enumerate(loops):
        area=sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(l,l[1:]+l[:1]))
        if (area<0)==(i==0):loops[i]=l[::-1]
    if holes and b:
        if 2*b >= d: raise ValueError("Hole bevel must be smaller than half the thickness")
        # Parallel contours avoid bevels crossing triangulation bridges between bores.
        pts=[];fs=[];n=sum(map(len,loops))
        offsets=[]
        for l in loops:
            directions=[]
            for i,a in enumerate(l):
                v=Vector(a)-Vector(l[i-1]);v.normalize()
                w=Vector(l[(i+1)%len(l)])-Vector(a);w.normalize()
                directions.append(Vector((-v.y-w.y,v.x+w.x))/max(.3,1+v.dot(w)))
            offsets.append(directions)
        segments=4 if b>.12 else 2
        rows=[(b*(1-cos(k*pi/(2*segments))),d/2-b+b*sin(k*pi/(2*segments))) for k in range(segments+1)]
        rows=[(u,-v) for u,v in rows[::-1]]+rows
        for step,(inset,height) in enumerate(rows):
            shape=[[Vector((x+inset*t.x,y+inset*t.y,0)) for (x,y),t in zip(l,dirs)] for l,dirs in zip(loops,offsets)]
            pts.extend(orient((p.x,p.y,z+height),axis) for loop in shape for p in loop)
            j=step*n
            if step==0 or step==len(rows)-1:
                for tri in geometry.tessellate_polygon(shape):
                    fs.append(tuple(j+i for i in tri))
            if step:
                for l in loops:
                    for i in range(len(l)):
                        a=j+i;c=j+(i+1)%len(l)
                        fs.append((a-n,c-n,c,a))
                    j+=len(l)
        ob=make(g,m,pts,fs,0,name)
        # Keep broad titanium flats level between their rounded edges.
        ob.modifiers.new('Face area normals','WEIGHTED_NORMAL').keep_sharp=True
        return ob
    face=geometry.tessellate_polygon([[Vector((x,y,0)) for x,y in l] for l in loops])
    pts=[orient((x,y,t),axis) for t in (z-d/2,z+d/2) for l in loops for x,y in l]
    n=len(pts)//2
    fs=[tuple(reversed(f)) for f in face]+[tuple(i+n for i in f) for f in face]
    j=0
    for l in loops:
        for i in range(len(l)):
            a=j+i;c=j+(i+1)%len(l)
            fs.append((a,c,c+n,a+n))
        j+=len(l)
    return make(g,m,pts,fs,b,name)
def box(g,m,x,y,z,w,h,d,b=0,name=None):
    return plate(g,m,rect(x,y,w,h),z,d,b,name=name)
def disk(g,m,x,y,z,r,d,axis='Z',b=0,n=40,name=None):
    a,c,t=(x,-z,y) if axis=='Y' else (-z,y,x) if axis=='X' else (x,y,z)
    return plate(g,m,circle(a,c,r,n),t,d,b,axis=axis,name=name)
def lathe(g,m,x,y,z,profile,n=88,axis='Z',name=None):
    pts=[];faces=[];rows=[]
    for r,h in profile:
        row=[]
        for i in range(n if r else 1):
            u,v,t=orient((r*cos(i*tau/n),r*sin(i*tau/n),h),axis)
            row.append(len(pts));pts.append((x+u,y+v,z+t))
        rows.append(row)
    for a,c in zip(rows,rows[1:]+rows[:1]):
        if len(a)+len(c)==2:continue
        for i in range(n):
            f=[a[i%len(a)],a[(i+1)%len(a)],c[(i+1)%len(c)],c[i%len(c)]]
            faces.append(tuple(dict.fromkeys(f)))
    return make(g,m,pts,faces,0,name)
def glass_element(g,i,x,y,datum,scale,front,back,edge=(),aspheres=()):
    # Digitised meridian (axial pixel, radial pixel). The cubic control points
    # fit the drawing, not an optical prescription. Revolve one closed rim.
    def sample(points):
        a,b,c,d=points
        return [tuple((1-t)**3*u+3*t*(1-t)**2*v+3*t*t*(1-t)*w+t**3*q
                      for u,v,w,q in zip(a,b,c,d)) for t in (i/32 for i in range(33))]
    outline=sample(front)+list(edge)+sample(back)[::-1]
    profile=[(r*scale,(datum-p)*scale) for p,r in outline]
    z=(profile[0][1]+profile[-1][1])/2
    lens=node('Glass'+str(i),g,(x,y,z))
    lens['section']=[round(c,5) for r,h in profile for c in (h,r)]
    lens['radius']=max(r for r,h in profile)
    if aspheres:lens['aspheres']=list(aspheres)
    lathe(lens,lensmat,x,y,z,[(r,h-z) for r,h in profile],112)
    return lens

def ring(g,m,x,y,z,r,ri,d,axis='Z',n=72):
    b=min(d*.26,(r-ri)*.26,.095);h=d/2
    return lathe(g,m,x,y,z,[(ri,-h),(r,-h),(r,h-b),(r-b,h),(ri+b,h),(ri,h-b)],n,axis)
def wire(g,m,path,r):
    points=[Vector(a) for a in path];pts=[];faces=[]
    up=Vector((0,0,1))
    for i,p in enumerate(points):
        t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if abs(t.dot(up))>.99:up=Vector((0,1,0))
        u=t.cross(up).normalized();up=u.cross(t).normalized()
        for j in range(8):
            pts.append(p+r*(cos(j*pi/4)*u+sin(j*pi/4)*up))
            if i:
                a=i*8+j;b=i*8+(j+1)%8;faces.append((a-8,b-8,b,a))
    faces.extend([tuple(range(8)),tuple(range(len(pts)-8,len(pts)))])
    make(g,m,pts,faces)
def screw(g,x,y,z,axis='Z',sign=1,r=.84):
    disk(g,dark,x,y,z,r,.09,axis,n=24)
    def point(a,b,c):
        i,j,k=orient((a,b,c*sign),axis);return x+i,y+j,z+k
    disk(g,steel,*point(0,0,.056),r*.83,.11,axis,.025,24)
    for a in [.45,2.02]:
        wire(g,blk,[point(t*cos(a),t*sin(a),.115) for t in (-r*.57,r*.57)],r*.1)
def text(g,s,x,y,z,w,h,m=ink,side='Z',angle=0):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.align_x='CENTER';c.align_y='CENTER'
    c.resolution_u=4;c.space_character=1.07;c.extrude=.002
    o=bpy.data.objects.new('Print '+s,c);sc.collection.objects.link(o);o.parent=g
    o.location=xyz((x,y,z))-centers[g];c.materials.append(m)
    o.rotation_euler=({'Z':Matrix.Rotation(pi/2,3,'X'),'B':Matrix.Rotation(pi,3,'Z')@Matrix.Rotation(pi/2,3,'X'),'Y':Matrix.Identity(3),'D':Matrix.Rotation(pi,3,'X')}[side]@Matrix.Rotation(angle,3,'Z')).to_euler()
    o['width_mm']=w;o['height_mm']=h
    return o

def export(filename, out, view=(116,-301,101), exploded_view=(670,-488,361)):
    out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    if not filename or Path(filename).name != filename:
        raise ValueError("Expected a model name without a directory")
    for ext in ('.blend','.glb'):
        if (out/(filename+ext)).exists(): raise FileExistsError(out/(filename+ext))
    # Authoring file keeps every fastener, editable lettering and five-segment bevels.
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.type=='FONT':
            bounds=[Vector(v) for v in o.bound_box]
            lo,hi=bounds[0],bounds[6]
            o.scale=(o['width_mm']/max(hi.x-lo.x,.001),o['height_mm']/max(hi.y-lo.y,.001),1)
            o.location-=o.rotation_euler.to_matrix()@Vector(((lo.x+hi.x)*o.scale.x/2,(lo.y+hi.y)*o.scale.y/2,0))
    studio=bpy.data.collections.new('Studio');sc.collection.children.link(studio)
    sc.world=bpy.data.worlds.new('Light tent');sc.world.color=(.23,.23,.23)
    for i,(loc,energy,w,h) in enumerate([((-78,-78,106),230000,135,70),((91,-22,48),140000,27,160),((-22,72,88),250000,152,31),((14,-92,-43),48000,80,50)]):
        data=bpy.data.lights.new('Strip %d'%i,'AREA');data.energy=energy;data.shape='RECTANGLE';data.size=w;data.size_y=h
        o=bpy.data.objects.new('Softbox',data);studio.objects.link(o);o.location=loc
        o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.cameras.new('85 mm');cam.lens=85
    sc.camera=bpy.data.objects.new('Product view',cam);studio.objects.link(sc.camera)
    sc.camera.location=view
    sc.camera.rotation_euler=(-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.render.resolution_x=1600;sc.render.resolution_y=1200
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.overlay.show_overlays=False;a.region_3d.view_distance=sc.camera.location.length*.45
            a.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            a.shading.color_type='MATERIAL';a.shading.show_cavity=True
    bpy.context.view_layer.update()
    # Keep the native animation and the web explosion on the same local axes.
    sc.frame_start=1;sc.frame_end=80;sc.render.fps=30
    sc.timeline_markers.new('Assembled',frame=1);sc.timeline_markers.new('Exploded',frame=80)
    for group in root.children:
        if 'explode' not in group: continue
        offset=Vector(group['explode'])
        if not offset.length: continue
        start=group.location.copy()
        delay=0 if abs(offset.y)>=40 or abs(offset.z)>=60 else 9
        group['delay']=delay/75
        group.keyframe_insert(data_path='location',frame=1+delay)
        group.location=start+xyz(offset)
        group.keyframe_insert(data_path='location',frame=69+round(delay*.61))
        group.location=start
    sc.camera.keyframe_insert(data_path='location',frame=1)
    sc.camera.keyframe_insert(data_path='rotation_euler',frame=1)
    sc.camera.location=exploded_view
    sc.camera.rotation_euler=(-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    sc.camera.keyframe_insert(data_path='location',frame=80)
    sc.camera.keyframe_insert(data_path='rotation_euler',frame=80)
    sc.frame_set(1)
    print('Authoring objects:',len(sc.objects))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(filename+'.blend')),compress=True)
    # Web copy: evaluate at a lower bevel resolution, batch stationary parts under
    # each moving pivot, and preserve the machined corner normals and glTF extras.
    for o in sc.objects:
        for mod in o.modifiers:
            if mod.type=='BEVEL':mod.segments=3 if mod.width>.135 else 1
    for m in list(M.values()):

        for link in list(m.node_tree.links):
            if link.to_socket.name=='Normal':m.node_tree.links.remove(link)
    print("Evaluating")
    deps=bpy.context.evaluated_depsgraph_get()
    batches=defaultdict(list);originals=[]
    for o in list(sc.objects):
        if o.type not in ['MESH','FONT']:continue
        originals.append(o)
        ev=o.evaluated_get(deps);me=ev.to_mesh()
        transform=o.matrix_local;normal=transform.to_3x3().inverted_safe().transposed()
        batches[o.parent,me.materials[0]].append(([transform@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],[(normal@v.vector).normalized() for v in me.corner_normals]))
        ev.to_mesh_clear()
    print("Batched",len(originals))
    for o in sc.objects:o.select_set(o.type=="EMPTY")
    for (g,m),pieces in batches.items():
        vs=[];fs=[];ns=[]
        for v,f,n in pieces:
            k=len(vs);vs.extend(v);ns.extend(n)
            fs.extend([tuple(i+k for i in face) for face in f])
        me=bpy.data.meshes.new(g.name+'_'+m.name)
        me.from_pydata(vs,[],fs);me.materials.append(m);me.shade_smooth();me.normals_split_custom_set(ns)
        o=bpy.data.objects.new(me.name,me);sc.collection.objects.link(o);o.parent=g;o.select_set(True)
    root.scale=(.001,)*3
    sc.unit_settings.scale_length=1
    bpy.context.view_layer.update()
    print('Export batches:',len(batches))
    bpy.ops.export_scene.gltf(filepath=str(out/(filename+'.glb')),export_format='GLB',use_selection=True,export_extras=True,export_animations=False,export_yup=True,export_texcoords=False,export_cameras=False,export_lights=False)


def spur(g, material, center, teeth, module, width, bore, axis='Z', phase=0):
    """Approximate visual spur wheel. bore is a radius, phase in radians."""
    if not isinstance(teeth, int) or teeth < 4 or module <= 0 or width <= 0:
        raise ValueError('Invalid tooth count, module or width')
    radius = module * teeth / 2
    if not 0 < bore < radius - 1.23 * module or axis not in ('X', 'Y', 'Z'):
        raise ValueError('Check bore and axis')
    x, y, z = center
    u, v, depth = (x,-z,y) if axis=='Y' else (-z,y,x) if axis=='X' else center
    flank = [(-.5,-1.23),(-.38,-1.23),(-.31,-1.04),(-.273,-.38),
             (-.221,0),(-.104,.91),(.104,.91),(.221,0),(.273,-.38),(.31,-1.04),(.38,-1.23)]
    outline = []
    for i in range(teeth):
        for fraction, height in flank:
            angle = phase + (i+fraction)*tau/teeth
            r = radius + height*module
            outline.append((u+r*cos(angle),v+r*sin(angle)))
    return plate(g, material, outline, depth, width, holes=[circle(u,v,bore,42)], axis=axis)


def check_spur_pair(a, b, module, tolerance):
    """Unshifted external pair in the same local frame: (u,v,axial,teeth,width)."""
    x,y,z,n,w = a
    u,v,t,k,h = b
    if min(n,k,w,h,module)<=0 or tolerance<0 or not all(isinstance(i,int) for i in (n,k)):
        raise ValueError('Invalid pair parameters')
    error = sqrt((x-u)**2+(y-v)**2) - module*(n+k)/2
    overlap = min(z+w/2,t+h/2) - max(z-w/2,t-h/2)
    if abs(error)>tolerance or overlap<=0:
        raise ValueError(f'Check center distance error {error} mm, face overlap {overlap} mm')
    return dict(error_mm=error, overlap_mm=overlap, ratio=-n/k)
