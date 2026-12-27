// What stands in for the C library where the app's sources become bare machine code (LAB_BARE, on Windows; see ../engine.py).
// On Linux and macOS nothing of it is needed. Include it once, in the file that holds the doorway.
#pragma once
#include <cstddef>
#include <cstdint>
#include <new>

#ifdef LAB_BARE
static unsigned char* heap; static std::size_t left; static void* spare[48];
static void* take(std::size_t n) {
    int c = 5;
    while ((std::size_t{1} << c) < n + 32) ++c;
    unsigned char* p;
    if (spare[c]) { p = static_cast<unsigned char*>(spare[c]); spare[c] = *reinterpret_cast<void**>(p + 32); }
    else { const std::size_t s = std::size_t{1} << c; if (s > left) __builtin_trap(); p = heap; heap += s; left -= s; }
    *reinterpret_cast<long long*>(p) = c;
    return p + 32;
}
static void give(void* q) {
    if (!q) return;
    unsigned char* p = static_cast<unsigned char*>(q) - 32;
    const long long c = *reinterpret_cast<long long*>(p);
    *reinterpret_cast<void**>(p + 32) = spare[c];
    spare[c] = p;
}
void* operator new(std::size_t n) { return take(n); }
void* operator new(std::size_t n, std::align_val_t) { return take(n); }
void* operator new[](std::size_t n) { return take(n); }
void operator delete(void* p) noexcept { give(p); }
void operator delete(void* p, std::size_t) noexcept { give(p); }
void operator delete(void* p, std::align_val_t) noexcept { give(p); }
void operator delete(void* p, std::size_t, std::align_val_t) noexcept { give(p); }
void operator delete[](void* p) noexcept { give(p); }
extern "C" {
void* malloc(std::size_t n) { return take(n); }
void free(void* p) { give(p); }
void* memcpy(void* __restrict a, const void* __restrict b, std::size_t n) { void* r = a; __asm__ volatile("rep movsb" : "+D"(a), "+S"(b), "+c"(n) : : "memory"); return r; }
void* memmove(void* a, const void* b, std::size_t n) {
    if (a <= b || static_cast<char*>(a) >= static_cast<const char*>(b) + n) return memcpy(a, b, n);
    char* p = static_cast<char*>(a) + n - 1; const char* q = static_cast<const char*>(b) + n - 1;
    __asm__ volatile("std\n\trep movsb\n\tcld" : "+D"(p), "+S"(q), "+c"(n) : : "memory");
    return a;
}
void* memset(void* a, int v, std::size_t n) { void* r = a; __asm__ volatile("rep stosb" : "+D"(a), "+c"(n) : "a"(v) : "memory"); return r; }
int memcmp(const void* a, const void* b, std::size_t n) { const unsigned char *p = static_cast<const unsigned char*>(a), *q = static_cast<const unsigned char*>(b); for (; n; --n, ++p, ++q) if (*p != *q) return *p - *q; return 0; }
std::size_t strlen(const char* s) { std::size_t n = 0; while (s[n]) ++n; return n; }
void abort() { __builtin_trap(); }
void __stack_chk_fail() { __builtin_trap(); }
int __cxa_atexit(void (*)(void*), void*, void*) { return 0; }
void* __dso_handle = nullptr;
extern __attribute__((visibility("hidden"))) void (*__init_array_start[])(int, char**, char**);
extern __attribute__((visibility("hidden"))) void (*__init_array_end[])(int, char**, char**);
struct Rela { unsigned long off, info; long add; };
extern __attribute__((weak, visibility("hidden"))) const Rela __rela_iplt_start[];
extern __attribute__((weak, visibility("hidden"))) const Rela __rela_iplt_end[];
}
namespace std { inline namespace __ndk1 { [[noreturn]] void __libcpp_verbose_abort(const char*, ...) { __builtin_trap(); } } }
static __attribute__((noinline)) void begin(unsigned char* room, long long size) {
    heap = room; left = static_cast<std::size_t>(size);
    const Rela *r = __rela_iplt_start, *re = __rela_iplt_end;
    auto f = __init_array_start, fe = __init_array_end;
    __asm__ volatile("" : "+r"(r), "+r"(re), "+r"(f), "+r"(fe));    // an empty list: its two ends are the same place
    for (; r != re; ++r) *reinterpret_cast<void**>(r->off) = reinterpret_cast<void* (*)()>(r->add)();
    for (; f != fe; ++f) (*f)(0, nullptr, nullptr);
}

// Windows gives a stack page by page: touch it all first.
static __attribute__((always_inline)) inline void stack() { volatile char here = 0; volatile char* p = &here; for (int i = 0; i < 1024; ++i) { p -= 4096; *p = 0; } }
#define DOOR extern "C" __attribute__((ms_abi, noinline, used)) long long door
#else
static inline void begin(unsigned char*, long long) {}
static inline void stack() {}
#define DOOR extern "C" __attribute__((visibility("default"))) long long door
#endif
