package com.d3m0ig.cofre;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONObject;

/** Fila local (no telemóvel) das notificações de pagamento ainda não lidas pela app. */
final class NotificationStore {
    private static final String PREFS = "cofre_notifications";
    private static final String KEY = "queue";
    private static final int MAX = 300;

    private NotificationStore() { }

    static synchronized void add(Context c, String pkg, String title, String text, long time, String key) {
        try {
            SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            JSONArray arr = new JSONArray(p.getString(KEY, "[]"));
            for (int i = 0; i < arr.length(); i++) {
                JSONObject o = arr.getJSONObject(i);
                if (o.optString("key").equals(key) && o.optString("text").equals(text) && o.optString("title").equals(title)) return;
            }
            JSONObject o = new JSONObject();
            o.put("pkg", pkg);
            o.put("title", title);
            o.put("text", text);
            o.put("time", time);
            o.put("key", key);
            arr.put(o);
            JSONArray out = new JSONArray();
            for (int i = Math.max(0, arr.length() - MAX); i < arr.length(); i++) out.put(arr.get(i));
            p.edit().putString(KEY, out.toString()).apply();
        } catch (Exception ignored) { }
    }

    static synchronized String read(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, "[]");
    }

    static synchronized void clearUpTo(Context c, long upTo) {
        try {
            SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            JSONArray arr = new JSONArray(p.getString(KEY, "[]"));
            JSONArray out = new JSONArray();
            for (int i = 0; i < arr.length(); i++) {
                JSONObject o = arr.getJSONObject(i);
                if (o.optLong("time") > upTo) out.put(o);
            }
            p.edit().putString(KEY, out.toString()).apply();
        } catch (Exception ignored) { }
    }
}
