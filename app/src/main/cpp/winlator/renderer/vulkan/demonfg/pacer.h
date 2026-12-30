#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>

namespace demonfg {

enum class Action { Direct, Capture, Generate };

class Pacer {
public:
    Action plan(uint64_t source, uint32_t slot, uint64_t nowNs, float displayHz) {
        if (source == lastSource && source != 0) return Action::Direct;
        const bool continuous = lastSource && source > lastSource && nowNs > lastNs &&
                                nowNs - lastNs < 100000000;
        const bool adjacent = source == lastSource + 1;
        const double sample = continuous ? double(nowNs - lastNs) / double(source - lastSource) : 0;
        lastNs = nowNs;
        lastSource = source;
        if (!continuous || !std::isfinite(displayHz) || displayHz < 24) {
            intervalNs = 0;
            return bypass();
        }
        intervalNs = intervalNs == 0 ? sample : intervalNs + 0.2 * (sample - intervalNs);
        const double outputs = std::min(60.0f, displayHz) * intervalNs / 1e9;
        const double maxIntervalNs = capturing ? 50000000.0 : 41700000.0;
        if (nowNs < resumeNs || intervalNs > maxIntervalNs || outputs < 1.03 || sample > 55000000)
            return bypass();

        const bool pair = capturing && slot != priorSlot && adjacent;
        priorSlot = slot;
        capturing = true;
        if (!pair) {
            credit = 0;
            return Action::Capture;
        }
        credit += outputs >= 2.0 - 1e-6 ? 1.0 : outputs - 1.0;
        if (credit < 1.0) return Action::Capture;
        credit -= 1.0;
        return Action::Generate;
    }

    void observe(uint64_t gpuNs, uint64_t nowNs) {
        if (gpuNs == 0) return;
        const double budgetNs = std::clamp(intervalNs * 0.20, 3500000.0, 7500000.0);
        slowFrames = gpuNs > budgetNs ? slowFrames + 1 : 0;
        if (slowFrames >= 2) {
            resumeNs = nowNs + 1000000000;
            slowFrames = 0;
            bypass();
        }
    }

private:
    Action bypass() {
        capturing = false;
        credit = 0;
        return Action::Direct;
    }

    uint64_t lastSource{}, lastNs{}, resumeNs{};
    uint32_t priorSlot{}, slowFrames{};
    double intervalNs{}, credit{};
    bool capturing{};
};

}
