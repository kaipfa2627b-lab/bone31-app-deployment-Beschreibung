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
        if (event == null || !"/lernos/timetable".equals(event.getPath())) {
            super.onMessageReceived(event);
            return;
        }

        String timetable = new String(event.getData(), StandardCharsets.UTF_8).trim();
        if (timetable.length() > 48 * 1024) return;

        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        prefs.edit()
            .putString("schedule", timetable)
            .putLong("schedule_synced_at", System.currentTimeMillis())
            .apply();

        Intent updated = new Intent(ACTION_TIMETABLE_UPDATED);
        updated.setPackage(getPackageName());
        sendBroadcast(updated);
    }
}
