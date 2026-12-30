package com.winlator.cmod.hellion;

import android.content.Context;
import com.winlator.cmod.contents.ContentProfile;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

public final class HellionCatalog {
    private HellionCatalog() {}

    public static List<ContentProfile> load(Context context) {
        List<ContentProfile> result = new ArrayList<>();
        try (InputStream input = context.getAssets().open("hellion/components.json")) {
            java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) {
                if (bytes.size() + count > 1024 * 1024) throw new java.io.IOException("Catalog too large");
                bytes.write(buffer, 0, count);
            }
            JSONArray entries = new JSONArray(bytes.toString("UTF-8"));
            for (int index = 0; index < entries.length(); index++) {
                JSONObject entry = entries.getJSONObject(index);
                if (!entry.optBoolean("archiveProfileVerified")) continue;
                ContentProfile profile = new ContentProfile();
                profile.type = ContentProfile.ContentType.getTypeByName(entry.getString("type"));
                profile.verName = entry.getString("verName");
                profile.verCode = entry.getInt("verCode");
                profile.remoteUrl = entry.getString("remoteUrl");
                profile.sha256 = entry.getString("sha256");
                profile.downloadSize = entry.getLong("downloadSize");
                profile.publisher = entry.getString("publisher");
                profile.architecture = entry.getString("architecture");
                profile.desc = entry.getString("notes");
                if (profile.type != null && profile.verCode >= 0 && ComponentIntegrity.validName(profile.verName)
                        && ComponentIntegrity.validMetadata(profile.remoteUrl, profile.sha256, profile.downloadSize))
                    result.add(profile);
            }
        } catch (Exception error) {
            android.util.Log.w("HELLION", "Could not read bundled component catalog", error);
        }
        return result;
    }
}
