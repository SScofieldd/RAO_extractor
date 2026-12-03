from pathlib import Path
import sys

p = Path(sys.argv[1]) / "world.gd"
s = p.read_text()
old = """	quality.item_selected.connect(func(i: int):
		match i:
			0: get_viewport().msaa_3d=Viewport.MSAA_DISABLED
			1: get_viewport().msaa_3d=Viewport.MSAA_2X
			2: get_viewport().msaa_3d=Viewport.MSAA_4X)"""
new = "	quality.item_selected.connect(set_web_antialiasing)"
assert s.count(old) == 1, "Unexpected AA selector source; stop build"
s = s.replace(old, new, 1)
s += """

func set_web_antialiasing(index: int) -> void:
	if index == 0:
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	elif index == 1:
		get_viewport().msaa_3d = Viewport.MSAA_2X
	elif index == 2:
		get_viewport().msaa_3d = Viewport.MSAA_4X
"""
p.write_text(s)
print("Fixed Godot 4.5.1 AA selector parser error.")
