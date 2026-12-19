package com.d3m0ig.cofre;

import android.Manifest;
import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;

import org.json.JSONArray;
import org.json.JSONObject;

/** Lembretes locais (pagamentos planeados, cópia semanal) e alertas imediatos (orçamentos). */
final class Reminders {
    static final String CHANNEL = "lembretes";
    private static final String PREFS = "ml_reminders";

    private Reminders() { }

    static void ensureChannel(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        if (nm != null && nm.getNotificationChannel(CHANNEL) == null) {
            NotificationChannel ch = new NotificationChannel(CHANNEL, "Lembretes e alertas", NotificationManager.IMPORTANCE_DEFAULT);
            ch.setDescription("Pagamentos planeados, orçamentos e cópias de segurança");
            nm.createNotificationChannel(ch);
        }
    }

    static boolean allowed(Context c) {
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false;
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        return nm != null && nm.areNotificationsEnabled();
    }

    static void show(Context c, int id, String title, String text) {
        if (!allowed(c)) return;
        ensureChannel(c);
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pi = PendingIntent.getActivity(c, id, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Notification n = new Notification.Builder(c, CHANNEL)
                .setSmallIcon(R.drawable.ic_stat)
                .setColor(0xFF22D3EE)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text))
                .setContentIntent(pi)
                .setAutoCancel(true)
                .build();
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        if (nm != null) nm.notify(id, n);
    }

    private static PendingIntent pending(Context c, int id, String title, String text) {
        Intent i = new Intent(c, ReminderReceiver.class);
        i.setAction("com.d3m0ig.cofre.REMINDER." + id);
        if (title != null) {
            i.putExtra("id", id);
            i.putExtra("title", title);
            i.putExtra("text", text);
        }
        return PendingIntent.getBroadcast(c, id, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    /** Substitui todos os lembretes pelos da lista JSON [{id,time,title,text}]. */
    static synchronized void schedule(Context c, String json) {
        SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        AlarmManager am = c.getSystemService(AlarmManager.class);
        try {
            JSONArray old = new JSONArray(p.getString("list", "[]"));
            for (int i = 0; i < old.length(); i++) {
                int id = old.getJSONObject(i).getInt("id");
                if (am != null) am.cancel(pending(c, id, null, null));
            }
        } catch (Exception ignored) { }
        p.edit().putString("list", json == null ? "[]" : json).apply();
        arm(c);
    }

    /** Volta a armar os lembretes guardados (também depois de reiniciar o telemóvel). */
    static synchronized void arm(Context c) {
        AlarmManager am = c.getSystemService(AlarmManager.class);
        if (am == null) return;
        long now = System.currentTimeMillis();
        try {
            JSONArray arr = new JSONArray(c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("list", "[]"));
            for (int i = 0; i < arr.length(); i++) {
                JSONObject o = arr.getJSONObject(i);
                long t = o.getLong("time");
                if (t <= now) continue;
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, pending(c, o.getInt("id"), o.optString("title"), o.optString("text")));
            }
        } catch (Exception ignored) { }
    }
}
