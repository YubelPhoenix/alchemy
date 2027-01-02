"""Keep the scene watch strict about visible overlaps and continuous crowding."""
import importlib.util
import struct
from pathlib import Path
W = Path(__file__).resolve().parents[1]/"ashfall_devkit"/"watch"
spec = importlib.util.spec_from_file_location("scenewatch", W/"scenewatch.py")
watch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watch)

def person(i, x, z, seen=True):
    return dict(id=i,x=x,y=0,z=z,facing=0,seen=seen,wall=False)

def sample(t, p, camera=(100,100), busy=True):
    return dict(t=t/5,busy=busy,box=None,windows=0,speaker=-1,camera=camera,scene="Test",people=p)

def kinds(samples):
    return {kind for kind, _, _ in watch.judge(samples)}

def test_real_visible_actor_overlap():
    p=[person(1,100,100),person(8,101,100)]
    assert "overlap" in kinds([sample(i,p) for i in range(6)])

def test_off_camera_parking_not_overlap():
    p=[person(3,8,8),person(24,8,8)]
    assert "overlap" not in kinds([sample(i,p,camera=(320,244)) for i in range(6)])

def test_camera_unknown_is_conservative():
    p=[person(3,8,8),person(24,8,8)]
    assert "overlap" in kinds([sample(i,p,camera=None) for i in range(6)])

def test_continuous_crowd_detected():
    p=[person(1,100,100),person(8,115,100)]
    assert "crowded" in kinds([sample(i,p) for i in range(38)])

def test_separate_crowding_bouts_do_not_accumulate():
    near=[person(1,100,100),person(8,115,100)]
    far=[person(1,100,100),person(8,145,100)]
    samples=[sample(i,near if i<24 or i>=28 else far) for i in range(53)]
    assert "crowded" not in kinds(samples)

def test_idle_resets_crowding():
    p=[person(1,100,100),person(8,115,100)]
    assert "crowded" not in kinds([sample(i,p,busy=not 23<=i<26) for i in range(50)])

def test_hidden_layer_is_not_visible():
    # Load just the helper, with source-backed struct layout; do not require
    # the diagnostic ROM or emulator for this host regression.
    import ast
    src=ast.parse((W/"play.py").read_text())
    func=next(n for n in src.body if isinstance(n,ast.FunctionDef) and n.name=="fully_transparent_sprite")
    env={"struct":struct}
    exec(compile(ast.Module(body=[func],type_ignores=[]),str(W/"play.py"),"exec"),env)
    check=env["fully_transparent_sprite"]
    sprite=0x02010000; layer=0x02011000; other=0x02012000
    data={sprite+0x27:bytes([1])+struct.pack("<4I",layer,0,0,0),layer+5:bytes([15]),other+5:bytes([0])}
    read=lambda adr,n: data[adr]
    assert check(read,sprite)
    data[sprite+0x27]=bytes([2])+struct.pack("<4I",layer,other,0,0)
    assert not check(read,sprite)
    data[sprite+0x27]=bytes([0])+bytes(16)
    assert not check(read,sprite)
    data[sprite+0x27]=bytes([2])+struct.pack("<4I",layer,0,0,0)
    assert not check(read,sprite)

def test_terrain_climb_still_detected_off_camera():
    a=[person(1,8,8)]
    b=[dict(person(1,12,8),y=24)]
    assert "climbs" in kinds([sample(0,a,camera=(320,244)),sample(1,b,camera=(320,244))])


def test_required_completion_cannot_false_pass():
    class Game:
        def flag(self, f): return f == "won"
    g = Game()
    watch.check_completion({"scene":"Test","expect_on":["won"]},g,{"scene":"Test"})
    for spec in ({"scene":"Test","expect_on":["won","resolved"]}, {"scene":"Test","expect_exit":True}):
        try:
            watch.check_completion(spec,g,{"scene":"Test"})
        except RuntimeError:
            pass
        else:
            raise AssertionError("uncompleted scene falsely passed")
    watch.check_completion({"scene":"Test","expect_exit":True},g,{"scene":"sequence 104"})
