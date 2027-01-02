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


def test_input_waits_until_fresh_map_is_ready():
    from types import SimpleNamespace
    class Game:
        frames = 0
        def scene(self): return 'Test'
        def person(self, i): return SimpleNamespace(seen=self.frames>=3, x=40, z=40)
        def busy(self): return self.frames < 7
        def run(self, n): self.frames += n
    g=Game()
    watch.await_input_ready(g,'Test',10)
    assert g.frames == 7
    try:
        watch.await_input_ready(Game(),'Test',6)
    except RuntimeError:
        pass
    else:
        raise AssertionError('input permitted before player control')


def test_sarah_return_setup_is_narrow():
    pending='FLAG_DARK_SARAH_PENDING'
    stage='FLAG_DARK_SARAH_STAGE_BIT0'
    spec=dict(scene='Kalay',entrance=93,fresh=True,result=1,sarah_return=True,
              on=[pending,stage,'FLAG_KALAY_REACHED'])
    assert watch.sarah_return_flags(spec)==(pending,stage)
    for invalid in (dict(spec, fresh=False),dict(spec, result=0),dict(spec, entrance=1),dict(spec,on=[stage])):
        try:
            watch.sarah_return_flags(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid battle return accepted')
    assert watch.sarah_return_flags(dict(spec,sarah_return=False))==()


def test_sarah_restore_at_load_boundary_preserves_other_flags():
    import ast
    tree=ast.parse((W/'play.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Game')
    func=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='walk_in')
    base=0x02000040
    names={'FLAG_KEEP_PARTY_POSITION':0x109,'FLAG_DARK_SARAH_PENDING':0x8e6,
           'FLAG_DARK_SARAH_STAGE_BIT0':0x8e8,'FLAG_DARK_SARAH_STAGE_BIT1':0x8eb}
    env={'FLAGBITS':base,'flag':names.__getitem__}
    exec(compile(ast.Module(body=[func],type_ignores=[]),str(W/'play.py'),'exec'),env)
    class Fake:
        frames=0
        def __init__(self):
            self.data={base+(0x109>>3):0x82,base+(0x8e6>>3):0x01,base+(0x8e8>>3):0x80}
        def scene(self): return 'Kalay'
        def run(self,n): self.frames+=n
        def rd(self,a,n): return bytes([self.data.get(a,0)])
        def _cmd(self,command):
            op,a,v=command.split()
            assert op=='write'
            self.data[int(a,16)]=int(v,16)
        def field(self): return True
        def person(self,i): return True
    g=Fake()
    env['walk_in'](g,'Kalay',('FLAG_DARK_SARAH_PENDING','FLAG_DARK_SARAH_STAGE_BIT0'))
    assert g.data[base+(0x109>>3)]==0x80
    assert g.data[base+(0x8e6>>3)]==0x41
    assert g.data[base+(0x8e8>>3)]==0x81
    g=Fake()
    env['walk_in'](g,'Kalay')
    assert g.data[base+(0x8e6>>3)]==0x01 and g.data[base+(0x8e8>>3)]==0x80



def test_field_transition_still_busy_is_not_a_pass():
    # A map change used to bypass the same-scene "no end" guard even if
    # the destination was still busy and control had not been observed.
    a = sample(0, [], busy=True)
    b = dict(sample(1, [], busy=True), scene="Destination")
    assert "no end" in kinds([a, b])


def test_timeout_reports_observation_not_permanent_softlock():
    a = sample(0, [], busy=True)
    b = dict(sample(5, [], busy=True), windows=1)
    findings = watch.judge([a, b])
    msg = next(text for kind, _, text in findings if kind == "no end")
    assert "final sample" in msg and "windows=1" in msg
    assert "never" not in msg


def test_battle_transition_is_not_field_timeout():
    a = sample(0, [], busy=True)
    b = dict(sample(1, [], busy=True), scene="sequence 104")
    assert "no end" not in kinds([a, b])


def test_old_idle_windows_do_not_establish_terminal_lingering():
    # Earlier idle samples cannot substitute for consecutive final samples.
    samples = [dict(sample(i, [], busy=False), windows=1) for i in range(3)]
    samples.extend([sample(3, [], busy=True),
                    dict(sample(4, [], busy=False), windows=1)])
    assert "left up" not in kinds(samples)


def test_consecutive_terminal_windows_still_reported():
    samples = [sample(0, [], busy=True)]
    samples.extend(dict(sample(i, [], busy=False), windows=1) for i in range(1, 4))
    assert "left up" in kinds(samples)


def test_field_menu_is_diagnostic_failure_not_event_wait():
    class Game:
        opened = False
        def flag(self, name):
            assert name == "FLAG_MENU_OPEN"
            return self.opened
        def frame(self): return ["menu"]
    game = Game()
    spec = {"scene": "Test", "talk_target": {"slot": 8}}
    frames = []
    watch.reject_field_menu(game, spec, frames)
    game.opened = True
    watch.reject_field_menu(game, {"scene": "IntentionalMenu"}, frames)
    try:
        watch.reject_field_menu(game, spec, frames, 1.2)
    except RuntimeError as e:
        assert "diagnostic talk missed" in str(e) and "not an event timeout" in str(e)
        assert frames == [(1.2, ["menu"])]
    else:
        raise AssertionError("field menu treated as a talk event")


def test_talk_approach_uses_live_actor_position_even_if_invisible():
    from types import SimpleNamespace
    class Game:
        def __init__(self):
            self.player = SimpleNamespace(x=232, y=0, z=176, facing=0x4000)
            self.target = SimpleNamespace(x=232, y=0, z=160, seen=False)
            self.steps = 0
        def scene(self): return "Test"
        def flag(self, name): return False
        def busy(self): return False
        def person(self, slot): return self.player if slot == 0 else self.target if slot == 8 else None
        def hold(self, keys, frames):
            assert keys == ["UP"] and frames == 1
            # Match native run #9's contact and gradual rotation:
            # blocked from 14.51 pixels, facing changes 0x1000 per frame.
            self.player.z = max(174.51, self.player.z-0.5)
            self.player.facing = (self.player.facing-0x1000) & 0xffff
            self.steps += 1
    game = Game()
    spec = {"scene": "Test", "talk_target": {"slot": 8, "key": "UP", "within": 16}}
    watch.approach_talk_target(game, spec)
    assert game.steps == 8 and game.player.z == 174.51
    assert game.player.facing == 0xc000
    assert watch.talk_alignment(game, spec)[-1]
    game.player.facing = 0
    assert not watch.talk_alignment(game, spec)[-1]
    game = Game()
    game.target = None
    try:
        watch.approach_talk_target(game, spec)
    except RuntimeError as e:
        assert "unavailable" in str(e)
    else:
        raise AssertionError("absent talk actor was treated as a valid input")
