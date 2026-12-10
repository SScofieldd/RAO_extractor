extends SceneTree
const Rod=preload("res://elastic_rod.gd")
func _initialize() -> void:
	var a: Array[Vector3]=[Vector3(0,0,0),Vector3(4,-0.5,0),Vector3(8,0,0)]
	var rod=Rod.new()
	var p: Array[Vector3]=[]
	for i in range(120):
		p=rod.solve(a,100000.0,50.0,35.0,0.03)
	if p.size()<5 or not p[0].is_equal_approx(a[0]) or not p[-1].is_equal_approx(a[-1]):
		push_error("Rod boundary condition failed")
		quit(1)
		return
	for v in p:
		if not v.is_finite():
			push_error("Rod finite check failed")
			quit(1)
			return
	var k: float=Rod.curvature(Vector3(1,0,0),Vector3(0,1,0),Vector3(-1,0,0))
	if absf(k-1.0)>0.00001:
		push_error("Circle curvature check failed")
		quit(1)
		return
	print("Rod smoke: fixed endpoints, finite geometry, unit-circle curvature passed. Tension estimate ",rod.max_tension_kn)
	quit()
