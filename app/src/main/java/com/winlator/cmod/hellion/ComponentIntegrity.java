package com.winlator.cmod.hellion;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URI;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;
import java.util.List;

public final class ComponentIntegrity {
    public static final long MAX_SIZE = 2L * 1024 * 1024 * 1024;
    private static final List<String> REPOSITORIES = Arrays.asList(
            "/Arihany/WinlatorWCPHub/releases/download/",
            "/The412Banner/Nightlies/releases/download/",
            "/The412Banner/winlator-contents/releases/download/");

    private ComponentIntegrity() {}

    public static boolean validName(String name) {
        return name != null && name.matches("[A-Za-z0-9][A-Za-z0-9._+() -]{0,159}") && !name.contains("..");
    }

    public static boolean validMetadata(String url, String digest, long size) {
        try {
            URI uri = URI.create(url);
            String path = uri.getPath();
            return "https".equals(uri.getScheme()) && "github.com".equals(uri.getHost())
                    && uri.getPort() == -1 && uri.getUserInfo() == null && uri.getQuery() == null
                    && uri.getFragment() == null && path != null && !path.contains("..")
                    && REPOSITORIES.stream().anyMatch(path::startsWith)
                    && path.matches(".*[.]wcp([.](xz|zst))?$")
                    && digest != null && digest.matches("[0-9a-f]{64}") && size > 0 && size <= MAX_SIZE;
        } catch (IllegalArgumentException | NullPointerException error) {
            return false;
        }
    }

    public static void copyVerified(InputStream input, OutputStream output, String expectedHash, long expectedSize,
                                    java.util.function.IntConsumer progress) throws IOException {
        if (expectedHash == null || !expectedHash.matches("[0-9a-f]{64}") || expectedSize <= 0 || expectedSize > MAX_SIZE)
            throw new IOException("Invalid component verification metadata");
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] buffer = new byte[65536];
            long total = 0;
            int lastProgress = -1;
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (Thread.currentThread().isInterrupted()) throw new IOException("Download cancelled");
                total += count;
                if (total > expectedSize) throw new IOException("Download exceeds expected size");
                digest.update(buffer, 0, count);
                output.write(buffer, 0, count);
                int percent = (int) (total * 99 / expectedSize);
                if (progress != null && percent != lastProgress) {
                    lastProgress = percent;
                    progress.accept(percent);
                }
            }
            if (total != expectedSize) throw new IOException("Incomplete component download");
            StringBuilder actual = new StringBuilder();
            for (byte value : digest.digest()) actual.append(String.format(java.util.Locale.ROOT, "%02x", value & 255));
            if (!actual.toString().equals(expectedHash)) throw new IOException("Component SHA-256 mismatch");
            if (progress != null) progress.accept(100);
        } catch (NoSuchAlgorithmException error) {
            throw new IOException(error);
        }
    }
}
