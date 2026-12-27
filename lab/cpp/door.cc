// The app's whole engine as one function that Python calls: sound in, what the screen would be told out.
// It is compiled from the sources of the app as they are (see ../engine.py). On Linux and macOS it is an
// ordinary shared library. On Windows, where this project has no compiler of its own, the Android NDK makes
// bare machine code of it, which ../engine.py lays into memory and calls (bare.hpp).
#include "bare.hpp"
#include "tuner.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <new>

struct Args {
    unsigned char* heap; long long heapSize;                    // LAB_BARE only
    const float* x; long long n;                                // sound, mono
    double rate, a4, gate, locked, gain;                        // gain: that of the app's microphone path, 0: the sound as it is
    long long mode, strong, strings, block, fresh;              // mode 0 Mono, 1 Poly; fresh 0: the engine of the last clip goes on
    double targets[49];
    double* out; long long outRoom, outCount;
    unsigned char* rows[2]; long long rowsRoom, rowsCount[2];   // LAB_TEACH only, see ../teach/hooks.py
    long long clip, every;
};

using namespace model110;


namespace {

// The microphone path of the app: a fixed gain that gives way before the sound would clip.
// engine.py cuts it out of the android_jni_bridge.cpp of the app at every build.
#include "pregain.inc"

Args* now = nullptr;
double* at = nullptr;

// One hop: samples heard, centre of the look, rms in dB, how many follow; for each: state, hertz, target, place.
void told(const Frame& f, void*) {
    const std::size_t n = now->mode ? f.stringCount : 1;
    if (at + 4 + 4 * n > now->out + now->outRoom) return;
    *at++ = static_cast<double>(f.inputSamples);
    *at++ = static_cast<double>(f.centerSample);
    *at++ = f.rmsDbfs;
    *at++ = static_cast<double>(n);
    for (std::size_t i = 0; i < n; ++i) {
        const Pitch& p = now->mode ? f.strings[i] : f.mono;
        *at++ = static_cast<double>(static_cast<int>(p.detection));
        *at++ = p.detection == Detection::missing ? 0.0 : p.hz;
        *at++ = p.targetHz;
        *at++ = static_cast<double>(p.place);
    }
}

Tuner* tuner = nullptr;
float gain = 0.0f;
int hold = 0;

__attribute__((noinline)) void play(Args* a) {
    Config c;
    c.sampleRate = static_cast<int>(a->rate);
    c.mode = a->mode ? Mode::poly : Mode::mono;
    c.noiseSuppression = a->strong ? NoiseSuppression::strong : NoiseSuppression::standard;
    c.referenceHz = a->a4;
    c.gateDbfs = a->gate;
    c.lockedTargetHz = a->locked;
    c.stringCount = static_cast<std::size_t>(a->strings);
    for (std::size_t i = 0; i < c.stringCount; ++i) c.targetsHz[i] = a->targets[i];
    if (a->fresh || !tuner) { delete tuner; tuner = new Tuner(c); gain = static_cast<float>(a->gain); hold = 0; }
    else tuner->updateConfig(c);
    now = a;
    at = a->out;
    float part[4096];
    const long long block = std::clamp(a->block, 1LL, 4096LL);
    for (long long i = 0; i < a->n; i += block) {
        const std::size_t m = static_cast<std::size_t>(std::min(block, a->n - i));
        std::memcpy(part, a->x + i, m * sizeof(float));
        if (a->gain > 0.0) {
            float top = 0.0f;
            for (std::size_t j = 0; j < m; ++j) top = std::max(top, std::abs(part[j]));
            gain = applySmoothPreGainBlock(part, m, gain, static_cast<float>(a->gain), top, hold);
        }
        tuner->push(part, m, told, nullptr);
    }
    a->outCount = at - a->out;
}

}  // namespace

#ifdef LAB_TEACH
// What the engine asked its nets, and what it knew, for ../teach: which 0 a question, 1 a tone or an idea at the end of a hop.
long long labEvery() noexcept { return now && now->rowsRoom ? now->every : 0; }
void labTell(int which, const float (&head)[8], const void* facts, std::size_t n) noexcept {
    if (!now || now->rowsCount[which] + 32 + static_cast<long long>(n) > now->rowsRoom) return;
    unsigned char* p = now->rows[which] + now->rowsCount[which];
    std::memcpy(p, head, 32);
    const float clip = static_cast<float>(now->clip);
    std::memcpy(p, &clip, 4);
    std::memcpy(p + 32, facts, n);
    now->rowsCount[which] += 32 + static_cast<long long>(n);
}
#endif

DOOR(long long what, Args* a) {
    stack();
    if (what == 0) begin(a->heap, a->heapSize); else play(a);
    return 0;
}
