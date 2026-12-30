#include "pacer.h"
#include <cassert>
#include <cstdio>

using namespace demonfg;

static int run(uint32_t sourceHz, float displayHz) {
    Pacer pacer;
    int generated = 0;
    for (uint64_t frame = 1; frame <= 330; ++frame) {
        const auto now = frame * 1000000000ull / sourceHz;
        const auto result = pacer.plan(frame, frame % 2, now, displayHz);
        if (frame > 30 && result == Action::Generate) ++generated;
        assert(pacer.plan(frame, (frame + 1) % 2, now + 1000, displayHz) == Action::Direct);
    }
    return generated;
}

int main() {
    assert(run(30, 120) == 300);
    assert(run(30, 60) == 300);
    assert(run(30, 59.76f) == 298);
    assert(run(24, 120) == 300);
    assert(run(40, 90) == 150);
    assert(run(40, 50) == 75);
    assert(run(60, 120) == 0);
    assert(run(15, 120) == 0);
    assert(run(30, 0) == 0);
    Pacer pacer;
    constexpr uint64_t period = 33333333;
    assert(pacer.plan(0, 0, 0, 120) == Action::Direct);
    assert(pacer.plan(1, 1, period, 120) != Action::Generate);
    for (uint64_t frame = 2; frame <= 15; ++frame)
        pacer.plan(frame, frame % 2, frame * period, 120);
    assert(pacer.plan(16, 1, 16 * period, 120) != Action::Generate);
    assert(pacer.plan(17, 0, 17 * period, 120) == Action::Generate);
    assert(pacer.plan(19, 1, 18 * period, 120) != Action::Generate);
    assert(pacer.plan(20, 0, 68 * period, 120) != Action::Generate);
    assert(pacer.plan(1, 1, 69 * period, 120) != Action::Generate);
    for (uint64_t frame = 2; frame <= 15; ++frame)
        pacer.plan(frame, frame % 2, (frame + 68) * period, 120);
    pacer.observe(6000000, 83 * period);
    assert(pacer.plan(16, 0, 84 * period, 120) == Action::Generate);
    pacer.observe(6000000, 84 * period);
    assert(pacer.plan(17, 1, 85 * period, 120) == Action::Generate);
    pacer.observe(8000000, 85 * period);
    assert(pacer.plan(18, 0, 86 * period, 120) == Action::Generate);
    pacer.observe(8000000, 86 * period);
    for (uint64_t frame = 19; frame <= 40; ++frame)
        assert(pacer.plan(frame, frame % 2, (frame + 68) * period, 120) == Action::Direct);
    for (uint64_t frame = 41; frame <= 70; ++frame)
        pacer.plan(frame, frame % 2, (frame + 68) * period, 120);
    assert(pacer.plan(71, 1, 139 * period, 120) == Action::Generate);
    std::puts("PASS: Demon FG adaptive 2x, display ceiling, real-frame floor, duplicate/slot/gap guards and GPU cooldown");
}
