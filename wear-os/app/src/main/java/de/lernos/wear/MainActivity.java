package de.lernos.wear;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.CountDownTimer;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.content.SharedPreferences;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Build;
import org.json.JSONArray;
import org.json.JSONObject;
import com.google.android.gms.wearable.Wearable;

import java.text.SimpleDateFormat;
import java.nio.charset.StandardCharsets;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final String PREFS = "lernos_wear_local";
    private TextView clockText;
    private TextView dayText;
    private TextView scheduleText;
    private TextView syncStatusText;
    private TextView studyStatusText;
    private boolean receiverRegistered = false;

    private final BroadcastReceiver timetableReceiver = new BroadcastReceiver() {
        @Override public void onReceive(Context context, Intent intent) {
            if (scheduleText != null) scheduleText.setText(loadSchedule());
            if (syncStatusText != null) syncStatusText.setText(loadSyncStatus());
            updateStudyStatus();
        }
    };
    private TextView timerText;
    private TextView timerStatus;
    private CountDownTimer timer;
    private long remainingMs = 15 * 60 * 1000L;
    private int selectedMinutes = 15;
    private boolean running = false;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.BLACK);
        getWindow().setNavigationBarColor(Color.BLACK);
        buildUi();
        IntentFilter syncFilter = new IntentFilter(WearSyncService.ACTION_TIMETABLE_UPDATED);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            registerReceiver(timetableReceiver, syncFilter, Context.RECEIVER_NOT_EXPORTED);
        } else {
            registerReceiver(timetableReceiver, syncFilter);
        }
        receiverRegistered = true;
        updateClock();
        renderTimer();
    }

    private int dp(float value) {
        return (int)(value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable panel(int color) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(20));
        d.setStroke(dp(1), Color.rgb(55, 65, 81));
        return d;
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private Button button(String value) {
        Button b = new Button(this);
        b.setText(value);
        b.setTextSize(12);
        b.setAllCaps(false);
        b.setTextColor(Color.WHITE);
        b.setBackground(panel(Color.rgb(30, 41, 59)));
        return b;
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        root.setPadding(dp(14), dp(12), dp(14), dp(20));
        root.setBackgroundColor(Color.BLACK);
        scroll.addView(root);

        root.addView(text("LERNOS", 12, Color.rgb(103, 232, 249), true), matchWrap());
        clockText = text("--:--", 28, Color.WHITE, true);
        root.addView(clockText, matchWrap());
        root.addView(text("MEIN SCHULTAG", 10, Color.LTGRAY, true), matchWrap());
        addGap(root, 10);

        // The timetable is intentionally the first and largest card on the watch home screen.
        LinearLayout scheduleCard = card(root);
        scheduleCard.addView(text("STUNDENPLAN", 12, Color.rgb(103, 232, 249), true), matchWrap());
        dayText = text(getSharedPreferences(PREFS, MODE_PRIVATE).getString("selected_schedule_day", todayName()), 16, Color.WHITE, true);
        dayText.setPadding(0, dp(7), 0, dp(7));
        scheduleCard.addView(dayText, matchWrap());

        scheduleText = text(loadSchedule(), 13, Color.WHITE, false);
        scheduleText.setGravity(Gravity.CENTER);
        scheduleText.setPadding(dp(4), dp(6), dp(4), dp(10));
        scheduleCard.addView(scheduleText, matchWrap());
        Button chooseDay = button("Wochentag auswählen");
        chooseDay.setOnClickListener(v -> chooseScheduleDay());
        scheduleCard.addView(chooseDay, matchWrap());
        syncStatusText = text(loadSyncStatus(), 9, Color.rgb(103, 232, 249), false);
        syncStatusText.setPadding(0, dp(2), 0, dp(4));
        scheduleCard.addView(syncStatusText, matchWrap());

        Button editSchedule = button("Stundenplan bearbeiten");
        editSchedule.setOnClickListener(v -> editSchedule());
        scheduleCard.addView(editSchedule, matchWrap());

        addGap(root, 12);
        LinearLayout studyCard = card(root);
        studyCard.addView(text("LERNEN & AUFGABEN", 12, Color.rgb(167, 139, 250), true), matchWrap());
        studyStatusText = text("", 9, Color.LTGRAY, false);
        studyStatusText.setPadding(0, dp(4), 0, dp(6));
        studyCard.addView(studyStatusText, matchWrap());
        Button homeworkButton = button("Hausaufgaben ansehen");
        homeworkButton.setOnClickListener(v -> showHomeworkList());
        studyCard.addView(homeworkButton, matchWrap());
        Button learningButton = button("Lernkarten / Merksätze");
        learningButton.setOnClickListener(v -> showLearningCards());
        studyCard.addView(learningButton, matchWrap());
        updateStudyStatus();

        addGap(root, 12);

        LinearLayout breakCard = card(root);
        breakCard.addView(text("PAUSEN-TIMER", 11, Color.rgb(148, 163, 184), true), matchWrap());
        timerText = text("15:00", 30, Color.WHITE, true);
        timerText.setPadding(0, dp(5), 0, dp(2));
        breakCard.addView(timerText, matchWrap());
        timerStatus = text("Pause auswählen", 10, Color.LTGRAY, false);
        breakCard.addView(timerStatus, matchWrap());

        LinearLayout choices = new LinearLayout(this);
        choices.setOrientation(LinearLayout.HORIZONTAL);
        choices.setGravity(Gravity.CENTER);
        Button fifteen = button("15 Min.");
        Button thirty = button("30 Min.");
        fifteen.setOnClickListener(v -> chooseTimer(15));
        thirty.setOnClickListener(v -> chooseTimer(30));
        choices.addView(fifteen, new LinearLayout.LayoutParams(0, -2, 1));
        choices.addView(thirty, new LinearLayout.LayoutParams(0, -2, 1));
        breakCard.addView(choices, matchWrap());

        Button startPause = button("Start / Pause");
        startPause.setOnClickListener(v -> toggleTimer());
        breakCard.addView(startPause, matchWrap());
        Button reset = button("Zurücksetzen");
        reset.setOnClickListener(v -> resetTimer());
        breakCard.addView(reset, matchWrap());

        addGap(root, 10);
        root.addView(text("Lernnotiz und Pausentimer funktionieren offline.", 9, Color.GRAY, false), matchWrap());
        setContentView(scroll);
    }

    private LinearLayout card(LinearLayout parent) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setGravity(Gravity.CENTER);
        c.setPadding(dp(12), dp(12), dp(12), dp(12));
        c.setBackground(panel(Color.rgb(15, 23, 42)));
        parent.addView(c, new LinearLayout.LayoutParams(-1, -2));
        return c;
    }

    private LinearLayout.LayoutParams matchWrap() {
        return new LinearLayout.LayoutParams(-1, -2);
    }

    private void addGap(LinearLayout root, int h) {
        View gap = new View(this);
        root.addView(gap, new LinearLayout.LayoutParams(1, dp(h)));
    }

    private String todayName() {
        return new SimpleDateFormat("EEEE", Locale.GERMAN).format(new Date());
    }

    private String loadSchedule() {
        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        String saved = prefs.getString("schedule", "");
        if (saved.trim().isEmpty()) {
            return "Noch kein Stundenplan eingetragen.\nÖffne LernOS auf dem Handy und synchronisiere deinen Stundenplan.";
        }
        String selectedDay = prefs.getString("selected_schedule_day", todayName());
        String marker = "[[" + selectedDay + "]]";
        int start = saved.indexOf(marker);
        if (start < 0) return saved; // Backward compatibility with older single-day syncs.
        start += marker.length();
        while (start < saved.length() && saved.charAt(start) == '\n') start++;
        int end = saved.indexOf("[[", start);
        String daySchedule = (end >= 0 ? saved.substring(start, end) : saved.substring(start)).trim();
        return daySchedule.isEmpty() ? "Kein Unterricht eingetragen." : daySchedule;
    }

    private void chooseScheduleDay() {
        final String[] days = {"Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"};
        new AlertDialog.Builder(this)
            .setTitle("Stundenplan – Wochentag")
            .setItems(days, (dialog, which) -> {
                String selected = days[which];
                getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                    .putString("selected_schedule_day", selected)
                    .apply();
                dayText.setText(selected);
                scheduleText.setText(loadSchedule());
            })
            .setNegativeButton("Abbrechen", null)
            .show();
    }


    private JSONObject loadStudyData() {
        String raw = getSharedPreferences(PREFS, MODE_PRIVATE).getString("study_data", "{}");
        try { return new JSONObject(raw); }
        catch (Exception ignored) { return new JSONObject(); }
    }

    private void updateStudyStatus() {
        if (studyStatusText == null) return;
        JSONObject data = loadStudyData();
        JSONArray homeworks = data.optJSONArray("homeworks");
        JSONArray spickers = data.optJSONArray("spickers");
        int open = 0;
        if (homeworks != null) {
            for (int i = 0; i < homeworks.length(); i++) {
                JSONObject item = homeworks.optJSONObject(i);
                if (item != null && !item.optBoolean("completed", false)) open++;
            }
        }
        int cardCount = spickers == null ? 0 : spickers.length();
        long syncedAt = getSharedPreferences(PREFS, MODE_PRIVATE).getLong("study_synced_at", 0L);
        if (syncedAt <= 0L) {
            studyStatusText.setText("Noch keine Aufgaben oder Lernkarten vom Handy empfangen.");
        } else {
            String time = new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date(syncedAt));
            studyStatusText.setText(open + " offene Aufgaben · " + cardCount + " Lernkarten · Sync " + time);
        }
    }

    private void showHomeworkList() {
        JSONArray items = loadStudyData().optJSONArray("homeworks");
        if (items == null || items.length() == 0) {
            new AlertDialog.Builder(this).setTitle("Hausaufgaben")
                .setMessage("Noch keine Aufgaben synchronisiert. Öffne LernOS auf dem Handy und warte auf die Synchronisierung.")
                .setPositiveButton("OK", null).show();
            return;
        }
        java.util.ArrayList<JSONObject> rows = new java.util.ArrayList<>();
        java.util.ArrayList<String> labels = new java.util.ArrayList<>();
        for (int i = 0; i < items.length(); i++) {
            JSONObject item = items.optJSONObject(i);
            if (item == null) continue;
            rows.add(item);
            String title = item.optString("title", "Aufgabe");
            String subject = item.optString("subject", "");
            String due = item.optString("dueDate", "");
            String status = item.optBoolean("completed", false) ? "✓ " : "○ ";
            labels.add(status + title + (subject.isEmpty() ? "" : " · " + subject) + (due.isEmpty() ? "" : " · " + due));
        }
        new AlertDialog.Builder(this).setTitle("Hausaufgaben")
            .setItems(labels.toArray(new String[0]), (dialog, which) -> {
                JSONObject item = rows.get(which);
                String details = item.optString("title", "Aufgabe") + "\n"
                    + item.optString("subject", "") + "\n"
                    + "Fällig: " + item.optString("dueDate", "Kein Datum")
                    + (item.optString("dueTime", "").isEmpty() ? "" : " · " + item.optString("dueTime"))
                    + "\nStatus: " + (item.optBoolean("completed", false) ? "Erledigt" : "Offen");
                AlertDialog.Builder detailDialog = new AlertDialog.Builder(this).setTitle("Aufgabendetails")
                    .setMessage(details);
                if (!item.optBoolean("completed", false)) {
                    detailDialog.setPositiveButton("Als erledigt markieren", (d, whichButton) -> markHomeworkCompleted(item));
                } else {
                    detailDialog.setPositiveButton("Bereits erledigt", null);
                }
                detailDialog.setNegativeButton("Schließen", null).show();
            }).setNegativeButton("Schließen", null).show();
    }

    private void markHomeworkCompleted(JSONObject selectedItem) {
        try {
            JSONObject data = loadStudyData();
            JSONArray items = data.optJSONArray("homeworks");
            if (items == null) return;
            String selectedId = selectedItem.optString("id", "");
            boolean found = false;
            long updatedAt = System.currentTimeMillis();
            for (int i = 0; i < items.length(); i++) {
                JSONObject item = items.optJSONObject(i);
                if (item != null && selectedId.equals(item.optString("id", ""))) {
                    item.put("completed", true);
                    item.put("updatedAt", updatedAt);
                    items.put(i, item);
                    found = true;
                    break;
                }
            }
            if (!found) return;
            data.put("homeworks", items);
            data.put("updatedAt", updatedAt);
            getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                .putString("study_data", data.toString())
                .putLong("study_local_edit_at", updatedAt)
                .apply();
            updateStudyStatus();

            byte[] payload = new JSONObject()
                .put("id", selectedId)
                .put("completed", true)
                .put("updatedAt", updatedAt)
                .toString().getBytes(StandardCharsets.UTF_8);
            Wearable.getNodeClient(this).getConnectedNodes()
                .addOnSuccessListener(nodes -> {
                    if (nodes == null || nodes.isEmpty()) {
                        new AlertDialog.Builder(this).setTitle("Lokal erledigt")
                            .setMessage("Auf der Uhr gespeichert. Das Handy ist gerade nicht verbunden; die Änderung wurde noch nicht übertragen.")
                            .setPositiveButton("OK", null).show();
                        return;
                    }
                    final int[] remaining = {nodes.size()};
                    final boolean[] sent = {false};
                    for (com.google.android.gms.wearable.Node node : nodes) {
                        Wearable.getMessageClient(this)
                            .sendMessage(node.getId(), "/lernos/homework-update", payload)
                            .addOnSuccessListener(result -> {
                                sent[0] = true;
                                if (--remaining[0] == 0) {
                                    new AlertDialog.Builder(this).setTitle("Hausaufgabe erledigt")
                                        .setMessage("Änderung wurde an das verbundene Handy gesendet. LernOS übernimmt sie dort in deine Aufgabenliste.")
                                        .setPositiveButton("OK", null).show();
                                }
                            })
                            .addOnFailureListener(error -> {
                                if (--remaining[0] == 0 && !sent[0]) {
                                    new AlertDialog.Builder(this).setTitle("Noch nicht übertragen")
                                        .setMessage("Die Änderung bleibt lokal auf der Uhr. Bitte verbinde das Handy und versuche es erneut.")
                                        .setPositiveButton("OK", null).show();
                                }
                            });
                    }
                })
                .addOnFailureListener(error -> new AlertDialog.Builder(this).setTitle("Noch nicht übertragen")
                    .setMessage("Die Änderung bleibt lokal auf der Uhr. Bitte verbinde das Handy und versuche es erneut.")
                    .setPositiveButton("OK", null).show());
        } catch (Exception error) {
            new AlertDialog.Builder(this).setTitle("Fehler")
                .setMessage("Die Aufgabe konnte nicht aktualisiert werden.")
                .setPositiveButton("OK", null).show();
        }
    }

    private void showLearningCards() {
        JSONArray items = loadStudyData().optJSONArray("spickers");
        if (items == null || items.length() == 0) {
            new AlertDialog.Builder(this).setTitle("Lernkarten")
                .setMessage("Noch keine Lernkarten synchronisiert. Sende einen Spickzettel aus LernOS auf dein Handy.")
                .setPositiveButton("OK", null).show();
            return;
        }
        java.util.ArrayList<JSONObject> rows = new java.util.ArrayList<>();
        java.util.ArrayList<String> labels = new java.util.ArrayList<>();
        for (int i = 0; i < items.length(); i++) {
            JSONObject item = items.optJSONObject(i);
            if (item == null) continue;
            rows.add(item);
            labels.add(item.optString("title", "Lernkarte") + " · " + item.optString("subject", ""));
        }
        new AlertDialog.Builder(this).setTitle("Lernkarten")
            .setItems(labels.toArray(new String[0]), (dialog, which) -> {
                JSONObject item = rows.get(which);
                StringBuilder details = new StringBuilder();
                details.append(item.optString("subject", "")).append("\n\n")
                    .append(item.optString("title", "Lernkarte")).append("\n\n");
                String mnemonic = item.optString("keyFormulaOrMnemonic", "");
                if (!mnemonic.isEmpty()) details.append("Merksatz / Formel\n").append(mnemonic).append("\n\n");
                JSONArray facts = item.optJSONArray("quickFacts");
                if (facts != null && facts.length() > 0) {
                    details.append("Kurz-Fakten\n");
                    for (int i = 0; i < facts.length(); i++) details.append("• ").append(facts.optString(i)).append("\n");
                    details.append("\n");
                }
                JSONArray sections = item.optJSONArray("sections");
                if (sections != null) {
                    for (int i = 0; i < sections.length(); i++) {
                        JSONObject section = sections.optJSONObject(i);
                        if (section == null) continue;
                        details.append(section.optString("heading", "")).append("\n");
                        JSONArray points = section.optJSONArray("points");
                        if (points != null) for (int j = 0; j < points.length(); j++) details.append("• ").append(points.optString(j)).append("\n");
                        details.append("\n");
                    }
                }
                ScrollView contentScroll = new ScrollView(this);
                TextView content = text(details.toString(), 13, Color.WHITE, false);
                content.setGravity(Gravity.START);
                content.setPadding(dp(12), dp(8), dp(12), dp(8));
                contentScroll.addView(content);
                new AlertDialog.Builder(this).setTitle("Lernkarte")
                    .setView(contentScroll).setPositiveButton("Fertig", null).show();
            }).setNegativeButton("Schließen", null).show();
    }

    private String loadSyncStatus() {
        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        long syncedAt = prefs.getLong("schedule_synced_at", 0L);
        long editedAt = prefs.getLong("schedule_locally_edited_at", 0L);
        if (editedAt > syncedAt) return "Nur lokal auf der Uhr gespeichert · nicht ans Handy übertragen";
        if (syncedAt <= 0L) return "Noch nicht mit dem Handy verbunden";
        String time = new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date(syncedAt));
        long ageMinutes = Math.max(0L, (System.currentTimeMillis() - syncedAt) / 60000L);
        if (ageMinutes < 2L) return "Aktuell synchronisiert · " + time;
        if (ageMinutes < 60L) return "Letzte Sync vor " + ageMinutes + " Min. · " + time;
        return "Letzte Sync um " + time;
    }

    private void editSchedule() {
        EditText input = new EditText(this);
        input.setText(getSharedPreferences(PREFS, MODE_PRIVATE).getString("schedule", ""));
        input.setHint("z. B.\n08:00 Mathe\n08:50 Deutsch\n09:40 Pause");
        input.setSingleLine(false);
        input.setMinLines(5);
        new AlertDialog.Builder(this)
            .setTitle("Heutiger Stundenplan")
            .setMessage("Trage deine Fächer und Zeiten zeilenweise ein. Änderungen hier werden nur auf der Uhr gespeichert und nicht ans Handy übertragen.")
            .setView(input)
            .setNegativeButton("Abbrechen", null)
            .setPositiveButton("Speichern", (dialog, which) -> {
                String value = input.getText().toString().trim();
                getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                    .putString("schedule", value)
                    .putLong("schedule_locally_edited_at", System.currentTimeMillis())
                    .apply();
                syncStatusText.setText(loadSyncStatus());
                scheduleText.setText(value.isEmpty()
                    ? "Noch kein Stundenplan eingetragen.\nTippe auf „Stundenplan bearbeiten“."
                    : value);
            })
            .show();
    }

    private void updateClock() {
        clockText.setText(new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date()));
        dayText.setText(getSharedPreferences(PREFS, MODE_PRIVATE).getString("selected_schedule_day", todayName()));
        clockText.postDelayed(this::updateClock, 30000);
    }

    private void chooseTimer(int minutes) {
        if (running) return;
        selectedMinutes = minutes;
        remainingMs = minutes * 60 * 1000L;
        renderTimer();
        timerStatus.setText(minutes + " Minuten Pause ausgewählt");
    }

    private void renderTimer() {
        long seconds = Math.max(0, remainingMs / 1000);
        timerText.setText(String.format(Locale.getDefault(), "%02d:%02d", seconds / 60, seconds % 60));
    }

    private void toggleTimer() {
        if (running) {
            if (timer != null) timer.cancel();
            timer = null;
            running = false;
            timerStatus.setText("Pausiert");
            return;
        }
        if (remainingMs <= 0) {
            remainingMs = selectedMinutes * 60 * 1000L;
        }
        running = true;
        timerStatus.setText("Pause läuft");
        timer = new CountDownTimer(remainingMs, 1000) {
            @Override public void onTick(long millis) {
                remainingMs = millis;
                renderTimer();
            }
            @Override public void onFinish() {
                remainingMs = 0;
                running = false;
                renderTimer();
                timerStatus.setText("Pause beendet");
                try {
                    android.os.Vibrator vibrator = (android.os.Vibrator)getSystemService(VIBRATOR_SERVICE);
                    if (vibrator != null) vibrator.vibrate(300);
                } catch (Exception ignored) { }
            }
        }.start();
    }

    private void resetTimer() {
        if (timer != null) timer.cancel();
        timer = null;
        running = false;
        remainingMs = selectedMinutes * 60 * 1000L;
        renderTimer();
        timerStatus.setText(selectedMinutes + " Minuten Pause ausgewählt");
    }

    @Override protected void onDestroy() {
        if (timer != null) timer.cancel();
        if (receiverRegistered) {
            try { unregisterReceiver(timetableReceiver); } catch (Exception ignored) { }
            receiverRegistered = false;
        }
        super.onDestroy();
    }
}