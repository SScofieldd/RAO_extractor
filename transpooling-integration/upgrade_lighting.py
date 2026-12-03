from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise SystemExit("Lighting patch anchor mismatch: "+old[:80])
    s=s.replace(old,new,1)
replace("var dj_glow: StandardMaterial3D", """var dj_glows: Array[StandardMaterial3D] = []
var dj_wash: Array[OmniLight3D] = []
var dj_light_clock: float = 0.0
const DJ_COLORS = [Color("ff193e"), Color("20ff58"), Color("358aff"), Color("20f5ff"), Color("ffba38"), Color("e749ff")]
const DJ_LAMP_COUNT = 48""")
start=s.index("\tdj_glow=StandardMaterial3D.new()")
end=s.index("\tdj_ring.visible=false",start)
s=s[:start]+"""	# Unshaded, enlarged visible emitters work in WebGL compatibility without bloom.
	for i in range(DJ_COLORS.size()):
		var glow=StandardMaterial3D.new()
		glow.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		glow.albedo_color=DJ_COLORS[i]
		glow.emission_enabled=true
		glow.emission=DJ_COLORS[i]
		glow.emission_energy_multiplier=1.8
		dj_glows.append(glow)
	for i in range(DJ_LAMP_COUNT):
		var a=TAU_F*i/float(DJ_LAMP_COUNT)
		var lamp=box(dj_ring,"Bright LED fixture",Vector3.ZERO,Vector3(0.38,0.24,0.65),"white")
		lamp.material_override=dj_glows[i % DJ_COLORS.size()]
		lamp.rotation.y=-a
	for i in range(4):
		var wash=OmniLight3D.new()
		carousel.add_child(wash)
		wash.name="DJ colour wash %d" % i
		wash.omni_range=8.0
		wash.omni_attenuation=1.3
		wash.shadow_enabled=false
		wash.visible=false
		dj_wash.append(wash)
"""+s[end:]
start=s.index("\tif dj_ring.visible:",s.index("func update_cinematic_audio"))
end=s.index("\tif cinematic and",start)
s=s[:start]+"""	for wash in dj_wash:
		wash.visible=dj_ring.visible
	if dj_ring.visible:
		var strength: float=clampf(float(dj.get("level")),0.0,1.0)
		var brightness: float=float(dj.get("light_brightness"))
		var scheme: int=int(dj.get("light_scheme"))
		var moving: bool=absf(dj_omega)>0.0005
		if moving: dj_light_clock+=delta
		# Slow smooth colour chase stays visible even if browser audio analysis is silent.
		var offset: int=int(floor(dj_light_clock*0.65))
		var pulse: float=0.85+0.15*sin(dj_light_clock*2.0)+0.45*strength
		for i in range(dj_glows.size()):
			dj_glows[i].emission_energy_multiplier=brightness*(1.8+2.8*strength)
		for i in range(DJ_LAMP_COUNT):
			var a: float=TAU_F*i/float(DJ_LAMP_COUNT)
			var lamp=dj_ring.get_child(i) as MeshInstance3D
			lamp.position=Vector3(cos(a)*(carousel_outer-0.12),1.60,sin(a)*(carousel_outer-0.12))
			var color_index: int=dj_colour_index(i/4+offset,scheme)
			lamp.material_override=dj_glows[color_index]
		for i in range(dj_wash.size()):
			var a: float=TAU_F*i/float(dj_wash.size())+dj_light_clock*0.18
			var wash: OmniLight3D=dj_wash[i]
			wash.position=Vector3(cos(a)*carousel_outer*0.72,3.05,sin(a)*carousel_outer*0.72)
			wash.light_color=DJ_COLORS[dj_colour_index(i+offset,scheme)]
			wash.light_energy=brightness*4.5*pulse
"""+s[end:]
s+="""\nfunc dj_colour_index(index: int, scheme: int) -> int:
	match scheme:
		1: return index % 2
		2: return 2+index % 2
		3: return 0
		4: return 1
		_: return index % DJ_COLORS.size()
"""
# Explicit integer grouping instead of an implicit float-to-int conversion.
s=s.replace("dj_colour_index(i/4+offset,scheme)","dj_colour_index(floori(float(i)/4.0)+offset,scheme)")
p.write_text(s)
p=root/"carousel_dj.gd"
s=p.read_text()
s=s.replace("var lights_enabled: bool = true","var lights_enabled: bool = true\nvar light_brightness: float = 1.4\nvar light_scheme: int = 0")
s=s.replace('glow.text="Audio-reactive rim lights"','glow.text="Bright DJ rim + colour wash"')
anchor="\tglow.toggled.connect(func(v: bool): lights_enabled=v)"
assert s.count(anchor)==1
s=s.replace(anchor,anchor+"""
	var colors=OptionButton.new()
	for option in ["Multicolour", "Red + green", "Blue + cyan", "Red only", "Green only"]:
		colors.add_item(option)
	parent.add_child(colors)
	colors.select(light_scheme)
	colors.item_selected.connect(func(i: int): light_scheme=i)
	var bright_label=Label.new()
	bright_label.text="DJ light brightness — 140%"
	parent.add_child(bright_label)
	var bright=HSlider.new()
	bright.min_value=0.4
	bright.max_value=2.5
	bright.step=0.05
	bright.value=light_brightness
	bright.focus_mode=Control.FOCUS_NONE
	parent.add_child(bright)
	bright.value_changed.connect(func(v: float):
		light_brightness=v
		bright_label.text="DJ light brightness — %d%%" % roundi(v*100.0))
""")
p.write_text(s)
p=root/"project.godot"
p.write_text(p.read_text().replace("Transpooling Animator V1.4.1","Transpooling Animator V1.4.2"))
print("V1.4.2 lighting patch applied")
