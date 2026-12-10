from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise SystemExit("V1.5 patch anchor mismatch: "+old[:100])
    s=s.replace(old,new,1)

replace("var dj_omega: float = 0.0", """var dj_omega: float = 0.0
const ElasticRod = preload("res://elastic_rod.gd")
var rod = ElasticRod.new()
var physics_mode: bool = false
var ea_kn: float = 100000.0
var ei_knm2: float = 100.0
var mass_kgm: float = 35.0
var allowed_mbr: float = 4.0
var slack_ratio: float = 0.02
var physics_active: bool = false
var physics_reason: String = ""
var engineering_status: Label
var min_radius: float = INF
var peak_curvature: float = 0.0
var peak_arc: float = 0.0
var route_snapshot: Array[Vector3] = []
var previous_head_tangent: Vector3 = Vector3.ZERO
var previous_head_up: Vector3 = Vector3.UP
var transition_clearance: bool = true
var packed_actual: float = 0.0
var packing_radius: float = 0.0
var packing_advance: float = 0.0
var packed_limit: bool = false
var last_feed: float = 0.0
var last_takeup: float = 0.0""")

# Use one continuous material frame instead of selecting a different reference axis per ring.
replace("""		var ref=Vector3.UP if abs(t.dot(Vector3.UP))<0.94 else Vector3.RIGHT
		var u=t.cross(ref).normalized()
		var v=t.cross(u).normalized()""","""		var u: Vector3
		if i==0:
			u=initial_normal(t)
		else:
			u=transport_normal(last_t,last_u,t)
		var v: Vector3=t.cross(u).normalized()
		last_t=t
		last_u=u""")
replace("""	var normals: Array[PackedVector3Array]=[]
	if points.size()<2:""","""	var normals: Array[PackedVector3Array]=[]
	var last_t: Vector3=Vector3.ZERO
	var last_u: Vector3=Vector3.UP
	if points.size()<2:""")
replace("""		if abs(tangent.dot(Vector3.UP))<0.99:
			end_head.look_at(end_pos+tangent,Vector3.UP)""","""		if tangent.length()>0.001:
			if previous_head_tangent.length()<0.5:
				previous_head_up=initial_normal(tangent)
			else:
				previous_head_up=transport_normal(previous_head_tangent,previous_head_up,tangent)
			previous_head_tangent=tangent
			var z: Vector3=-tangent
			var x_axis: Vector3=previous_head_up.cross(z).normalized()
			end_head.global_basis=Basis(x_axis,z.cross(x_axis).normalized(),z)""")
replace("""	if attached:
		place_segment(bridle_a,hook_pos-Vector3.UP*0.4,end_pos+Vector3(0,0.25,0.38))
		place_segment(bridle_b,hook_pos-Vector3.UP*0.4,end_pos+Vector3(0,0.25,-0.38))
	rigging_warning=rigging.visible and (hook_pos.distance_to(end_pos+Vector3.UP*1.35)>0.25 or line_hits_crawler(tip_pos,hook_pos) or line_hits_crawler(hook_pos-Vector3.UP*0.4,end_pos+Vector3(0,0.25,0.38)) or line_hits_crawler(hook_pos-Vector3.UP*0.4,end_pos+Vector3(0,0.25,-0.38)))""","""	var lug_a: Vector3=end_head.to_global(Vector3(0,0.25,0.38))
	var lug_b: Vector3=end_head.to_global(Vector3(0,0.25,-0.38))
	if attached:
		place_segment(bridle_a,hook_pos-Vector3.UP*0.4,lug_a)
		place_segment(bridle_b,hook_pos-Vector3.UP*0.4,lug_b)
	rigging_warning=rigging.visible and (hook_pos.distance_to(end_pos+Vector3.UP*1.35)>0.25 or line_hits_crawler(tip_pos,hook_pos) or line_hits_crawler(hook_pos-Vector3.UP*0.4,lug_a) or line_hits_crawler(hook_pos-Vector3.UP*0.4,lug_b))""")
replace("""		stage_pos""","""		stage_pos""") if False else None
replace("""	stage_pos = clampf(value,0,LAST_STAGE)
	geometry_dirty=true""","""	if absf(value-stage_pos)>0.5:
		rod.reset()
		previous_head_tangent=Vector3.ZERO
	stage_pos = clampf(value,0,LAST_STAGE)
	geometry_dirty=true""")
# Same centreline is used for rendering and telemetry. No hidden visual smoothing of solver output.
replace("""	var route=roller_points()
	for v in route_free: add_unique(route,v)""","""	route_free=solve_free_span(route_free)
	var route=roller_points()
	for v in route_free: add_unique(route,v)""")
replace("""		# Connect the fixed spooling guide to the growing wrap with a smooth tail.
		if route.size()>1: route.pop_back()
		add_unique(route,coil_points.back())
		end_pos=coil_points.front()""","""		# Remove the old direct arm-to-wrap spline and insert a tangent-matched transition.
		route=join_wrap(route,coil_points)
		end_pos=coil_points.front()""")
replace("""	path_length=0.0
	for i in range(1,full.size()): path_length+=full[i].distance_to(full[i-1])""","""	path_length=0.0
	for i in range(1,full.size()): path_length+=full[i].distance_to(full[i-1])
	route_snapshot=full.duplicate()
	measure_curvature(full)""")
replace("""	var base_angle=-PI/2.0+rotation_angle""","""	var base_angle=-PI/2.0+rotation_angle
	packed_limit=false""")
replace("""		if (level+0.5)*pitch>1.4: break""","""		if (level+0.5)*pitch>1.4:
			packed_limit=true
			break""")
replace("""		count+=1
	return result

func refresh_geometry""","""		count+=1
	packed_actual=packed-remaining
	packing_radius=r
	packing_advance=ang
	return result

func refresh_geometry""")
# Exact take-up advance derived from the same discrete packing curve; manual RPM remains explicit.
replace("""		var omega=feed_speed/r*winding_dir if auto_sync and packing_running else rpm*TAU_F/60.0
		dj_omega=omega
		rotation_angle-=omega*delta
		if packing_running and stage_pos>=8.99 and grip>=0.999:
			packed=clampf(packed+feed_speed*delta,0.0,max_pack)
			if (packed>=max_pack and feed_speed>0) or (packed<=0 and feed_speed<0): packing_running=false""","""		var omega: float=rpm*TAU_F/60.0
		last_feed=0.0
		last_takeup=0.0
		if packing_running and stage_pos>=9.0 and grip>=0.999:
			var before: float=packed
			packing_curve()
			var angle_before: float=packing_advance
			packed=clampf(packed+feed_speed*delta,0.0,max_pack)
			packing_curve()
			if packed_limit:
				packed=packed_actual
				packing_curve()
				packing_running=false
			last_feed=(packed-before)/maxf(delta,0.00001)
			if auto_sync:
				omega=(packing_advance-angle_before)*winding_dir/maxf(delta,0.00001)
				last_takeup=last_feed
			else:
				last_takeup=omega*winding_dir*maxf(packing_radius,0.01)
			if (packed>=max_pack and feed_speed>0) or (packed<=0 and feed_speed<0): packing_running=false
			rotation_angle-=omega*delta
			dj_omega=omega""")
# The existing roller and tread updates are inside the feed branch. Add a spin-only branch afterward.
replace("""				upper_pads[i].position.x=fposmod(i*0.4+feed_phase,4.8)-2.2

	update_cinematic_audio(delta)""","""				upper_pads[i].position.x=fposmod(i*0.4+feed_phase,4.8)-2.2
		elif rotate_only:
			rotation_angle-=omega*delta
			dj_omega=omega
			last_takeup=0.0
	else:
		last_feed=0.0
		last_takeup=0.0
	if physics_mode: geometry_dirty=true

	update_cinematic_audio(delta)""")
replace("""		"BR length": br_len=v""","""		"BR length": br_len=v
		"Physics EA": ea_kn=v
		"Physics EI": ei_knm2=v
		"Physics mass": mass_kgm=v
		"Physics MBR": allowed_mbr=v
		"Physics slack": slack_ratio=v/100.0""")
replace("""	if rigging_warning: status.text += "\\nCHECK: hook alignment / crawler overlap" """.rstrip(),"""	if rigging_warning: status.text += "\\nCHECK: hook alignment / crawler overlap"
	update_engineering_status()""")
# Add a separate tab using the existing UI helpers.
start=s.index("func build_ui() -> void:")
end=s.index("func tab(",start)
assert "var tabs" in s[start:end]
s=s[:end].rstrip()+"\n\tbuild_engineering_tab(tabs)\n\n"+s[end:]
s+="""

func initial_normal(t: Vector3) -> Vector3:
	var ref: Vector3=Vector3.UP if absf(t.dot(Vector3.UP))<0.95 else Vector3.RIGHT
	return (ref-t*ref.dot(t)).normalized()

func transport_normal(old_t: Vector3,old_u: Vector3,t: Vector3) -> Vector3:
	var u: Vector3=old_u
	var d: float=clampf(old_t.dot(t),-1.0,1.0)
	var axis: Vector3=old_t.cross(t)
	if axis.length()>0.000001:
		u=Quaternion(axis.normalized(),atan2(axis.length(),d))*u
	elif d<0.0:
		u=Quaternion(old_u.normalized(),PI)*u
	u=(u-t*u.dot(t)).normalized()
	return initial_normal(t) if u.length()<0.5 else u

func solve_free_span(route: Array[Vector3]) -> Array[Vector3]:
	physics_active=false
	physics_reason="Geometric animation selected"
	if not physics_mode: return route
	physics_reason="Free span unavailable in this transition"
	if route.size()<3 or (stage_pos>3.0 and stage_pos<4.0) or (manual and stage_pos>=3.0):
		rod.reset()
		return route
	var end_index: int=route.size()-1
	if stage_pos>=4.0:
		var guide: Vector3=point_on(deflector,entry_local()[0])
		var closest: float=INF
		for i in range(1,route.size()):
			var d: float=route[i].distance_to(guide)
			if d<closest:
				closest=d
				end_index=i
		if closest>0.25 or end_index<2:
			rod.reset()
			return route
	var prefix: Array[Vector3]=[]
	for i in range(end_index+1): prefix.append(route[i])
	if rod.length_of(prefix)<2.0:
		physics_reason="Free span shorter than 2 m"
		rod.reset()
		return route
	var solved: Array[Vector3]=rod.solve(prefix,ea_kn,ei_knm2,mass_kgm,slack_ratio)
	for i in range(end_index+1,route.size()):
		add_unique(solved,route[i])
	physics_active=true
	physics_reason="Suspended span only; guides and wraps prescribed"
	return solved

func bezier_transition(a: Vector3,t0: Vector3,b: Vector3,t1: Vector3,h0: float,h1: float) -> Array[Vector3]:
	var result: Array[Vector3]=[]
	var c: Vector3=a+t0*h0
	var d: Vector3=b-t1*h1
	for i in range(1,49):
		var t: float=float(i)/48.0
		var u: float=1.0-t
		result.append(u*u*u*a+3.0*u*u*t*c+3.0*u*t*t*d+t*t*t*b)
	return result

func join_wrap(route: Array[Vector3],wrap: Array[Vector3]) -> Array[Vector3]:
	transition_clearance=true
	if route.size()<3 or wrap.is_empty(): return route
	var anchor: Vector3=point_on(arm,Vector3(0,0.55,0))
	var index: int=1
	var best_dist: float=INF
	for i in range(1,route.size()):
		var d: float=route[i].distance_to(anchor)
		if d<best_dist:
			best_dist=d
			index=i
	var prefix: Array[Vector3]=[]
	for i in range(index+1): prefix.append(route[i])
	var a: Vector3=prefix[-1]
	var b: Vector3=wrap[-1]
	if a.distance_to(b)<0.001: return prefix
	var t0: Vector3=(a-prefix[-2]).normalized()
	var t1: Vector3
	if wrap.size()>1:
		t1=(wrap[-2]-b).normalized()
	else:
		var local: Vector3=carousel.to_local(b)
		t1=(carousel.global_basis*Vector3(local.z,0,-local.x)*winding_dir).normalized()
	var span: float=a.distance_to(b)
	var best_score: float=INF
	var best: Array[Vector3]=[]
	var best_clear: bool=false
	for f0 in [0.25,0.45,0.65,0.9,1.15]:
		for f1 in [0.25,0.45,0.65,0.9,1.15]:
			var candidate: Array[Vector3]=bezier_transition(a,t0,b,t1,span*f0,span*f1)
			var prev: Vector3=prefix[-2]
			var at: Vector3=a
			var kmax: float=0.0
			var penalty: float=0.0
			for c in candidate:
				kmax=maxf(kmax,ElasticRod.curvature(prev,at,c))
				var local: Vector3=carousel.to_local(c)
				var rad: float=Vector2(local.x,local.z).length()
				if local.y<1.9+umb_od*0.5:
					penalty+=maxf(0.0,carousel_inner+umb_od*0.5-rad)
				if local.y<1.45+umb_od*0.5:
					penalty+=maxf(0.0,rad-(carousel_outer-0.20-umb_od*0.5))
				prev=at
				at=c
			if wrap.size()>1:
				kmax=maxf(kmax,ElasticRod.curvature(prev,at,wrap[-2]))
			var score: float=kmax+100.0*penalty
			if score<best_score:
				best_score=score
				best=candidate
				best_clear=penalty<0.00001
	for c in best: add_unique(prefix,c)
	transition_clearance=best_clear
	return prefix

func measure_curvature(points: Array[Vector3]) -> void:
	peak_curvature=0.0
	peak_arc=0.0
	var arc: float=0.0
	for i in range(1,points.size()-1):
		arc+=points[i].distance_to(points[i-1])
		var k: float=ElasticRod.curvature(points[i-1],points[i],points[i+1])
		if k>peak_curvature:
			peak_curvature=k
			peak_arc=arc
	min_radius=1.0/peak_curvature if peak_curvature>0.0000001 else INF

func build_engineering_tab(tabs: TabContainer) -> void:
	var pane: VBoxContainer=tab(tabs,"Engineering")
	heading(pane,"ELASTIC SPAN / PROTOTYPE")
	var mode:=CheckButton.new()
	mode.text="Enable suspended-span physics"
	pane.add_child(mode)
	mode.toggled.connect(func(v: bool):
		physics_mode=v
		rod.reset()
		geometry_dirty=true)
	text_label(pane,"Illustrative input values. Only the suspended span responds to stiffness; guides and wraps remain prescribed.",12)
	slider(pane,"Physics EA","Axial stiffness EA",1000.0,300000.0,1000.0,ea_kn," kN")
	slider(pane,"Physics EI","Bending stiffness EI",1.0,500.0,1.0,ei_knm2," kN m2")
	slider(pane,"Physics mass","Mass per unit length",5.0,150.0,1.0,mass_kgm," kg/m")
	slider(pane,"Physics MBR","Specified geometric MBR",0.5,20.0,0.1,allowed_mbr," m")
	slider(pane,"Physics slack","Extra reference span length",0.0,10.0,0.1,slack_ratio*100.0," %")
	engineering_status=text_label(pane,"Initializing...",14)
	engineering_status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	button(pane,"Reset span relaxation",func():
		rod.reset()
		geometry_dirty=true)
	button(pane,"Export current centreline CSV",export_engineering_csv)
	text_label(pane,"No contact-force, torsion, BR articulation, plasticity or APS solution. Never use for operational approval.",12)

func update_engineering_status() -> void:
	if not is_instance_valid(engineering_status): return
	var radius_text: String="straight" if is_inf(min_radius) else "%.3f m"%min_radius
	var utilization: float=allowed_mbr*peak_curvature*100.0
	var line: String="MODE: %s\\n%s\\nMinimum sampled radius: %s\\nPeak curvature: %.4f 1/m at s=%.2f m\\nMBR utilization: %.1f%%"%["ELASTIC SPAN" if physics_mode else "ANIMATION",physics_reason,radius_text,peak_curvature,peak_arc,utilization]
	if utilization>100.0: line+="\\nWARNING: specified geometric bend radius exceeded"
	if physics_active:
		line+="\\nFree-span tensile estimate: %.2f kN\\nMax abs axial strain: %.4f%%\\nLinear EI*kappa (global geometry, not solved reaction): %.2f kN m\\nRelaxation motion: %.3f mm/update"%[rod.max_tension_kn,rod.max_strain*100.0,ei_knm2*peak_curvature,rod.last_motion*1000.0]
	if stage_pos>=9.0:
		line+="\\nPacked model length: %.2f m\\nTake-up radius: %.2f m\\nActual feed/take-up: %.3f / %.3f m/s"%[packed_actual,packing_radius,last_feed,last_takeup]
		if not transition_clearance: line+="\\nWARNING: transition may intersect carousel geometry"
	engineering_status.text=line
	engineering_status.modulate=Color("f2a36c") if utilization>100.0 or not transition_clearance else Color("b6dfeb")

func export_engineering_csv() -> void:
	var path: String="user://transpooling_geometry.csv"
	var file:=FileAccess.open(path,FileAccess.WRITE)
	if file==null: return
	file.store_line("arc_m,x_m,y_m,z_m,curvature_per_m,bend_radius_m,mbr_utilization_pct,linear_EI_kappa_kNm")
	var arc: float=0.0
	for i in range(route_snapshot.size()):
		if i>0: arc+=route_snapshot[i].distance_to(route_snapshot[i-1])
		var p: Vector3=route_snapshot[i]
		var k: float=0.0
		if i>0 and i<route_snapshot.size()-1:
			k=ElasticRod.curvature(route_snapshot[i-1],p,route_snapshot[i+1])
		var r: String="" if k<0.0000001 else str(1.0/k)
		file.store_csv_line(PackedStringArray([str(arc),str(p.x),str(p.y),str(p.z),str(k),r,str(k*allowed_mbr*100.0),str(ei_knm2*k)]))
	file.close()
	if is_instance_valid(engineering_status):
		engineering_status.text+="\\nSaved: "+ProjectSettings.globalize_path(path)
"""
# Ensure small UI explanatory labels wrap even when the original helper doesn't wrap.
s=s.replace('text_label(pane,"Illustrative input values. Only the suspended span responds to stiffness; guides and wraps remain prescribed.",12)','text_label(pane,"Illustrative inputs; suspended span only.",12)')
s=s.replace('text_label(pane,"No contact-force, torsion, BR articulation, plasticity or APS solution. Never use for operational approval.",12)','text_label(pane,"Prototype only: no contact / torsion / APS.",12)')
# Preserve explicit demo warning and reset on non-packing stages.
s=s.replace("if stage_pos < 8.99:", "if stage_pos < 8.99:")
p.write_text(s)
p=root/"project.godot"
p.write_text(p.read_text().replace("Transpooling Animator V1.4.2","Transpooling Animator V1.5 Physics Prototype"))
print("V1.5 geometry and span physics integration applied.")
