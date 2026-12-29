"""A copy of the app's engine that writes down what it asks its nets (which: 0) and what it knew of every tone at the end of a hop (1).
The app itself holds nothing for teaching; the few lines are put in here, at places that are checked: if the engine has
changed there, this stops with a word instead of teaching nonsense."""
import shutil
from .. import paths

DECLARE = 'long long labEvery() noexcept;\nvoid labTell(int which, const float (&head)[8], const void* facts, std::size_t n) noexcept;\n'

CROWD = [
    # every question to the ear in one of so many looks; unlikely ones only one in four, which then counts four times
    ("    if (o.tone >= 0) o.stay = Ear::remains(score_, o.note, o.in, now_, noise_);\n}\n", """    if (o.tone >= 0) o.stay = Ear::remains(score_, o.note, o.in, now_, noise_);
    if (labNow) {
        const int thin = o.ear > -3.0 ? 1 : 4;
        labPick = labPick * 1664525u + 1013904223u;
        if ((labPick >> 8) % static_cast<unsigned>(thin)) return;
        const float head[8] = {0.0f, static_cast<float>(static_cast<double>(end_) / rate_), static_cast<float>(c.count), static_cast<float>(o.note.hz), static_cast<float>(score_.seconds), static_cast<float>(o.ear), static_cast<float>(o.tone >= 0), static_cast<float>(thin)};
        std::array<std::uint8_t, Reader::orders * Reader::seen + Reader::whole> q;
        for (std::size_t x = 0; x < q.size(); ++x) q[x] = static_cast<std::uint8_t>(std::clamp((x < reader_.labSaw.size() ? reader_.labSaw[x] : o.in[Ear::general + x - reader_.labSaw.size()]) * 200.0f + 0.5f, 0.0f, 255.0f));
        labTell(0, head, q.data(), q.size());
    }
}
"""),
    ("void Crowd::judge(Look which) noexcept {\n", """void Crowd::judge(Look which) noexcept {
    if (const int every = static_cast<int>(labEvery())) labNow = (static_cast<unsigned>(hops_ * 3 + static_cast<unsigned>(which)) * 2654435761u >> 8) % static_cast<unsigned>(end_ < lastStrike_ + longWin_ ? std::max(1, every / 3) : every) == 0;
"""),
    ("    remember(which);\n}\n", "    labNow = false;\n    remember(which);\n}\n"),
    ("void Crowd::show(bool loud) noexcept {\n", """void Crowd::show(bool loud) noexcept {
    if (labEvery()) for (const Tone& d : tones_) if (d.alive) {
        const float head[8] = {0.0f, static_cast<float>(static_cast<double>(end_) / rate_), static_cast<float>(&d - tones_.data()), static_cast<float>(d.note.hz), static_cast<float>(d.shown), static_cast<float>(d.belief), static_cast<float>(loud), static_cast<float>(d.sure)};
        std::array<std::int8_t, facts> q;
        for (std::size_t x = 0; x < q.size(); ++x) q[x] = static_cast<std::int8_t>(std::clamp(d.past[x] * 80.0f, -127.0f, 127.0f));
        labTell(1, head, q.data(), q.size());
    }
"""),
]

CHORUS = [
    ("double without = -1e9; offers_[v].in = ask(v, without) > 0.0; }\n", """double without = -1e9; offers_[v].in = ask(v, without) > 0.0; }
    if (const int every = static_cast<int>(labEvery()); every && (static_cast<unsigned>(hops_ * 2 + young) * 2654435761u >> 8) % static_cast<unsigned>(end_ < lastStrike_ + longWin_ ? std::max(1, every / 3) : every) == 0)
        for (std::size_t v = 0; v < count_; ++v) for (std::size_t i = 0; i < offers_[v].count; ++i) if (const auto& a = offers_[v].one[i]; a.note.own > 0.0) {
            const float head[8] = {0.0f, static_cast<float>(static_cast<double>(end_) / rate_), static_cast<float>(std::find(voiceOf_.begin(), voiceOf_.end(), v) - voiceOf_.begin()), static_cast<float>(a.note.hz), static_cast<float>(score_.seconds), static_cast<float>(a.look), static_cast<float>(offers_[v].in), static_cast<float>(i == offers_[v].best)};
            std::array<std::uint8_t, Ear::inputs> q;
            for (std::size_t x = 0; x < q.size(); ++x) q[x] = static_cast<std::uint8_t>(std::clamp(a.in[x] * 200.0f + 0.5f, 0.0f, 255.0f));
            labTell(0, head, q.data(), q.size());
        }
"""),
    ("        else if (idea(u.shown).sure < sureToHide) u.shown = -1;\n", """        else if (idea(u.shown).sure < sureToHide) u.shown = -1;
        if (labEvery()) for (std::size_t i = 0; i < ideas; ++i) if (const Idea& d = u.idea[i]; d.alive) {
            const float head[8] = {0.0f, static_cast<float>(static_cast<double>(end_) / rate_), static_cast<float>(std::find(voiceOf_.begin(), voiceOf_.end(), v) - voiceOf_.begin()), static_cast<float>(d.note.hz), static_cast<float>(i), static_cast<float>(d.sure), static_cast<float>(u.shown == static_cast<int>(i)), static_cast<float>(loud)};
            std::array<std::int8_t, 14> q;
            for (std::size_t x = 0; x < q.size(); ++x) q[x] = static_cast<std::int8_t>(std::clamp(d.past[x] * 80.0f, -127.0f, 127.0f));
            labTell(1, head, q.data(), q.size());
        }
"""),
]


# the reader keeps what it saw of the harmonics when it was asked last
SAW = {'poly/reader.hpp': [('    explicit Reader(std::size_t bins);', '    mutable std::array<float, orders * seen> labSaw{};\n    explicit Reader(std::size_t bins);')],
       'poly/reader.cpp': [('        std::array<float, near> r;\n', '        std::copy(s.begin(), s.end(), labSaw.begin() + static_cast<std::ptrdiff_t>(k * seen));\n        std::array<float, near> r;\n')]}


def _put(path, pairs, more='', declare=DECLARE):
    s = path.read_text(encoding='utf-8').replace('\r\n', '\n')
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f'{path.name} has changed where teaching looks in (found {s.count(a)} times):\n{a}\nBring lab/teach/hooks.py up to date.')
        s = s.replace(a, b)
    i = s.index('namespace model110::detail {')
    path.write_text(s[:i] + declare + s[i:].replace('namespace model110::detail {', 'namespace model110::detail {\n' + more, 1), encoding='utf-8', newline='\n')


def source(cpp=None):
    """the folder of such a copy"""
    cpp, d = cpp or paths.CPP, paths.DATA / 'teach/source'
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(cpp, d)
    _put(d / 'poly/crowd.cpp', CROWD, 'static bool labNow = false;\nstatic unsigned labPick = 12345u;\n')
    _put(d / 'poly/chorus.cpp', CHORUS)
    for file, pairs in SAW.items():
        _put(d / file, pairs, declare='')
    return d
