import unreal

names = [n for n in dir(unreal) if n.startswith("MaterialExpression")]
for n in names:
    low = n.lower()
    if any(k in low for k in ("less", "greater", "step", "if", "smooth", "clamp", "saturate", "one_minus", "lerp", "linearinterp")):
        print(n)
