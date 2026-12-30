import com.winlator.cmod.hellion.ComponentIntegrity;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

public final class HellionFeaturesCheck {
    private static final String HASH = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
    private static final String URL = "https://github.com/Arihany/WinlatorWCPHub/releases/download/DXVK/dxvk.wcp";

    public static void main(String[] arguments) throws Exception {
        require(ComponentIntegrity.validMetadata(URL, HASH, 3), "Valid pinned publisher asset");
        for (String invalid : Arrays.asList(URL.replace("https:", "http:"), URL.replace("github.com", "github.com.evil.test"),
                URL.replace("github.com", "user@github.com"), URL + "?token=secret", URL + "#fragment",
                URL.replace("Arihany", "Untrusted"), URL.replace("dxvk.wcp", "../dxvk.wcp"), URL.replace(".wcp", ".tar.gz")))
            require(!ComponentIntegrity.validMetadata(invalid, HASH, 3), "Reject unsafe URL: " + invalid);
        require(!ComponentIntegrity.validMetadata(URL, "not-a-sha256", 3), "Reject unpinned asset");
        require(!ComponentIntegrity.validMetadata(URL, HASH, ComponentIntegrity.MAX_SIZE + 1), "Reject oversized asset");
        require(ComponentIntegrity.validName("3.2.1-gplasync-arm64ec"), "Mobile version name");
        for (String invalid : Arrays.asList("../escape", "/absolute", "bad\\path", "a\nname", "..", ""))
            require(!ComponentIntegrity.validName(invalid), "Reject unsafe install directory");
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        java.util.List<Integer> progress = new java.util.ArrayList<>();
        ComponentIntegrity.copyVerified(input("abc"), output, HASH, 3, progress::add);
        require(output.toString("UTF-8").equals("abc"), "Verified stream is copied");
        require(progress.get(progress.size() - 1) == 100, "Only verified stream reaches 100 percent");
        fails(() -> ComponentIntegrity.copyVerified(input("ab"), new ByteArrayOutputStream(), HASH, 3, null));
        fails(() -> ComponentIntegrity.copyVerified(input("abcd"), new ByteArrayOutputStream(), HASH, 3, null));
        fails(() -> ComponentIntegrity.copyVerified(input("abd"), new ByteArrayOutputStream(), HASH, 3, null));
        Thread.currentThread().interrupt();
        fails(() -> ComponentIntegrity.copyVerified(input("abc"), new ByteArrayOutputStream(), HASH, 3, null));
        Thread.interrupted();

        System.out.println("HELLION: component URL, SHA-256, size, interruption and stream integrity checks passed");
    }

    private static ByteArrayInputStream input(String value) { return new ByteArrayInputStream(value.getBytes(StandardCharsets.UTF_8)); }
    private interface Operation { void run() throws IOException; }
    private static void fails(Operation operation) throws IOException {
        try { operation.run(); } catch (IOException expected) { return; }
        throw new AssertionError("Expected a safe failure");
    }
    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
