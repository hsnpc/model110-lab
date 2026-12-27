// Only for the bare build on Windows (see ../engine.py), which has no exceptions: what the engine refuses stops it.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <complex>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <memory>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
inline void labRefused() { __builtin_trap(); }
#define throw labRefused(),
