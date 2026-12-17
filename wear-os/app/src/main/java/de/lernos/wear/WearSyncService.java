package de.lernos.wear;

import android.content.Intent;
import android.content.SharedPreferences;

import com.google.android.gms.wearable.MessageEvent;
import com.google.android.gms.wearable.WearableListenerService;

import java.nio.charset.StandardCharsets;

public class WearSyncService extends WearableListenerService {
    public static final String ACTION_TIMETABLE_UPDATED = "de.lernos.wear.TIMETABLE_UPDATED";
    private static final String PREFS = "lernos_wear_local";

    @Override
    public void onMessageReceived(MessageEvent event) {
        if (event == null) {
            super.onMessageReceived(event);
            return;
        }

        String path = event.getPath();
        String payload = new String(event.getData(), StandardCharsets.UTF_8).trim();
        if (payload.isEmpty() || payload.length() > 48 * 1024) return;

        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        SharedPreferences.Editor editor = prefs.edit();
        if ("/lernos/timetable".equals(path)) {
            editor.putString("schedule", payload)
                .putLong("schedule_synced_at", System.currentTimeMillis())
                .apply();
        } else if ("/lernos/study-data".equals(path)) {
            editor.putString("study_data", payload)
                .putLong("study_synced_at", System.currentTimeMillis())
                .apply();
        } else {
            super.onMessageReceived(event);
            return;
        }

        Intent updated = new Intent(ACTION_TIMETABLE_UPDATED);
        updated.setPackage(getPackageName());
        sendBroadcast(updated);
    }
}
