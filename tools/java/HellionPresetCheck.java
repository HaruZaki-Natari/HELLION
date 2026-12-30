import com.winlator.cmod.hellion.HellionPreset;
import java.util.Arrays;
import java.util.Set;

public final class HellionPresetCheck {
    public static void main(String[] arguments) {
        Set<String> boxPresets = Set.of("COMPATIBILITY", "INTERMEDIATE", "PERFORMANCE");
        Set<String> fexPresets = Set.of("COMPATIBILITY", "INTERMEDIATE", "PERFORMANCE_TSO");
        require(HellionPreset.values().length == 3, "Three explicitly selected presets");
        for (HellionPreset preset : HellionPreset.values()) {
            require(boxPresets.contains(preset.box64Preset), "Known Box64 preset");
            require(fexPresets.contains(preset.fexcorePreset), "Known FEX preset");
            int[] dimensions = Arrays.stream(preset.screenSize.split("x")).mapToInt(Integer::parseInt).toArray();
            require(dimensions.length == 2 && dimensions[0] >= 960 && dimensions[1] >= 540, "Supported resolution");
            require(preset.flowScale >= 25 && preset.flowScale <= 100, "Supported FG flow scale");
        }
        require(HellionPreset.INFERNO.fexcorePreset.equals("PERFORMANCE_TSO"), "Do not remove TSO for the aggressive preset");
        require(HellionPreset.WARDEN.flowScale == 100, "Quality baseline");
        System.out.println("HELLION: preset runtime policy checks passed");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
