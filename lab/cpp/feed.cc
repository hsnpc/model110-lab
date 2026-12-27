// Examples that teach the scale of Mono (Yardstick), for ../teach/mono.py.
// Out of recorded single notes and made strings it lays together what a listener meets: a note alone, over others that still
// ring, struck together with others, with a hand or the body of the instrument in it, room noise, hum, a small microphone,
// another room; or nothing new at all: a knock, or strings that beat against each other. The app's own code then finds the
// lines, proposes notes and describes each of them. The same seed gives the same examples.
#include "bare.hpp"
#include "dsp/front_end.hpp"
#include "mono/yardstick.hpp"
#include <algorithm>
#include <cmath>
#include <random>

using namespace model110;
using namespace model110::detail;

struct Clip { const float* x; long long n; double rate, hz, seconds, also; long long onset, struck; };     // struck: plucked strings and pianos
struct Group { std::int32_t clip, kind, count, with; float hz, tau, share, also; };                      // kind 0 alone, 1 over others, 2 nothing new, 3 a made string

struct Args {
    unsigned char* heap; long long heapSize;
    const Clip* clips; long long count;
    long long from, step, per, seed;                // examples from, from + step, ... of count * per
    double strings, together;                       // how often a made string is taken, how often others are struck along
    Group* groups; unsigned char* inputs; float* notes; long long done;
    const float* sound; long long samples; double rate; float* out;         // the app's way from the microphone's rate to its own
};

namespace {

constexpr std::size_t proposals = 16;
using Rng = std::mt19937;
double uniform(Rng& g, double lo, double hi) { return lo + (hi - lo) * (g() / 4294967296.0); }

// A stiff string that nobody recorded: plucked anywhere, on any body.
struct Made {
    struct Part { double f, s, d, ph; };
    std::vector<Part> part;
    double bend;
    Made(Rng& g, double hz, double rate) {
        std::normal_distribution<double> nd;
        const double stiff = std::pow(10, uniform(g, -5, -3.45)), at = uniform(g, .03, .5), slope = uniform(g, 0, 1) < .18 ? uniform(g, 2, 12) : uniform(g, 0, 1.6);
        const double rough = uniform(g, 0, 9), life = uniform(g, .25, 4), k0 = uniform(g, 4, 40);
        bend = uniform(g, 0, 1) < .3 ? uniform(g, 0, .006) : 0;
        for (int k = 1; k <= 80; ++k) {
            const double f = k * hz * std::sqrt(1 + stiff * k * k);
            if (f > rate * .45) break;
            part.push_back({f, std::abs(std::sin(3.14159265 * k * at)) * std::pow(k, -slope) * std::pow(10, rough * nd(g) / 20), life / (1 + k * k / (k0 * k0)), uniform(g, 0, 6.28)});
        }
    }
    // the stretch that begins this long after the pluck
    void add(std::vector<float>& out, double from, double rate, double gain, std::size_t count = 0) const {
        if (!count) count = out.size();
        const std::size_t first = from < 0 ? static_cast<std::size_t>(std::ceil(-from * rate)) : 0;
        if (first >= count) return;
        const double x0 = first / rate + from;
        for (const Part& p : part) {
            const double w = 6.2831853 * p.f / rate, fall = std::exp(-1 / (rate * p.d));
            double size = gain * p.s * std::exp(-x0 / p.d);
            if (bend) {
                double y = p.ph + w * first;
                for (std::size_t i = first; i < count; ++i) {
                    const double x = i / rate + from;
                    y += w * (1 + bend * std::exp(-x / .08));
                    out[i] += static_cast<float>(size * std::min(1., x / .003) * std::sin(y));
                    size *= fall;
                }
                continue;
            }
            const double tc = std::cos(w), ts = std::sin(w);
            double c = std::cos(p.ph + w * first), z = std::sin(p.ph + w * first);
            for (std::size_t i = first; i < count; ++i) {
                const double u = c * tc - z * ts;
                z = c * ts + z * tc;
                c = u;
                out[i] += static_cast<float>(size * std::min(1., (i / rate + from) / .003) * z);
                size *= fall;
            }
        }
    }
};

// Strings of one instrument stand in simple ratios, more or less exactly.
double simple(Rng& g) {
    static const double r[] = {3. / 4, 3. / 4, 4. / 3, 4. / 3, 2. / 3, 3. / 2, 4. / 5, 5. / 4, 1. / 2, 2, 5. / 3, 3. / 5, 1. / 3, 3, 8. / 9, 9. / 8, 9. / 16, 16. / 9, 3. / 8, 8. / 3, 1. / 4, 4};
    const double off = uniform(g, 0, 1) < .5 ? .004 : .02;
    return r[g() % 22] * std::pow(2, uniform(g, -off, off));
}

double power(const std::vector<float>& y) { double e = 1e-12; for (float z : y) e += z * z; return e; }

// Inputs as one byte each; a few reach beyond 1.
float reach(std::size_t i) { return i == 64 + 6 ? 2.0f : i == 64 + 8 ? 8.0f : i == 64 + 13 ? 1.5f : 1.0f; }

void feed(Args* A) {
    const Clip* clip = A->clips;
    const long long clips = A->count;
    std::array<std::vector<int>, 2> byRate;
    for (int i = 0; i < static_cast<int>(clips); ++i) byRate[clip[i].rate > 13000 ? 1 : 0].push_back(i);
    constexpr std::size_t N = 8192;
    RealFft fft(N);
    std::vector<float> a(N), b(N), now(N / 2), before(N / 2), noise;
    Lines lines;
    const double taus[] = {.07, .08, .09, .10, .115, .13, .15, .175, .205, .25, .30, .36, .45, .60, .85, 1.1};
    int attempt = 0;
    A->done = 0;
    for (long long e = A->from; e < clips * A->per; e += A->step) {
        Rng g(static_cast<unsigned>(A->seed) * 1000003u + static_cast<unsigned>(e) + static_cast<unsigned>(attempt) * 777767777u);
        const auto U = [&](double lo, double hi) { return uniform(g, lo, hi); };
        const Clip& c = clip[e % clips];
        const double R = c.rate;
        const int kind = attempt || U(0, 1) < .18 ? 2 : U(0, 1) < .5 ? 1 : 0;
        const bool beats = kind == 2 && (attempt || U(0, 1) < .5);
        // how long after the pluck the listener looks
        double t = taus[(e / clips * 5 + e % clips) % 16] + U(-.008, .008);
        if (t > c.seconds - .01) t = U(.08, std::max(.09, c.seconds - .01));
        const bool made = kind != 2 && U(0, 1) < A->strings;
        if (made && t > 1.1) t = U(.08, 1.1);
        const bool creeping = !made && t < .33 && U(0, 1) < .2;
        const double w = creeping ? .340 : std::clamp(t - .010, .055, .340);
        const std::size_t W = static_cast<std::size_t>(w * R);
        const int end = static_cast<int>(c.onset) + static_cast<int>(t * R), pre = static_cast<int>(c.onset) - static_cast<int>(.015 * R);
        // a: what is heard now, b: what was heard just before the pluck
        std::fill(a.begin(), a.end(), 0.f);
        std::fill(b.begin(), b.end(), 0.f);
        double hz = c.hz;
        std::vector<float> own;
        if (made) { hz = 26 * std::pow(2, U(0, 6)); own.assign(W, 0.f); Made(g, hz, R).add(own, t - w, R, 1); }
        double e1 = 1e-12;
        const float* p = made ? own.data() : c.x + end - W;
        for (std::size_t i = 0; i < W; ++i) e1 += p[i] * p[i];
        const double loud = std::sqrt(e1 / W);
        if (loud < 1e-7) continue;
        if (kind != 2) for (std::size_t i = 0; i < W; ++i) a[i] += p[i];
        if (kind != 2 && !made) for (std::size_t i = 0; i < W; ++i) {
            const int j = pre - static_cast<int>(W) + static_cast<int>(i) - (creeping ? static_cast<int>((w - t) * R) : 0);
            if (j >= 0) b[i] += c.x[j];
        }
        const auto mix = [&](const std::vector<float>& x, const std::vector<float>& y, double gain) { for (std::size_t i = 0; i < W; ++i) { a[i] += static_cast<float>(gain * x[i]); b[i] += static_cast<float>(gain * y[i]); } };
        // a recorded note near this pitch that lasts long enough
        const auto like = [&](double f, double seconds) {
            const auto& pool = byRate[R > 13000 ? 1 : 0];
            const Clip* q = nullptr;
            for (int z = 0; z < 400 && !q; ++z) { const Clip& r = clip[pool[g() % pool.size()]]; if (std::abs(std::log2(r.hz / f)) < .04 && r.seconds > seconds) q = &r; }
            return q;
        };
        // strings that go on ringing and beat against each other: nothing new
        if (beats) for (int o = U(0, 1) < .3 ? 3 : 2, first = 1; o > 0; --o, first = 0) {
            const double f = first ? hz : hz * simple(g), ago = U(.25, 2), level = loud * std::pow(10, U(-14, 0) / 20);
            if (f < 20 || f > 3000) continue;
            std::vector<float> x(W, 0.f), y(W, 0.f);
            if (U(0, 1) < .5) { const Made m(g, f, R); m.add(y, ago - .015 - w, R, 1); m.add(x, ago + t - w, R, 1); }
            else {
                const Clip* q = like(f, ago + t + .03);
                if (!q) continue;
                const int je = static_cast<int>(q->onset) + static_cast<int>((ago + t - w) * R), jb = static_cast<int>(q->onset) + static_cast<int>((ago - .015 - w) * R);
                for (std::size_t i = 0; i < W; ++i) { x[i] = q->x[je + static_cast<int>(i)]; if (jb + static_cast<int>(i) >= 0) y[i] = q->x[jb + static_cast<int>(i)]; }
            }
            if (const double gain = level / std::sqrt(power(y) / W); gain < 1e4) mix(x, y, gain);
        }
        // others that were ringing already; now and then the stroke touches them
        const int others = beats ? 0 : kind == 1 ? (U(0, 1) < .6 ? 1 : 2) : kind == 2 && U(0, 1) < .7 ? 1 : 0;
        const bool again = kind == 1 && U(0, 1) < .3;               // the same note once more
        for (int o = 0; o < others; ++o) {
            if (U(0, 1) < A->strings) {
                const Made m(g, U(0, 1) < .5 ? hz * simple(g) : 26 * std::pow(2, U(0, 5.5)), R);
                const double ago = U(.25, 2.5);
                std::vector<float> x(W, 0.f), y(W, 0.f);
                m.add(y, ago - .015 - w, R, 1);
                m.add(x, ago + t - w, R, 1);
                const double e2 = power(y), gain = loud / std::sqrt(e2 / W) * std::pow(10, U(-28, 20) / 20);
                if (gain < 1e4) mix(x, y, gain);
                if (gain < 1e4 && U(0, 1) < .25) m.add(a, t - w, R, gain * std::pow(10, U(-25, -5) / 20), W);
                continue;
            }
            const auto& pool = byRate[R > 13000 ? 1 : 0];
            const Clip& q = again && o == 0 ? c : clip[pool[g() % pool.size()]];
            if (q.seconds < t + .30) continue;
            const double ago = U(.25, q.seconds - t - .02);
            const int qe = static_cast<int>(q.onset) + static_cast<int>((ago + t) * R), qb = static_cast<int>(q.onset) + static_cast<int>((ago - .015) * R);
            double e2 = 1e-12;
            for (std::size_t i = 0; i < W; ++i) { const int j = qb - static_cast<int>(W) + static_cast<int>(i); if (j >= 0) e2 += q.x[j] * q.x[j]; }
            const double gain = loud / std::sqrt(e2 / W) * std::pow(10, U(-28, 20) / 20);
            if (gain > 1e4) continue;
            for (std::size_t i = 0; i < W; ++i) {
                a[i] += static_cast<float>(gain * q.x[qe - static_cast<int>(W) + static_cast<int>(i)]);
                const int j = qb - static_cast<int>(W) + static_cast<int>(i);
                if (j >= 0) b[i] += static_cast<float>(gain * q.x[j]);
            }
            if (U(0, 1) < .25) {
                const float touch = static_cast<float>(gain * std::pow(10, U(-25, -5) / 20));
                const int j = static_cast<int>(q.onset) + static_cast<int>((t - w) * R);
                for (std::size_t i = 0; i < W; ++i) a[i] += touch * q.x[j + static_cast<int>(i)];
            }
        }
        // others caught by the same stroke, or answering it
        int joined = 0;
        if (kind != 2 && !creeping && U(0, 1) < A->together) for (int o = U(0, 1) < .6 ? 1 : 2 + g() % 4; o > 0; --o) {
            const double other = hz * (U(0, 1) < .6 ? simple(g) : std::pow(2, U(-2.5, 2.5))), late = U(-.004, .02);
            if (other < 20 || other > 3000) continue;
            std::vector<float> y(W, 0.f);
            if (U(0, 1) < .5) Made(g, other, R).add(y, t - w - late, R, 1);
            else {
                const Clip* q = like(other, t + .03);
                if (!q) continue;
                const int j = static_cast<int>(q->onset) + static_cast<int>((t - w - late) * R);
                for (std::size_t i = 0; i < W; ++i) if (j + static_cast<int>(i) >= q->onset - 200) y[i] = q->x[j + static_cast<int>(i)];
            }
            const double e2 = power(y), gain = loud / std::sqrt(e2 / W) * std::pow(10, U(-30, -3) / 20);
            if (gain < 1e4) { ++joined; for (std::size_t i = 0; i < W; ++i) a[i] += static_cast<float>(gain * y[i]); }
        }
        // a short or long sine that belongs to nobody
        const auto hum = [&](double f, double s, double d, double ph) {
            for (std::size_t i = 0; i < W; ++i) { const double x = i / R + (t - w); if (x < 0) continue; a[i] += static_cast<float>(s * std::exp(-x / d) * std::sin(6.2831853 * f * x + ph)); }
        };
        // a hand, the body of the instrument
        if (!beats && (kind == 2 || U(0, 1) < .35)) {
            const int modes = 1 + g() % 3;
            const double top = loud * std::pow(10, U(kind == 2 ? -12 : -26, kind == 2 ? 6 : -4) / 20);
            for (int m = 0; m < modes; ++m) { const double f = 60 * std::pow(10, U(0, 1.1)), d = U(.006, .05), ph = U(0, 6.28), s = top * U(.3, 1) * std::sqrt(W / R / d); hum(f, s, d, ph); }
        }
        // a loose part or another string humming along
        if (made ? U(0, 1) < .5 : c.struck && U(0, 1) < .2) {
            const int m = 1 + g() % 3;
            for (int q = 0; q < m; ++q) { const double f = hz * std::pow(10, U(-.3, 1.4)); if (f > R * .43) continue; const double s = loud * std::pow(10, U(-26, 6) / 20), d = U(.10, 2), ph = U(0, 6.28); hum(f, s, d, ph); }
        }
        // room noise and mains
        {
            std::normal_distribution<float> nd;
            const double level = loud * std::pow(10, U(-62, -8) / 20), pole = U(.0, .985);
            for (std::vector<float>* z : {&a, &b}) {
                double y = 0;
                const double k = std::sqrt(1 - pole * pole);
                for (int i = 0; i < 200; ++i) y = pole * y + k * nd(g);
                for (std::size_t i = 0; i < W; ++i) { y = pole * y + k * nd(g); (*z)[i] += static_cast<float>(level * y); }
            }
        }
        if (U(0, 1) < .3) {
            const double f = U(0, 1) < .3 ? 50 : U(0, 1) < .4 ? 60 : U(20, 125), level = loud * std::pow(10, U(-45, -10) / 20);
            for (int k = 1; k <= 8; ++k) {
                if (U(0, 1) < .4) continue;
                const double s = level * std::pow(10, U(-20, 0) / 20), ph = U(0, 6.28), ph2 = U(0, 6.28);
                for (std::size_t i = 0; i < W; ++i) { a[i] += static_cast<float>(s * std::sin(6.2831853 * k * f * i / R + ph)); b[i] += static_cast<float>(s * std::sin(6.2831853 * k * f * i / R + ph2)); }
            }
        }
        for (std::size_t i = 0; i < W; ++i) { const float h = static_cast<float>(.5 - .5 * std::cos(tau * i / (W - 1.))); a[i] *= h; b[i] *= h; }
        fft.magnitudes(a.data(), now.data());
        fft.magnitudes(b.data(), before.data());
        const double bin = R / N;
        if (U(0, 1) < .6) {             // a small microphone, another room
            const double fc = U(0, 1) < .5 ? 30 * std::pow(10, U(0, .95)) : std::min(1500., hz * std::pow(10, U(-.2, 1.2))), order = U(.7, 3), tilt = U(-5, 5);
            const double f1 = 100 * std::pow(10, U(0, 1.6)), g1 = U(-9, 9), f2 = 100 * std::pow(10, U(0, 1.6)), g2 = U(-9, 9);
            for (std::size_t k = 1; k < N / 2; ++k) {
                const double f = k * bin, d1 = std::log2(f / f1) / .35, d2 = std::log2(f / f2) / .35;
                const double db = tilt * std::clamp(std::log2(f / 500), -3., 3.) + g1 * std::exp(-d1 * d1) + g2 * std::exp(-d2 * d2) - 10 * std::log10(1 + std::pow(fc / f, 2 * order));
                const float m = static_cast<float>(std::pow(10, db / 20));
                now[k] *= m;
                before[k] *= m;
            }
        }
        if (U(0, 1) < .5) {             // an uneven answer all over
            std::normal_distribution<double> nd;
            std::array<double, 60> node;
            const double s = U(0, 9);
            for (auto& z : node) z = s * nd(g);
            for (std::size_t k = 1; k < N / 2; ++k) {
                const double q = std::clamp(6 * std::log2(std::max(20., k * bin) / 20), 0., 58.99);
                const int j = static_cast<int>(q);
                const float m = static_cast<float>(std::pow(10, (node[j] + (q - j) * (node[j + 1] - node[j])) / 20));
                now[k] *= m;
                before[k] *= m;
            }
        }
        noiseOf(now, bin, noise);
        lines.find(now, noise, before, bin, w, std::min(5300.0, R * .44));
        if (beats && (lines.count == 0 || lines.share < .03) && ++attempt < 12) { e -= A->step; continue; }     // beating that shows nothing teaches nothing
        attempt = 0;
        std::array<Yardstick::Note, proposals> note;
        const std::size_t count = lines.count ? Yardstick::propose(lines, note) : 0;
        A->groups[A->done] = {static_cast<std::int32_t>(e % clips), made ? 3 : kind, static_cast<std::int32_t>(count), beats ? -1 : joined, static_cast<float>(kind == 2 ? 0 : hz), static_cast<float>(t),
                              static_cast<float>(lines.share), static_cast<float>(made ? 0 : c.also)};
        for (std::size_t i = 0; i < count; ++i) {
            const auto in = Yardstick::describe(lines, note[i].hz, note[i].stiff);
            float* h = A->notes + 3 * (static_cast<std::size_t>(A->done) * proposals + i);
            h[0] = static_cast<float>(note[i].hz);
            h[1] = static_cast<float>(note[i].stiff);
            h[2] = static_cast<float>(note[i].belief);
            unsigned char* q = A->inputs + Yardstick::inputs * (static_cast<std::size_t>(A->done) * proposals + i);
            for (std::size_t x = 0; x < Yardstick::inputs; ++x) q[x] = static_cast<unsigned char>(std::clamp(std::nearbyint(in[x] * (255.0f / reach(x))), 0.0f, 255.0f));
        }
        ++A->done;
    }
}

// The sound as the engine hears it: at its own rate, its middle frequencies whole.
void front(Args* a) {
    FrontEnd f(static_cast<int>(a->rate));
    std::uint64_t done = 0;
    a->done = 0;
    for (long long i = 0; i < a->samples; i += 256) {
        const float* p = a->sound + i;
        std::size_t left = static_cast<std::size_t>(std::min(256LL, a->samples - i));
        Hop h;
        while (left > 0) f.consume(p, left, h);
        for (; done < f.end_; ++done) a->out[a->done++] = f.ring_[done & (ringSize - 1)];
    }
    a->rate = f.rate_;
}

}  // namespace

DOOR(long long what, Args* a) {
    stack();
    if (what == 0) begin(a->heap, a->heapSize); else if (what == 1) feed(a); else front(a);
    return static_cast<long long>(Yardstick::inputs);
}
