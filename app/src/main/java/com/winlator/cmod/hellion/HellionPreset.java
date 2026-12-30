package com.winlator.cmod.hellion;

public enum HellionPreset {
    WARDEN("1280x720", "COMPATIBILITY", "COMPATIBILITY", 100),
    RIFT("1280x720", "INTERMEDIATE", "INTERMEDIATE", 70),
    INFERNO("960x540", "PERFORMANCE", "PERFORMANCE_TSO", 50);

    public final String screenSize;
    public final String box64Preset;
    public final String fexcorePreset;
    public final int flowScale;

    HellionPreset(String screenSize, String box64Preset, String fexcorePreset, int flowScale) {
        this.screenSize = screenSize;
        this.box64Preset = box64Preset;
        this.fexcorePreset = fexcorePreset;
        this.flowScale = flowScale;
    }
}
