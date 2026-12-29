"""The app's engine, called from Python.

    from lab.engine import Engine, play_all
    e = Engine()                                      # builds it when the app's sources have changed
    hops = e.play(sound, 48000, mode='mono')          # sound: float32, full scale 1
    hops = e.play(sound, 48000, mode='poly')          # every tone that sounds (Chromatic + Poly)
    hops = e.play(sound, 48000, mode='poly', targets=[82.41, 110, ...])    # a preset

A hop: (samples heard, centre of the look, level in dB, tones). A tone: (state, hertz, target, place).
States: 0 nothing, 1 tracked, 2 ambiguous (another string has the same target), 3 sounds, but how high cannot be told.
Mono: always one tone. Poly with targets: one for each target, in their order. Poly without: only those that sound.

Linux and macOS: a shared library made with c++. Windows: no compiler is needed but the Android NDK that the app
is built with; it makes bare machine code (the same compiler and math library as in the app), which is laid into
memory and called. No emulator, nothing is installed."""
import ctypes, glob, hashlib, os, re, struct, subprocess, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from . import paths

HERE = Path(__file__).resolve().parent / 'cpp'
WINDOWS = os.name == 'nt'
GAIN = 15.5                                     # the microphone path of the app: everything it hears times this, and nothing else
STILL = 'inline float applySmoothPreGainBlock(float* x, std::size_t n, float gain, float, float, int&) noexcept { for (std::size_t i = 0; i < n; ++i) x[i] *= gain; return gain; }\n'
GATE = {0: -66.0, 1: -68.0}                     # by strong
HEAP = 160 << 20


class Args(ctypes.Structure):
    _fields_ = [('heap', ctypes.c_void_p), ('heapSize', ctypes.c_longlong), ('x', ctypes.c_void_p), ('n', ctypes.c_longlong),
                ('rate', ctypes.c_double), ('a4', ctypes.c_double), ('gate', ctypes.c_double), ('locked', ctypes.c_double), ('gain', ctypes.c_double),
                ('mode', ctypes.c_longlong), ('strong', ctypes.c_longlong), ('strings', ctypes.c_longlong), ('block', ctypes.c_longlong), ('fresh', ctypes.c_longlong),
                ('targets', ctypes.c_double * 49), ('out', ctypes.c_void_p), ('outRoom', ctypes.c_longlong), ('outCount', ctypes.c_longlong),
                ('rows', ctypes.c_void_p * 2), ('rowsRoom', ctypes.c_longlong), ('rowsCount', ctypes.c_longlong * 2), ('clip', ctypes.c_longlong), ('every', ctypes.c_longlong)]


# ---- building ----

def ndk():
    if paths.NDK:
        return Path(paths.NDK)
    roots = [os.environ.get('ANDROID_HOME'), os.environ.get('ANDROID_SDK_ROOT'), 'D:/Android/Sdk', os.path.expandvars('%LOCALAPPDATA%/Android/Sdk')]
    found = sorted(p for r in roots if r for p in glob.glob(r + '/ndk/*'))
    if not found:
        sys.exit('No Android NDK found. Set ndk = "..." in lab.toml.')
    return Path(found[-1])


def sources(cpp):
    """The engine's own list of files, without the queue between the phone's threads."""
    return [cpp / f for f in re.findall(r'^\s+(\S+\.cpp)', (cpp / 'core_sources.cmake').read_text(), re.M) if f != 'realtime_tuner.cpp']


def build(cpp=None, flags=(), door='door.cc'):
    """Path of the engine built from this folder of sources (the app's by default), called through this file of cpp/."""
    cpp = Path(cpp or paths.CPP)
    paths.need(cpp / 'tuner.hpp', "The app's engine")
    files = sorted(p for p in cpp.rglob('*') if p.suffix in ('.cpp', '.hpp', '.inc', '.cmake')) + sorted(HERE.glob('*')) + [Path(__file__)]
    h = hashlib.sha256(' '.join([door, *flags]).encode())
    for p in files:
        h.update(p.name.encode() + p.read_bytes().replace(b'\r\n', b'\n'))
    d = paths.DATA / 'build' / h.hexdigest()[:16]
    out = d / ('engine.bare' if WINDOWS else 'engine.so')
    if out.exists():
        return out
    work = d.with_name(f'{d.name}.{os.getpid()}')
    work.mkdir(parents=True, exist_ok=True)
    bridge = (cpp / 'android_jni_bridge.cpp').read_text(encoding='utf-8').replace('\r\n', '\n')
    moving = re.search(r'inline float applySmoothPreGainBlock\(.*?\n}\n', bridge, re.S)     # up to the first 0.3.1-dev1
    (work / 'pregain.inc').write_text(moving[0] if moving else STILL, encoding='utf-8')
    usual = ['-std=c++17', '-fno-math-errno', '-w', f'-I{cpp}', f'-I{work}', *flags]
    if not any(f.startswith('-O') for f in flags):
        usual.append('-O2')
    todo = sources(cpp) + [HERE / door]
    if WINDOWS:
        tool = ndk() / 'toolchains/llvm/prebuilt/windows-x86_64'
        lib = tool / 'sysroot/usr/lib/x86_64-linux-android'
        cc = [str(tool / 'bin/clang++.exe'), '--target=x86_64-linux-android34', '-DLAB_BARE', '-fno-exceptions', '-fno-rtti', '-fno-threadsafe-statics',
              '-fno-stack-protector', '-mno-red-zone', '-fPIC', '-Dthread_local=', *usual]
        def one(p):
            o = work / (p.stem + '.o')
            return subprocess.Popen(cc + (['-fno-builtin'] if p.parent == HERE else ['-include', str(HERE / 'trap.hpp')]) + ['-c', str(p), '-o', str(o)]), o
        objects = []
        for i in range(0, len(todo), max(1, paths.JOBS)):
            run = [one(p) for p in todo[i:i + max(1, paths.JOBS)]]
            if any(p.wait() for p, _ in run):
                sys.exit('The engine could not be compiled.')
            objects += [str(o) for _, o in run]
        rt = sorted(glob.glob(str(tool / 'lib/clang/*/lib/linux/libclang_rt.builtins-x86_64-android.a')))[-1]
        subprocess.run([str(tool / 'bin/ld.lld.exe'), '-static', '--no-pie', '--image-base=0x200000000000', '-z', 'norelro', '--gc-sections', '-e', 'door', '-o', str(work / out.name),
                        *objects, str(lib / 'libc++_static.a'), str(lib / 'libc++abi.a'), str(lib / 'libm.a'), rt], check=True)
    else:
        cxx = paths.CXX or os.environ.get('CXX') or 'c++'
        subprocess.run([cxx, '-shared', '-fPIC', '-fvisibility=hidden', *usual, *map(str, todo), '-o', str(work / out.name)], check=True)
    d.mkdir(parents=True, exist_ok=True)
    os.replace(work / out.name, out)
    for p in work.iterdir():
        p.unlink()
    work.rmdir()
    return out


def _lay(path):
    """Bare machine code into memory at the place it was made for; its doorway."""
    b = Path(path).read_bytes()
    entry, heads = struct.unpack_from('<QQ', b, 24)
    parts = []
    for i in range(struct.unpack_from('<H', b, 56)[0]):
        kind, _, off, at, _, size, room, _ = struct.unpack_from('<IIQQQQQQ', b, heads + 56 * i)
        if kind == 1:
            parts.append((off, at, size, room))
    base = parts[0][1]
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.VirtualAlloc.restype = ctypes.c_void_p
    k.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32]
    if k.VirtualAlloc(base, max(at + room for _, at, _, room in parts) - base, 0x3000, 0x40) != base:
        sys.exit('No room in memory for the engine; one engine for each process.')
    for off, at, size, _ in parts:
        d = b[off:off + size]
        for r in range(8):      # the C library's stack guard lies in thread memory that Windows does not have: 0 instead
            for rex, zero in ((0x48, bytes([0x48, 0x31, 0xc0 | r << 3 | r])), (0x4c, bytes([0x4d, 0x31, 0xc0 | r << 3 | r]))):
                d = d.replace(bytes([0x64, rex, 0x8b, 0x04 | r << 3, 0x25, 0x28, 0, 0, 0]), zero + b'\x90' * 6)
        ctypes.memmove(at, d, size)
    return entry


# ---- playing ----

class Door:
    """Machine code made by build(), called with numbers in a structure whose first fields are heap and heapSize."""

    def __init__(self, path, args):
        kind = ctypes.CFUNCTYPE(ctypes.c_longlong, ctypes.c_longlong, ctypes.POINTER(args))
        if WINDOWS:
            self.door = kind(_lay(path))
        else:
            self.lib = ctypes.CDLL(str(path))
            self.door = kind(('door', self.lib))
        self.a = args()
        self.heap = np.zeros(HEAP if WINDOWS else 128, np.uint8)
        h = self.heap.ctypes.data
        self.a.heap, self.a.heapSize = h + (-h) % 64, len(self.heap) - 64
        self.seconds = 0.0                      # processor time of the last call
        self.call(0)

    def call(self, what):
        """in a thread with a large stack"""
        def go():
            t = time.thread_time()
            self.door(what, ctypes.byref(self.a))
            self.seconds = time.thread_time() - t
        old = threading.stack_size(64 << 20)
        t = threading.Thread(target=go)
        t.start()
        threading.stack_size(old)
        t.join()


class Engine(Door):
    """One engine in this process. On Windows a second one needs a process of its own (play_all does that)."""

    def __init__(self, cpp=None, path=None):
        super().__init__(path or build(cpp), Args)
        self.out = np.zeros(1 << 16)

    def raw(self, x, rate, mode='mono', targets=(), a4=440.0, strong=0, gate=None, locked=0.0, gain=0.0, block=256, fresh=True):
        """The hops as one row of numbers, see door.cc. gain=GAIN: through the app's microphone path."""
        a, poly = self.a, mode == 'poly'
        x = np.ascontiguousarray(x, '<f4')
        if not (8000 <= rate <= 192000 and 380 <= a4 <= 500 and (len(targets) == 0 or (2 <= len(targets) <= 8 if poly else len(targets) <= 49)) and all(13.5 <= t <= 4900 for t in targets)):
            raise ValueError('the engine would refuse this')
        room = (len(x) // max(1, rate // 60) + 8) * (4 + 4 * (8 if poly else 1))
        if len(self.out) < room:
            self.out = np.zeros(room)
        a.x, a.n, a.rate, a.a4, a.gate, a.locked, a.gain = x.ctypes.data, len(x), rate, a4, GATE[int(bool(strong))] if gate is None else gate, locked, gain
        a.mode, a.strong, a.strings, a.block, a.fresh = poly, bool(strong), len(targets), block, bool(fresh)
        for i, t in enumerate(targets):
            a.targets[i] = t
        a.out, a.outRoom, a.outCount = self.out.ctypes.data, len(self.out), 0
        self.call(1)
        return self.out[:a.outCount].copy()

    def play(self, x, rate, **how):
        return hops(self.raw(x, rate, **how))


def hops(o):
    o, r, i = o.tolist(), [], 0
    while i < len(o):
        n = int(o[i + 3])
        r.append((int(o[i]), int(o[i + 1]), o[i + 2], [(int(o[j]), o[j + 1], o[j + 2], int(o[j + 3])) for j in range(i + 4, i + 4 + 4 * n, 4)]))
        i += 4 + 4 * n
    return r


_E = None


def _start(path):
    global _E
    _E = Engine(path=path)


def _one(job):
    file, offset, count, rate, how = job
    x = np.fromfile(file, '<f4', count, offset=4 * offset)
    r = _E.raw(x, rate, **how)
    return r, _E.seconds


def play_all(jobs, cpp=None, processes=None):
    """jobs: (file of float32, offset, count, rate, how) ... ; yields (row of numbers, processor seconds) in the same order."""
    path = build(cpp)
    with ProcessPoolExecutor(processes or paths.JOBS, initializer=_start, initargs=(path,)) as ex:
        yield from ex.map(_one, jobs, chunksize=1)
