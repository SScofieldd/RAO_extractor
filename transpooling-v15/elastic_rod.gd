extends RefCounted
## Reduced-order, damped XPBD centreline relaxation. SI units internally.
## No torsion, self-contact, moving material mesh or equipment reaction solution.
var x: Array[Vector3] = []
var vel: Array[Vector3] = []
var w: Array[float] = []
var axial_l: Array[float] = []
var bend_l: Array[Vector3] = []
var rest: float = 0.0
var max_tension_kn: float = 0.0
var max_strain: float = 0.0
var last_motion: float = 0.0
var signature: Vector4 = Vector4.ZERO

func reset() -> void:
	x.clear()
	vel.clear()
	w.clear()
	axial_l.clear()
	bend_l.clear()
	max_tension_kn=0.0
	max_strain=0.0
	last_motion=0.0

func length_of(p: Array[Vector3]) -> float:
	var length: float=0.0
	for i in range(1,p.size()):
		length+=p[i].distance_to(p[i-1])
	return length

func sample(p: Array[Vector3], n: int, total: float) -> Array[Vector3]:
	var result: Array[Vector3]=[]
	var j: int=0
	var arc: float=0.0
	for i in range(n):
		var target: float=total*float(i)/float(n-1)
		while j<p.size()-2 and arc+p[j].distance_to(p[j+1])<target:
			arc+=p[j].distance_to(p[j+1])
			j+=1
		var ds: float=p[j].distance_to(p[j+1])
		result.append(p[j].lerp(p[j+1],clampf((target-arc)/maxf(ds,0.000001),0.0,1.0)))
	return result

func solve(p: Array[Vector3], ea_kn: float, ei_knm2: float, kgm: float, slack: float) -> Array[Vector3]:
	var length: float=length_of(p)
	if p.size()<2 or length<2.0:
		reset()
		return p.duplicate()
	var count: int=clampi(ceili(length/0.5)+1,9,65)
	var reference: Array[Vector3]=sample(p,count,length)
	var new_rest: float=length*(1.0+slack)/float(count-1)
	var props:=Vector4(ea_kn,ei_knm2,kgm,slack)
	var restart: bool=x.size()!=count or props!=signature
	if not restart:
		restart=x[0].distance_to(reference[0])>0.65 or x[-1].distance_to(reference[-1])>0.65 or absf(new_rest-rest)>0.05
	if restart:
		x=reference.duplicate()
		vel.resize(count)
		vel.fill(Vector3.ZERO)
		w.resize(count)
		axial_l.resize(count-1)
		bend_l.resize(count-2)
	signature=props
	rest=new_rest
	var mass: float=maxf(kgm*rest,0.001)
	for i in range(count):
		w[i]=0.0 if i==0 or i==count-1 else 1.0/mass
	var dt: float=1.0/60.0
	var alpha_a: float=rest/(maxf(ea_kn,0.01)*1000.0*dt*dt)
	var alpha_b: float=rest*rest*rest/(maxf(ei_knm2,0.001)*1000.0*dt*dt)
	last_motion=0.0
	for sub in range(4):
		var prev: Array[Vector3]=x.duplicate()
		x[0]=reference[0]
		x[-1]=reference[-1]
		for i in range(1,count-1):
			x[i]+=vel[i]*dt+Vector3.DOWN*9.81*dt*dt
		axial_l.fill(0.0)
		bend_l.fill(Vector3.ZERO)
		for iteration in range(20):
			# Scalar axial extension constraint, compliant with EA.
			for i in range(count-1):
				var d: Vector3=x[i+1]-x[i]
				var l: float=d.length()
				if l<0.000001: continue
				var n: Vector3=d/l
				var dl: float=(-(l-rest)-alpha_a*axial_l[i])/(w[i]+w[i+1]+alpha_a)
				axial_l[i]+=dl
				x[i]-=w[i]*dl*n
				x[i+1]+=w[i+1]*dl*n
			# Small-angle discrete bending energy EI/(2 ds^3)|x0-2*x1+x2|^2.
			# Vector constraint avoids singular straight-angle gradients.
			for i in range(count-2):
				var c: Vector3=x[i]-2.0*x[i+1]+x[i+2]
				var dl: Vector3=(-c-alpha_b*bend_l[i])/(w[i]+4.0*w[i+1]+w[i+2]+alpha_b)
				bend_l[i]+=dl
				x[i]+=w[i]*dl
				x[i+1]-=2.0*w[i+1]*dl
				x[i+2]+=w[i+2]*dl
		for i in range(1,count-1):
			var change: Vector3=x[i]-prev[i]
			last_motion=maxf(last_motion,change.length())
			vel[i]=(change/dt*0.78).limit_length(8.0)
	max_tension_kn=0.0
	max_strain=0.0
	for i in range(count-1):
		var strain: float=(x[i+1].distance_to(x[i])-rest)/rest
		max_strain=maxf(max_strain,absf(strain))
		max_tension_kn=maxf(max_tension_kn,ea_kn*strain)
	return x.duplicate()

static func curvature(a: Vector3,b: Vector3,c: Vector3) -> float:
	var u: Vector3=b-a
	var v: Vector3=c-b
	var chord: Vector3=c-a
	var denom: float=u.length()*v.length()*chord.length()
	if minf(u.length(),v.length())<0.00001: return 0.0
	if denom<0.000000001: return 10000.0
	return 2.0*u.cross(v).length()/denom
