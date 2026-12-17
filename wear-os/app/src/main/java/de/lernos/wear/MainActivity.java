package de.lernos.wear;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.CountDownTimer;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.content.SharedPreferences;

import java.util.Locale;

public class MainActivity extends Activity {
    private static final String PREFS = "lernos_wear_local";
    private TextView clockText;
    private TextView noteText;
    private TextView timerText;
    private CountDownTimer timer;
    private long remainingMs = 25 * 60 * 1000L;
    private boolean running = false;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.BLACK);
        getWindow().setNavigationBarColor(Color.BLACK);
        buildUi();
        updateClock();
    }

    private int dp(float value) { return (int)(value * getResources().getDisplayMetrics().density + 0.5f); }

    private GradientDrawable panel(int color) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(22));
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
        root.setPadding(dp(18), dp(18), dp(18), dp(24));
        root.setBackgroundColor(Color.BLACK);
        scroll.addView(root);

        TextView brand = text("LERNOS", 13, Color.rgb(103, 232, 249), true);
        root.addView(brand, matchWrap());
        clockText = text("--:--", 34, Color.WHITE, true);
        root.addView(clockText, matchWrap());
        TextView subtitle = text("DEIN LERNBEGLEITER", 10, Color.LTGRAY, true);
        root.addView(subtitle, matchWrap());
        addGap(root, 12);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setGravity(Gravity.CENTER);
        card.setPadding(dp(14), dp(14), dp(14), dp(14));
        card.setBackground(panel(Color.rgb(15, 23, 42)));
        root.addView(card, new LinearLayout.LayoutParams(-1, -2));
        card.addView(text("FOKUS-TIMER", 11, Color.rgb(148, 163, 184), true), matchWrap());
        timerText = text("25:00", 30, Color.WHITE, true);
        card.addView(timerText, matchWrap());
        Button timerButton = button("Start / Pause");
        timerButton.setOnClickListener(v -> toggleTimer());
        card.addView(timerButton, matchWrap());
        Button resetButton = button("25 Minuten zurücksetzen");
        resetButton.setOnClickListener(v -> resetTimer());
        card.addView(resetButton, matchWrap());

        addGap(root, 12);
        LinearLayout noteCard = new LinearLayout(this);
        noteCard.setOrientation(LinearLayout.VERTICAL);
        noteCard.setPadding(dp(14), dp(14), dp(14), dp(14));
        noteCard.setBackground(panel(Color.rgb(15, 23, 42)));
        root.addView(noteCard, new LinearLayout.LayoutParams(-1, -2));
        noteCard.addView(text("MEINE LERNNOTIZ", 11, Color.rgb(148, 163, 184), true), matchWrap());
        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        noteText = text(prefs.getString("note", "Noch keine Lernnotiz gespeichert."), 14, Color.WHITE, false);
        noteText.setPadding(0, dp(8), 0, dp(8));
        noteCard.addView(noteText, matchWrap());
        Button edit = button("Lernnotiz bearbeiten");
        edit.setOnClickListener(v -> editNote());
        noteCard.addView(edit, matchWrap());

        addGap(root, 10);
        root.addView(text("Offline nutzbar · Daten bleiben auf der Uhr", 9, Color.GRAY, false), matchWrap());
        setContentView(scroll);
    }

    private LinearLayout.LayoutParams matchWrap() { return new LinearLayout.LayoutParams(-1, -2); }
    private void addGap(LinearLayout root, int h) {
        View gap = new View(this);
        root.addView(gap, new LinearLayout.LayoutParams(1, dp(h)));
    }

    private void updateClock() {
        java.text.SimpleDateFormat f = new java.text.SimpleDateFormat("HH:mm", Locale.getDefault());
        clockText.setText(f.format(new java.util.Date()));
        clockText.postDelayed(this::updateClock, 30000);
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
            return;
        }
        running = true;
        timer = new CountDownTimer(remainingMs, 1000) {
            @Override public void onTick(long millis) { remainingMs = millis; renderTimer(); }
            @Override public void onFinish() {
                remainingMs = 0;
                running = false;
                renderTimer();
                ((android.os.Vibrator)getSystemService(VIBRATOR_SERVICE)).vibrate(250);
            }
        }.start();
    }

    private void resetTimer() {
        if (timer != null) timer.cancel();
        timer = null;
        running = false;
        remainingMs = 25 * 60 * 1000L;
        renderTimer();
    }

    private void editNote() {
        EditText input = new EditText(this);
        input.setText(getSharedPreferences(PREFS, MODE_PRIVATE).getString("note", ""));
        input.setSingleLine(false);
        input.setMinLines(3);
        new AlertDialog.Builder(this)
            .setTitle("Lernnotiz")
            .setView(input)
            .setNegativeButton("Abbrechen", null)
            .setPositiveButton("Speichern", (dialog, which) -> {
                String value = input.getText().toString().trim();
                getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("note", value).apply();
                noteText.setText(value.isEmpty() ? "Noch keine Lernnotiz gespeichert." : value);
            })
            .show();
    }

    @Override protected void onDestroy() {
        if (timer != null) timer.cancel();
        super.onDestroy();
    }
}
